'''
Copyright 2023 gaoxuchao

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
'''

from pychip.backend.branch import Branch, BranchTree
from pychip.frontend.cell import RealCell, Num
from pychip.frontend.base_cell import BaseCell
from pychip.comm.comm import PRINT_TAG_NUM


class Is(BranchTree):
    def __init__(self,cond:BaseCell) -> None:
        super().__init__()
        if cond is None :
            self.condition = None
        elif isinstance(cond,(RealCell,Num)) == False:
            raise TypeError(f"Case list must be Num or RealCell")
        else:
            self.condition  = cond.__node__
        
        self.expression = None

    def __eq__(self, __o: BaseCell) -> bool:
        self.expression = __o.__node__
        self.leaf_node_list.append(__o.__node__)
        return self

    def __call__(self, expression):
        if isinstance(expression,Branch):
            self.copy(expression._tree_node) 
            self.leaf_node_list.extend(expression._tree_node.leaf_node_list)
        elif isinstance(expression,BaseCell):
            self.expression = expression.__node__
            self.leaf_node_list.append(expression.__node__)
        else:
            raise ValueError("Wrong type of expression in Case statement")
        
        return self
    
    @property
    def is_default(self):
        return self.condition == None

    def get_right_expression(self,obj,load,tree_level,assign_str):
        '''
        case(xxx)
            condition : expression
            default   : xxxx
        '''
        tap_str = " " * PRINT_TAG_NUM() * tree_level
        case_list = [tap_str]
        if self.is_default:
            cond_str = 'default : begin\n'
        else:
            cond_str = f"{self.condition.get_name_in_module(obj)}: begin\n"
        case_list.append(cond_str)

        if self.expression is None and self.first_child is not None:
            case_list.extend(self.first_child.get_right_expression(obj,load,tree_level + 1,assign_str))
        else:
            # 右值为表达式
            case_list.append(tree_level + 1)
        case_list.append(tap_str)
        case_list.append('end\n')
        return case_list


class DefaultMeta(type):
    def __eq__(self, cell: BaseCell):
        default = Is(None)
        default.expression = cell.__node__
        default.leaf_node_list.append(cell.__node__)
        return default

class Default(Is,metaclass = DefaultMeta):    
    def __init__(self, expression: BaseCell) -> None:
        super().__init__(None)
        self.expression = expression.__node__
        self.leaf_node_list.append(expression.__node__)


class CaseTree(BranchTree):
    def get_right_expression(self,obj,load,tree_level,assign_str):
        '''
        case()
            ...
        endcase
        '''
        case_list = []
        tap_str = " " * PRINT_TAG_NUM() * tree_level
        case_head = f"{tap_str}case({self.condition.get_name_in_module(obj)})\n"
        case_list.append(case_head)
        tmp_case = self.first_child
        while tmp_case is not None:
            case_list.extend(tmp_case.get_right_expression(obj,load,tree_level + 1,assign_str))
            tmp_case = tmp_case.next_sibling
        case_end  = f"{tap_str}endcase\n"
        case_list.append(case_end)
        return case_list
        
