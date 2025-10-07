# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

from preprocessing.code_preprocesser import CodePreprocessor
from preprocessing.notebook_parser import NotebookParser
from deptree.deptree_wrapper import DepTreeWrapper
from deptree.cell import Cell


class PreprocessingWrapper:
    '''
    A preprocessing wrapper that encapsulates all parsing and preprocessing functionalities, 
    promoting code cleanliness and separation of concerns.  
    '''
    
    def __init__(self,nb_path:str):
        self.parser = NotebookParser(path=nb_path)
    
    def preprocess_code(self):
        '''
        A function that initializes the code preprocessing class, executes its methods, 
        and returns a cleaned code list along with a list of extracted inline comments. 
        '''
        code = self.parser.extract_codecells()
        preprocessor=CodePreprocessor()
        cleaned_list_first,comments_list = preprocessor.extract_inline_comments(code)
        cleaned_list = preprocessor.remove_inline_commands(cleaned_list_first)
        return cleaned_list,comments_list

    def cells_list_creation(self,cleaned_list,comments_list,output):
        '''
        A function that generates an ordered list of all cleaned code cells, preserving their original sequence.
        '''
        cells_list = []
        for i,cleaned_cell in enumerate(cleaned_list):
            if i == 0 :
                parent_cell = Cell(order_id=0,code=cleaned_list[0],inline_comments=comments_list[0],output=output[0])
                cells_list.append(parent_cell)
            else:
                cell = Cell(order_id=i,parent=parent_cell,code=cleaned_cell,inline_comments=comments_list[i],output=output[i])
                parent_cell = cell
                cells_list.append(cell)
        return cells_list
    

    def results_extraction(self):
        '''
        Function that extracts the notebooks results
        '''
        return self.parser.extract_codecells_output()
    
    def wrap_preprocessing(self):
        '''
        Main function that wrap the preprocessor 
        '''
        cleaned_list,comments_list = self.preprocess_code()
        output = self.results_extraction()
        return self.cells_list_creation(cleaned_list,comments_list,output)
    


