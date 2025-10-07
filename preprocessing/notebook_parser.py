# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

import nbformat

class NotebookParser:
    '''
    Class that parses the notebook using nbformat and extracts markdown cells, code cells and outputs each in a seperate list
    '''
    def __init__(self,path:str):
        with open(path) as f:
            self.nb = nbformat.read(f, as_version=4)


    def extract_codecells(self):
        '''
        use cell.cell_type to get type (code,markdown)
        use cell.source to get content 
        use cell.outputs to get code results
        '''
        code_cells = []
        for cell in self.nb.cells:
            if cell.cell_type == "code":
                code_cells.append(cell.source)
        return code_cells

    def extract_markdowncells(self):
        '''
        Function that loops over notebookNode and extracts all markdown cells retruning them in a list maintaining order
        '''
        markdown_cells = []
        for cell in self.nb.cells:
            if cell.cell_type == "markdown":
                markdown_cells.append(cell.source)
        return markdown_cells

    def extract_codecells_output(self):
        '''
        Function that loops over notebookNode and extracts all code cells output retruning them in a list maintaining order 
        and empty inplace if no output for the specific codecell 
        '''
        output_cells = []
        for cell in self.nb.cells:
            if cell.cell_type == "code":
                output_cells.append(cell.outputs)
        return output_cells



