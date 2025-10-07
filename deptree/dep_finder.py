# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

from deptree.cell import Cell

class DepFinder:
    '''
    A class that performs a dependency analysis on each cell by iterating through all preceding cells. 
    It compares the analysis dictionary of the current cell with that of each prior cell, 
    generating a comprehensive dependency list for the current cell.
    '''
        
    @staticmethod       
    def compare_lists(list1:[str],list2:[str]):
        """
        A function that accepts two lists as input and returns a new list containing their intersection, 
        i.e., elements that are common to both input lists
        """
        return list(set(list1)& set(list2))
    

    def find_dependency_cells_helper(self,searched_key_cell:str,searched_key_parent:str,cell:Cell):
        """
        A helper function that accepts specific search keys and examines the analysis dictionary
        of a cell and its parent cells to determine and acquire dependencies      

        """
        compared_cell = cell.parent
        captured_cells = []
        while compared_cell:
            captured_vars = self.compare_lists(compared_cell.analysis_dict[searched_key_parent],cell.analysis_dict[searched_key_cell])
            if captured_vars:
                captured_cells.append(compared_cell)
            compared_cell = compared_cell.parent

        return captured_cells
    
    def find_dependency_cells(self,cell:Cell):
        """
        A function that updates the dependency list of a cell by invoking the helper function with the specified search keys.        
        """
        cell.dependency_list = (cell.dependency_list + self.find_dependency_cells_helper("used_vars","defined_vars",cell) 
                                         + self.find_dependency_cells_helper("called_objs","imported_libs",cell)
                                         + self.find_dependency_cells_helper("called_funcs","defined_funcs",cell)
        )
