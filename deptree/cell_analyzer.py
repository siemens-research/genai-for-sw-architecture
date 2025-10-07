# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

import ast

class CellAnalyzer():
    '''
    Cell Anlayzer class that uses AST library to analyze the code and exrtacts different parts to store them in lists. it iniates the 
    Nodevisitor class which inherits from the AST library class with the same name.
    Extracted parts:
    defined_vars: list of all variables that were defined in the cell
    imported_libs: list of all libraries that were imported in the cell
    used_vars: list of all variables used in the cell
    defined_funcs: list of all functions defined in the cell
    used_funcs: list of all functions called in the cell
    called_objs: list of all objs being calles in the cell

    Flags:
    local_scope: flag if true signifies that the parsing is inside a function definition
    func_scope:  flag if true signifies that the parsing is inside a function call
    '''
    def __init__(self,cell):
        self.defined_vars = []  
        self.imported_libs = []         
        self.used_vars = []
        self.defined_funcs = []
        self.called_funcs = []
        self.called_objs = []
        self.local_scope = False
        self.tree = ast.parse(cell)
        self.ast_representation = ast.dump(self.tree, indent=4)
        self.node_visitor = NodeVisitor(self.defined_vars, self.imported_libs, self.used_vars, self.defined_funcs, self.called_funcs,
                                        self.called_objs, self.local_scope)
    
    def visit_nodes(self):
        self.node_visitor.visit(self.tree)


class NodeVisitor(ast.NodeVisitor):
    '''
    Custom visitor to analyze variable usage and definitions that 
    inherits from the AST class with the same name and overwrites visit functions which traverse the AST tree.
    '''
    def __init__(self, defined_vars, imported_libs, used_vars, defined_funcs, called_funcs,
                 called_objs,local_scope
                 ):
        self.defined_vars = defined_vars  
        self.imported_libs = imported_libs        
        self.used_vars = used_vars
        self.defined_funcs = defined_funcs
        self.called_funcs = called_funcs
        self.called_objs = called_objs
        self.local_scope = local_scope
        

    def visit_Assign(self, node):
        '''
        Function that overwrite the AST visit and inspect all assign terms in the AST parse
        '''
        # When a variable is being assigned, it's a definition
        for target in node.targets:
            if isinstance(target, ast.Name):
                if not isinstance(getattr(node, 'parent', None), ast.Call) and not self.local_scope:
                    self.defined_vars.append(target.id)
        # Visit the value part of the assignment to find any uses
        self.generic_visit(node)


    def visit_AugAssign(self, node):
        ##TO DO
        pass

    
    def visit_Import(self, node):
        '''
        Function that overwrite the AST visit and inspect all import terms in the AST parse
        '''
        # When a variable is being assigned, it's a definition
        for imp in node.names:
            if isinstance(imp, ast.alias):
                if imp.asname :
                    self.imported_libs.append(imp.asname)
                else:
                    self.imported_libs.append(imp.name)
        # Visit the value part of the assignment to find any uses
        self.generic_visit(node)
    
    def visit_Name(self, node):
        '''
        Function that overwrite the AST visit and inspect all Name terms in the AST parse
        '''
        # A variable can either be defined (in Assign) or used (in expressions)
        if isinstance(node.ctx, ast.Load):  # Variable is being used
            self.used_vars.append(node.id)
        self.generic_visit(node)
    
    def visit_Call(self, node):
        '''
        Function that overwrite the AST visit and inspect all Call terms in the AST parse
        '''
        if isinstance(node.func,ast.Name):
            self.called_funcs.append(node.func.id)

        for arg in node.args:
            if isinstance(arg , ast.Name):
                self.used_vars.append(arg.id)
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        '''
        Function that overwrite the AST visit and inspect all Function definition terms in the AST parse
        '''
        self.local_scope = True
        self.defined_funcs.append(node.name)
        self.generic_visit(node)
        self.local_scope =False
    
    def visit_Attribute(self, node):
        '''
        Function that overwrite the AST visit and inspect all attribute terms in the AST parse
        '''

        if isinstance(node.value, ast.Name):
            self.called_objs.append(node.value.id)
        self.generic_visit(node)
    

    def visit_ImportFrom(self, node):
        '''
        Function that overwrite the AST visit and inspect all import from terms in the AST parse
        '''
        for module in node.names :
            if isinstance(module,ast.alias):
                self.imported_libs.append(module.name)
        self.generic_visit(node)