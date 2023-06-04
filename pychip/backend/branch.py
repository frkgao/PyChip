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


from copy import copy
from pychip.backend.tree import Tree
from pychip.comm.comm import PRINT_TAG_NUM, remove_brackets

class BranchTree(Tree):
    def __init__(self) -> None:
        super().__init__()

        self.condition      = None
        self.expression     = None     # 只有在叶子节点上为表达式，其它节点上为空值
        self.branch_name    = None
        self._width         = None     # 表达式的位宽，由所有expression中的最大值确定
        # self.cycle_scan_flag= False    # 位宽遍历时，可能出现循环引用
        self.op_tmp_node_flag = True
        self.cell_init_completed = False
        self.leaf_node_list   = [] # 获取树底部节点的cell节点，最终做类型判断


    def is_fake_node(self):
        '''
        由Elif或Else创建的fake节点, 特点是不存在表达式
        '''
        return (self.condition is None)

    def init_all_user_tmp_var(self,obj,input_scan_flag:bool = False):
    
        if self.cell_init_completed:
            return
        
        self.cell_init_completed = True

        if self.condition is not None:
            self.condition.init_all_user_tmp_var(obj,input_scan_flag)
        
        if self.expression is not None:
            self.expression.init_all_user_tmp_var(obj,input_scan_flag)

        if self.first_child is not None:
            self.first_child.init_all_user_tmp_var(obj,input_scan_flag)
        
        if self.next_sibling is not None:
            self.next_sibling.init_all_user_tmp_var(obj,input_scan_flag)

    def get_parent_module(self):
        return None

    def insert_node_to_head(self, node):
        self.branch_name = "else if"
        super().insert_node_to_head(node)

    def add_default_branch(self,expression):
        # TODO
        pass 


    def get_right_expression(self,obj,load,tree_level,assign_str) ->list:
        # 深度优先遍历

        # 先遍历自身及子节点的树节点
        tap_str = " " * PRINT_TAG_NUM()

        # 合成分支条件语句
        if self.condition is not None:
            self.condition.width_check_start(obj)
            cond = remove_brackets(self.condition.get_name_in_module(obj)) 
            cond_str = self.branch_name + " (" + cond +") begin\n"
        else: 
            # else branch or root node
            cond_str = self.branch_name + " begin\n"

        branch_str_list = [tap_str*tree_level,cond_str]

        if self.is_leaf() :
            # 叶子节点，打印表达式
            branch_str_list.append(tree_level+1)
        elif self.expression is None:
            # 不是叶子节点,递归的遍历所有子节点       
            branch_str_list.extend(self.first_child.get_right_expression(obj,load,tree_level + 1,assign_str)) 
        branch_str_list.append(tap_str*tree_level)
        branch_str_list.append("end\n")
        # 启动兄弟节点的遍历
        if self.next_sibling is not None:
            branch_str_list.extend(self.next_sibling.get_right_expression(obj,load,tree_level,assign_str))   
    
        return branch_str_list

class Branch():
    def __init__(self,node:BranchTree) -> None:
        self._tree_node = node
        self._getitem_flag = False
        self._setietm_driver = None

    def __imatmul__(self,other):
        if self._getitem_flag:
            return self._setietm_driver,other
        else:
            raise TypeError("Illegal Operation")

    def copy(self):
        tmp_self = copy(self)
        self._tree_node = copy(self._tree_node)
        return tmp_self



