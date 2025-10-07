# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

import matplotlib.pyplot as plt
import networkx as nx
import json



class DepTreeBuilder():
    '''
    A builder class that constructs a dependency tree from a list of nodes by evaluating each node's dependency list.
    Using NetworkX, it represents each node as a cell and each directed edge as a dependency relationship.
    '''
    def __init__(self,depfinder_list):
        self.deptree = nx.DiGraph()
        self.list_nodes = depfinder_list
    
    def builder(self):
        '''
        A builder function that adds cells to the graph as nodes and establishes dependencies by adding directed edges between them.
        '''
        #add nodes to graph
        for node in self.list_nodes:
            self.deptree.add_node(node,label=node.order_id)

        #add edges to graph
        itr =  self.deptree.nodes
        for node_itr in list(itr):
            for dep in node_itr.dependency_list:
                if dep:
                    self.deptree.add_edge(node_itr,dep)
    
    def dep_tree_json(self):
        '''
        function that construct the tree as a dictionary and produces a json file containing the dependency tree
        '''
        with open("config.json", "r") as f:
            config = json.load(f)
        output_folder = config["output_folder"] 
        cells_dict = [cell.to_dict() for cell in self.deptree]
        with open(f"{output_folder}/deptree.json", "w") as file:
            json.dump(cells_dict, file, indent=4)
        return cells_dict
    
    def draw_tree(self):
        '''
        A draw function that renders and visualizes the dependency tree for improved comprehension of node relationships.
        '''
        pos = nx.spring_layout(self.deptree)
        nx.draw(self.deptree, pos, with_labels=False, node_color='lightblue', font_weight='bold')

        labels = nx.get_node_attributes(self.deptree, "label")

        labels = nx.get_node_attributes(self.deptree, "label")
        nx.draw_networkx_labels(self.deptree, pos, labels, font_size=12, font_color="black")

        plt.show()