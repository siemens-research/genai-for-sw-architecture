# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

from pathlib import Path
import json

from langgraph.graph import MessagesState,START, StateGraph,END
from typing import List, Dict, Union, Optional

from agents.arch_agent import architect_graph
from agents.dev_agent import developer_graph
from agents.struct_agent import structure_graph


from preprocessing.preprocessing_wrapper import PreprocessingWrapper

from deptree.deptree_wrapper import DepTreeWrapper

import sys


class WrapperState(MessagesState):
    """
    MASA system state shared between agents
    deptree : dependency tree shared between the 3 agents 
    output_folder: path for the output directory
    system_output: system final message 
    """
    deptree : List[Dict[str, Union[str, int, List[int]]]]
    output_folder : str
    system_output : Optional[str]

def architect_node(state:WrapperState): 
    """
    Architect Agent config file controls recursion limit (currently set to 10 times the number of cells in tbe dependency tree)
    """
    config = {"recursion_limit": len(state["deptree"])*10}
    results = architect_graph.invoke(input={"deptree": state["deptree"],"cell_order":0},config=config)

    return {"deptree":results["output_cells"] }

def developer_node(state:WrapperState):
    """
    Developer Agent config file controls recursion limit (currently set to 10 times the number of cells in tbe dependency tree)
    """
    config = {"recursion_limit": len(state["deptree"])*10}

    results = developer_graph.invoke(input={"deptree": state["deptree"],"cell_order":0},config=config)
    with open(f"{state["output_folder"]}/refactored_tree.json", "w") as file:
        json.dump(results['output_cells'], file, indent=4)


    return {"deptree":results["output_cells"]}


def structure_node(state:WrapperState):
    """
    structure Agent config file controls recursion limit (currently set to 10 times the number of cells in tbe dependency tree)
    """
    config = {"recursion_limit": len(state["deptree"])*10}
    results = structure_graph.invoke(input={"deptree": state["deptree"],"cell_order":0},config=config)
    # for m in results["messages"]:
    #     m.pretty_print()
    return {"system_output":results["agent_output"]}


builder = StateGraph(WrapperState)

builder.add_node("architect_node",architect_node)
builder.add_node("developer_node", developer_node)
builder.add_node("structure_node", structure_node)

# Define edges: these determine how the control flow moves
builder.add_edge(START, "architect_node")
builder.add_edge("architect_node", "developer_node")
builder.add_edge("developer_node", "structure_node")
builder.add_edge("structure_node", END)
graph = builder.compile()






