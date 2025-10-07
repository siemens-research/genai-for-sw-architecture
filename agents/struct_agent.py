# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

import operator
from typing import Optional, List, Dict, Union, Annotated
from dotenv import load_dotenv
import ast
import yaml
import json
import re
import os
import subprocess

from langchain_openai import AzureChatOpenAI
from langchain_core.messages import  SystemMessage, HumanMessage
from langchain_core.tools import tool
from langchain_community.agent_toolkits import FileManagementToolkit

from langgraph.graph import START, StateGraph,END ,MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph.message import add_messages



# with open("config.json", "r") as f:
#     config = json.load(f)
# nb_path = config["nb_path"] 
# output_folder = config["output_folder"] 

load_dotenv(override=True)

# output_folder = None
# def set_outputfolder(output_folder_path):
#     global output_folder
#     output_folder = output_folder_path
#     print("hey",output_folder)


with open("config.json", "r") as f:
    config = json.load(f)

output_folder = config["output_folder"] 

toolkit = FileManagementToolkit(
    root_dir= os.path.abspath(f"{output_folder}/code"),
    selected_tools=[ "write_file", "list_directory","read_file"]
).get_tools()


"""
file managment toolkit. this give access to the agent in the code/ directory
"""
# toolkit = FileManagementToolkit(
#     root_dir= os.path.abspath(f"{output_folder}/code"),
#     selected_tools=[ "write_file", "list_directory","read_file"]
# ).get_tools()

@tool
def pylint_tool(file_path: str) -> Dict[str, str]:
    """
    Analyze a Python file using pylint and retrieve linting results.

    This function executes pylint on the specified Python file and collects
    both standard output and error messages generated during the linting process.

    Args:
        file_path (str): The path to the Python file to be analyzed.

    Returns:
        Dict[str, str]: A dictionary containing:
            - 'stdout': The standard output from pylint, typically including
              linting messages and scores.
            - 'stderr': The standard error output from pylint, capturing any
              errors or warnings encountered during execution.
    """
    with open("config.json", "r") as f:
        config = json.load(f)
    output_folder = config["output_folder"] 
    extended_file_path = f"{output_folder}/code/{file_path}"
    result = subprocess.run(
        ["pylint", extended_file_path, "--output-format=json","--disable=C,E0401"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    return {
        "stdout": result.stdout,
        "stderr": result.stderr
    }

@tool
def fetch_code(cell_identifiers:List[int])-> Dict[int, str]:
    """
    Retrieve code snippets corresponding to the provided cell identifiers.

    This function loads a dependency tree from a JSON file and extracts the
    code associated with each identifier in the `cell_identifiers` list.

    Args:
        cell_identifiers (List[int]): A list of integer identifiers for the
            desired code cells.

    Returns:
        Dict[int, str]: A dictionary mapping each cell identifier to a
        the corresponding code snippet.
    """
    fetched_code = {}
    with open("config.json", "r") as f:
        config = json.load(f)
    output_folder = config["output_folder"] 
    deptree = json.load(open(f"{output_folder}/refactored_tree.json"))

    for id in cell_identifiers:
        code = [cell.get('refactored_code') for cell in deptree if cell.get('cell_order') == id]
        fetched_code[id] = code[0]
    return fetched_code

# 2 LLMs are initiated with different toolsets
struct_llm = AzureChatOpenAI(
                       deployment_name="gpt-4o",
                       api_version = "2024-10-01-preview"
                       ).bind_tools(toolkit)

populate_llm = AzureChatOpenAI(
                       deployment_name="gpt-4o",
                       api_version = "2024-10-01-preview"
                       ).bind_tools([fetch_code,pylint_tool]+toolkit)


with open('prompts.yaml', 'r') as f:
    prompts = yaml.safe_load(f)

class externalState(MessagesState):
    """
    Structure agent state shared between Nodes
    deptree : dependency tree outputted from the deptree class 
    cell_oder : order of the cell that is currently being processed 
    output_files_paths : paths of the newly created files
    structure_deptree: deptree without code used with the extracted definition (funcitons,classes)
    """
    deptree : Optional[List[Dict[str, Union[str, int, List[int]]]]]
    cell_order : int = 0
    output_files_paths : Optional[Annotated[List[str],operator.add]]
    structure_deptree : Optional[List[Dict[str, Union[str, int, List[int]]]]]
    agent_output: Optional[str]


builder = StateGraph(externalState)


def extract_definitions(state:externalState):
    """
    Node that extracts function and Class names from every cell refactored code and add it to the structure_deptree
    """
    struct_dep_tree = []
    for cell in state["deptree"] :
        function_names = []
        class_names = []
        try:
            tree = ast.parse(cell["refactored_code"])

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    function_names.append(node.name)
                elif isinstance(node, ast.ClassDef):
                    class_names.append(node.name)
        except SyntaxError:
            pass
        cell_dict = {
            "cell_identifier": cell["cell_order"],
            "dependency_list": cell["dependency_list"],
            "function_names": function_names,
            "class_names" : class_names
        }
        struct_dep_tree.append(cell_dict)
    return {"structure_deptree":struct_dep_tree}

def files_structure_prompt(state:externalState):
    """
    Formatting Node that format the input for the LLM by adding neccessary information
    """
    sys_msg = SystemMessage(content=prompts["file_system_prompt"])
    input_msg = HumanMessage(content=str(state["structure_deptree"]))
    message = add_messages(sys_msg,input_msg)
    return {"messages":message }

def files_structure_architect(state:externalState):
    """
    LLM Node that creates the directory structure
    """
    output=[struct_llm.invoke(state["messages"])]
    return {"agent_output": output,"messages":output }

def pop_agent_prompt(state:externalState):
    """
    Formatting Node that format the output from the previous LLM extracting the dictionary containing file paths and feed it to the code population Node
    """
    sys_message = SystemMessage(content=prompts["code_population_prompt"])
    pattern = re.compile(r'\[BEGIN_LIST\](.*?)\[END_LIST\]', re.DOTALL)

    # Find all matches in the text
    matches = pattern.findall(state["agent_output"][0].content)

    # Concatenate all matches into a single string
    files_info = ''.join(match.strip() for match in matches)

    return {"messages":[sys_message]+ [files_info] }

def pop_agent(state:externalState):
    """
    LLM Node that populated the created files with code
    """
    output = [populate_llm.invoke( state["messages"] )]

    return {"messages": output,"agent_output":output}


builder.add_node("extract_definitions",extract_definitions) 
builder.add_node("files_structure_prompt",files_structure_prompt)    

builder.add_node("files_structure_architect",files_structure_architect)    
builder.add_node("pop_agent_promt", pop_agent_prompt)

builder.add_node("pop_agent", pop_agent)
builder.add_node("struct_tools", ToolNode(toolkit))
builder.add_node("pop_tools", ToolNode([fetch_code,pylint_tool]+toolkit))


# Define edges: these determine how the control flow moves
builder.add_edge(START, "extract_definitions")
builder.add_edge("extract_definitions", "files_structure_prompt")
builder.add_edge("files_structure_prompt", "files_structure_architect")

builder.add_conditional_edges(
    "files_structure_architect",
    tools_condition,
    {
    "__end__": "pop_agent_promt",
    "tools": "struct_tools", 
    },
)
builder.add_edge("struct_tools","files_structure_architect")
builder.add_edge("pop_agent_promt", "pop_agent")

builder.add_conditional_edges(
    "pop_agent",
    tools_condition,
    {
    "__end__": END,
    "tools": "pop_tools", 
    },
)
builder.add_edge("pop_tools","pop_agent")


structure_graph = builder.compile()
