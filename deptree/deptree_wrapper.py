# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

from deptree.cell_analyzer import CellAnalyzer
from deptree.dep_finder import DepFinder
from deptree.deptree_builder import DepTreeBuilder

class DepTreeWrapper():
    '''
    A deptree wrapper that encapsulates all analysis and dependency finding functionalities, 
    promoting code cleanliness and separation of concerns.  
    '''
    
    def __init__(self,cells_list):
        self.cells_list = cells_list
    
    def cell_analysis(self):
        '''
        A function that initiates the cell analyzer, call the mian visit_nodes method and build the cell analysis dict
        '''
        for cell in self.cells_list :
            analyzer = CellAnalyzer(cell.code)
            analyzer.visit_nodes()
            cell.analysis_dict = {
                "defined_vars" : analyzer.defined_vars,
                "imported_libs" : analyzer.imported_libs,
                "used_vars"     :  analyzer.used_vars,
                "called_funcs": analyzer.called_funcs,
                "defined_funcs" : analyzer.defined_funcs,
                "called_objs": analyzer.called_objs
            }
            cell.check_imports_only_cell()


    def find_dependencies(self):
        '''
        A function that initiates the cell dep finder, find cell dependencies and construct dependency tree
        '''
        deptree = []
        for cell in self.cells_list:
            finder = DepFinder()
            finder.find_dependency_cells(cell)
            deptree.append(cell)
        return deptree
    
    def visualize_dep_tree(self,deptree):
        '''
        A function that visualizes dep tree with a graph and json file
        '''
        vis_deptree = DepTreeBuilder(deptree)
        vis_deptree.builder() 
        vis_deptree.dep_tree_json()
    
    def wrap_deptree(self):
        '''
        Main function that wrap the deptree 
        '''
        self.cell_analysis()
        dep_tree = self.find_dependencies()
        self.visualize_dep_tree(dep_tree)
        return dep_tree
        