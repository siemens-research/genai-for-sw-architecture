# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

import yaml
import re
import subprocess
import json
import os
import subprocess
import tempfile
import operator

from typing import Optional, List, Dict, Union, Annotated
from dotenv import load_dotenv

from langgraph.graph import MessagesState ,START, StateGraph,END
from langchain_core.messages import  SystemMessage
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import AzureChatOpenAI


# from langchain_core.tools import Tool
# from langchain_experimental.utilities import PythonREPL

load_dotenv(override=True)

# with open("config.json", "r") as f:
#     config = json.load(f)
# nb_path = config["nb_path"] 
# output_folder = config["output_folder"] 

@tool
def pylint_tool(code_block: str) -> Dict[str, str]:
    """
    Analyze a Python code block using pylint and retrieve linting results.

    Args:
        code_block (str): A string containing the Python code to be analyzed.

    Returns:
        Dict[str, str]: A dictionary containing:
            - 'stdout': The standard output from pylint
            - 'stderr': The standard error output from pylint
    """
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as temp:
        temp.write(code_block)
        temp_path = temp.name

    try:
        result = subprocess.run(
            ["pylint", temp_path, "--output-format=json", "--disable=C,E0401"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr
        }
    finally:
        os.remove(temp_path)


#Python Repl tool that gave Agent access to the terminal and were depricated
# python_repl = PythonREPL()
# repl_tool = Tool(
#     name="python_repl",
#     description="A Python shell. Use this to execute python commands. Input should be a valid python command. If you want to see the output of a value, you should print it out with `print(...)`.",
#     func=python_repl.run,
# )


tools = [pylint_tool]


llm = AzureChatOpenAI(
                       deployment_name="gpt-4o",
                       api_version = "2024-10-01-preview"
                       )
llm_with_tools = llm.bind_tools(tools)

#accessing prompts file and adding system promt
with open('prompts.yaml', 'r') as f:
    prompts = yaml.safe_load(f)


class State(MessagesState):
    """
    Developer agent state shared between Nodes
    deptree : dependency tree outputted from the deptree class 
    cell_oder : order of the cell that is currently being processed 
    output_cells : new dependency tree that would be passed to structure agent (with refactored cells)
    """
    deptree : Optional[List[Dict[str, Union[str, int, List[int]]]]] = None
    cell_order : Optional[int] = 0
    output_cells: Annotated[List[Dict[str, Union[str, int]]], operator.add] 



builder = StateGraph(State)


def inputNode(state:State):
    """
    Formatting Node that format the input for the LLM by adding neccessary 
    input like cell_code and dependency cells code, Passes the formatted 
    prompt in the state's messages.

    Note: Uncomment inline comments to add output notebook output recognition to the agent
    """
    if not state["deptree"]:
        raise Exception("developer agent invalid input")
    
    cell = state["deptree"][state["cell_order"]]
    if cell["imports_only"]:
        return {"messages":""}

    input_prompt = ChatPromptTemplate.from_messages([
        # ("human", "Main_cell order : {cell_order} \n Main_cell ADR : {cell_adr} \n  Main_cell code : \n {cell_code} \n Main_cell output : \n {cell_output} \n dependency_cells code : \n {dep_str}  "),
        ("human", "Main_cell order : {cell_order} \n Main_cell ADR : {cell_adr} \n  Main_cell code : \n {cell_code} \n dependency_cells code : \n {dep_str}  "),
    ])
        
    iput_vals = {}
    if cell["dependency_list"]:
        for dep in cell["dependency_list"]:
            iput_vals["dep_str"] = f"code for dependecy cell {dep} \n" + state["output_cells"][dep]["refactored_code"] + "\n"
    else :
        iput_vals["dep_str"] = "No dependency cells"      
    iput_vals["cell_order"] = str(cell["order"])
    iput_vals["cell_code"]= cell["code"]
    iput_vals["cell_adr"]= cell["ADR"]
    # iput_vals["cell_output"] = cell["output"]

    updated_prompt = input_prompt.invoke({"cell_order":iput_vals["cell_order"],"cell_code":iput_vals["cell_code"],"cell_adr":iput_vals["cell_adr"],"dep_str":iput_vals["dep_str"]})
    # updated_prompt = input_prompt.invoke({"cell_order":iput_vals["cell_order"],"cell_code":iput_vals["cell_code"],"cell_adr":iput_vals["cell_adr"],"cell_output":iput_vals["cell_output"],"dep_str":iput_vals["dep_str"]})
    return {"messages": updated_prompt.to_string()}
    
        
def dev(state:State):
    """
    LLM call inside the agent after adding the system message. 
    Note: agent memory could be changes by changing state["messages"][]
    """
    sys_msg = SystemMessage(content=prompts["developer_prompt"])
    o = [llm_with_tools.invoke( [sys_msg] + state["messages"][-4:] )]
    # o = [llm_with_tools.invoke( [sys_msg] + state["messages"] )]

    return {"messages":o }

def OutputNode(state:State):
    """
    output Formatting node that extracts refactore code from the LLM and 
    add it to the refactored_cell then add the cell to the output_cells list.
    """
    if state["deptree"][state["cell_order"]]["imports_only"]:
        refactored_cell = {
            "cell_order":state["cell_order"],
            "refactored_code":state["deptree"][state["cell_order"]]["code"],
            "dependency_list":state["deptree"][state["cell_order"]]["dependency_list"],
            "imports_only":state["deptree"][state["cell_order"]]["imports_only"]
        }
        return {"output_cells":[refactored_cell],"cell_order":state["cell_order"] + 1 }
    
    output = state["messages"][-1]

    pattern = r"```python(.*?)```"

    matches = re.findall(pattern, output.content, re.DOTALL)
    combined_matches = '\n'.join(matches)

    if matches:
        combined_matches = '\n'.join(matches)
    else:
        combined_matches = output.content

    refactored_cell = {
        "cell_order":state["cell_order"],
        "refactored_code":combined_matches,
        "dependency_list":state["deptree"][state["cell_order"]]["dependency_list"],
        "imports_only":state["deptree"][state["cell_order"]]["imports_only"]
    }
    return {"output_cells":[refactored_cell],"cell_order":state["cell_order"] + 1 }

def should_skip(state:State):
    if state["deptree"][state["cell_order"]]["imports_only"]:
        return "output"
    else:
        return "dev"

def should_continue(state:State):
    if state["cell_order"] >= len(state["deptree"]):
        return END
    else:
        return "input"



# Define nodes: these do the work
builder.add_node("input",inputNode)
builder.add_node("dev", dev)
builder.add_node("tools", ToolNode(tools))
builder.add_node("output", OutputNode)

# Define edges: these determine how the control flow moves
builder.add_edge(START, "input")
builder.add_conditional_edges("input", should_skip ,["dev","output"])

builder.add_conditional_edges(
    "dev",
    tools_condition,
    {
    "__end__": "output",
    "tools": "tools", 
    },
)
builder.add_edge("tools", "dev")
builder.add_conditional_edges("output", should_continue ,["input",END])
developer_graph = builder.compile()
