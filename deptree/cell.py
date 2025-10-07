# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

class Cell():
    def __init__(self,order_id:int,code:str,inline_comments:str,parent=None,analysis_dict:dict=None,output=None,dependency_list:[]=[],imports_only=False):
        '''
        Contains all information of the notebook code cell
        Attributes:
        Order : unique id (initial order of the cell in the notebook)
        Parent: parent cell (initial parent cell in the notebook)
        Analysis dictionary: dictionary containing the results of the cell analyzer
        Inline comments: contains the inline comments previously captured in the preprocessing
        Dependency list: list of the dependent cells on which this cell depends on
        imports_only: Flag that is true if the cell's code contains only imports and no other logic
        '''
        self.order_id = order_id
        self.parent = parent
        self.code = code
        self.analysis_dict = analysis_dict
        self.inline_comments = inline_comments
        self.dependency_list = dependency_list
        self.imports_only = imports_only
        self.output=output


    
    def to_dict(self):
        '''
        Converts Cell object to dictionary
        '''
        return {
            "order":  self.order_id ,
            "dependency_list" : [dep.order_id for dep in self.dependency_list] ,
            "code":self.code,
            "output":self.output,
            "imports_only":self.imports_only
        }
    
    def check_imports_only_cell(self):
        '''
        Checks if the cells contains imports only and if so will set imports only flag to true
        '''
        if self.analysis_dict["imported_libs"]:
            if not (self.analysis_dict["defined_vars"] or self.analysis_dict["used_vars"] or self.analysis_dict["called_funcs"]
                    or self.analysis_dict["defined_funcs"] or self.analysis_dict["called_objs"] ):
                self.imports_only = True
        if len(self.code) < 5 :
            self.imports_only = True