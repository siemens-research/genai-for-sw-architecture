# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

import copy
import yaml

from langgraph.graph import MessagesState
from langchain_core.messages import  SystemMessage
from dotenv import load_dotenv
from langgraph.graph import START, StateGraph,END

from typing import Optional, List, Dict, Union, Annotated
import operator
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import AzureChatOpenAI

#Initiating LLM
load_dotenv(override=True)
llm = AzureChatOpenAI(
                       deployment_name="gpt-4o",
                       api_version = "2024-10-01-preview",
                       )

#accessing prompts file 
with open('prompts.yaml', 'r') as f:
    prompts = yaml.safe_load(f)

class State(MessagesState):
    """
    Architecture agent state shared between Nodes
    deptree : dependency tree outputted from the deptree class 
    cell_oder : order of the cell that is currently being processed 
    output_cells : new dependency tree that would be passed to developer agent (with added ADR)
    """
    deptree : Optional[List[Dict[str, Union[str, int, List[int]]]]] = None
    cell_order : Optional[int] 
    output_cells: Annotated[List[Dict[str, Union[str, int, List[int]]]], operator.add] 

builder = StateGraph(State)

def inputNode(state:State):
    """
    Formatting Node that format the input for the LLM by adding neccessary 
    input like cell_code and dependency cells code, Passes the formatted 
    prompt in the state's messages
    """
    skeleton = copy.deepcopy(state["deptree"])
    for cell in skeleton:
        cell.pop('code')
        cell.pop('output')
    cell = state["deptree"][state["cell_order"]]
    if cell["imports_only"]:
        return {"messages":""}
    input_prompt = ChatPromptTemplate.from_messages([
        ("human", "\n dependency tree:\n {skeleton} Main_cell order : {cell_order}  \n  Main_cell code : \n {cell_code} \n dependency_cells code : \n {dep_str}  "),
    ])
    iput_vals = {}
    if cell["dependency_list"]:
        for dep in cell["dependency_list"]:
            iput_vals["dep_str"] = f"code for dependecy cell {dep} \n" + state["output_cells"][dep]["code"] + "\n"
    else :
        iput_vals["dep_str"] = "No dependency cells"      
    iput_vals["cell_order"] = str(cell["order"])
    iput_vals["cell_code"]= cell["code"]
    iput_vals["skeleton"]= str(skeleton)
    updated_prompt = input_prompt.invoke({"cell_order":iput_vals["cell_order"],"cell_code":iput_vals["cell_code"],"skeleton":iput_vals["skeleton"],"dep_str":iput_vals["dep_str"]})
    return {"messages": updated_prompt.to_string()}

def architect(state:State):
    """
    LLM call inside the agent after adding the system message. 
    Note: agent memory could be changes by changing state["messages"][-4:]
    """
    sys_msg = SystemMessage(content=prompts["architecture_prompt"])
    return {"messages":[llm.invoke( [sys_msg] + state["messages"][-4:] )] }


def outputNode(state:State):
    """
    output Formatting node that extracts ADR from the LLM and add it to the cell then add the cell to the output_cells list.
    """
    output = state["messages"][-1:][0].content
    cell = state["deptree"][state["cell_order"]]
    if cell["imports_only"]:
        cell["ADR"] = ""
        return {"output_cells": [cell], "cell_order":state["cell_order"]+1}
    cell["ADR"] = output
    return {"output_cells": [cell], "cell_order":state["cell_order"]+1}


def should_continue(state:State):
    """
    Decision Node that decide if this is the last cell and the agent should terminate
    """
    if state["cell_order"] >= len(state["deptree"]):
        return END
    else:
        return "input"
    
def should_skip(state:State):
    """
    Decision Node that decide if this is the an empty cell that should be skipped
    """
    if state["deptree"][state["cell_order"]]["imports_only"]:
        return "output"
    else:
        return "architect"
    
# Define nodes: these do the work
builder.add_node("input",inputNode)
builder.add_node("architect", architect)
builder.add_node("output", outputNode)

# Define edges: these determine how the control flow moves
builder.add_edge(START, "input")

builder.add_conditional_edges("input", should_skip ,["architect","output"])
builder.add_edge("architect", "output")

builder.add_conditional_edges("output", should_continue ,["input",END])
architect_graph = builder.compile()

