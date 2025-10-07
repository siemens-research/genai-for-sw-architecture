# Copyright (C) 2025 Siemens AG
#
# SPDX-License-Identifier: MIT

import tokenize
from io import StringIO
import re
class CodePreprocessor:
    '''
    Class that preprocess the code cells to format it for further processing
    '''

    def extract_inline_comments_helper(self,code:str)->str:
        '''
        Helper Function that removed inline comments from an individual code cell
        '''
        code_io = StringIO(code)
        inline_comments = []
        # Create an empty list to store tokens
        result_tokens = []
        empty_code = True

        for tok in tokenize.generate_tokens(code_io.readline):
            if tok.type == tokenize.COMMENT:
                inline_comments.append(tok)
                continue
            else:
                result_tokens.append(tok)
                if tok.type not in (
                    tokenize.NL,
                    tokenize.NEWLINE,
                    tokenize.INDENT,
                    tokenize.DEDENT,
                    tokenize.ENDMARKER
                ):
                    empty_code = False
        # Untokenize the filtered tokens to reconstruct the code
        # print("============================================")
        # print("code: ", result_tokens)
        if empty_code:
            return "",""
        cleaned_code = tokenize.untokenize(result_tokens)
        comments = tokenize.untokenize(inline_comments)
        return cleaned_code,comments
    
    def extract_inline_comments(self,codecells_list):
        '''
        Function that removes inline comments from all code cells and returns a cleaned codecells list
        '''

        cleaned_codecells_list = []
        comments_list = []
        for codecell in codecells_list :
            cleaned_code,comments = self.extract_inline_comments_helper(codecell)
            cleaned_codecells_list.append(cleaned_code)
            if not comments:
                comments_list.append("")
            else:
                comments_list.append(comments)
        return cleaned_codecells_list, comments_list
    
    def remove_inline_commands(self,codecells_list):
        cleaned_codecells_list = []
        for cell in codecells_list:
            # If source is a single string, split it into lines
            lines = cell.split('\n')
            # Remove lines starting with % or !
            cleaned_lines = [
            line for line in lines if not re.match(r"^\s*[!%]", line)
            ]

            # Join back into a single string
            cell = "\n".join(cleaned_lines)
            cleaned_codecells_list.append(cell)
        return cleaned_codecells_list
