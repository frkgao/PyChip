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

'''
语法实现
包括 FOR,IF,ELSE,ELIF,SWITCH等常用工具
'''

from typing import Iterable, Optional, Tuple, Union
from pychip.backend.branch import Branch
from pychip.backend.node import OperatorNode
from pychip.frontend.base_cell import BaseCell,Cell, RealCell, comm_op_wrapper, reduce_op
from pychip.frontend.cell import Num
from pychip.frontend.container import Container
from pychip.frontend.interface import Interface
from pychip.backend.branch import BranchTree
from pychip.comm.log import ADD_DEBUG, ADD_ERROR
from pychip.frontend.case import CaseTree, Is

class ElseBranch(Branch):
    pass

class ElifBranch(Branch):

    def Else(self,expression:Union[BaseCell,Branch]):
        '''
        Example:
            C @=If(A == B)(
                    D + E
                ).Else(
                    F
                )
        '''

        '''
        1.接受Assign语句返回的值，assign返回一个元组,包含右值和左值
        2.也可能接受一个Branch实例，其中包含嵌套条件的结果 ，TODO
        '''
        new_node = branch_expression(None,expression)
        new_node.branch_name = "else"

        self._tree_node.leaf_node_list.extend(new_node.leaf_node_list)

        self._tree_node.add_child(new_node)

        return ElseBranch(self._tree_node) # Else 返回的实例中没有其它方法



    def Elif(self,condition:Cell):
        '''
        Example:
            C @= If(A == B)(
                    D+E
                ).Elif(A < B)(
                    F
                )
        '''

        def elif_expression(expression:Union[BaseCell,Branch]):
            '''
            1.接受Assign语句返回的值, assign返回一个元组,包含右值和左值
            2.也可能接受一个Branch实例, 其中包含嵌套条件的结果。
            '''

            new_node = branch_expression(condition.__node__,expression)
            new_node.branch_name = "else if"

            self._tree_node.leaf_node_list.extend(new_node.leaf_node_list)
            self._tree_node.add_child(new_node)
            return self

        return elif_expression

class BranchRoot(BranchTree):

    @property
    def have_default_branch(self):
        if type(self.last_child) is CaseTree:
            return self.last_child.last_child.is_default
        elif isinstance(self.last_child,BranchTree) :
            return self.last_child.branch_name == "else"

    def add_default_branch(self,default):
        self.add_new_branch(default)

    def add_new_branch(self,new_branch):
        if type(self.last_child) is CaseTree:
            new_default = Is(None)
            if isinstance(new_branch,BranchTree):
                new_default.add_child(new_branch)
            else:
                new_default.expression = new_branch
            self.last_child.add_child(new_default)
        elif isinstance(self.last_child,BranchTree):
            if isinstance(new_branch,BranchTree):
                new_branch.branch_name = 'else if'
                self.add_child(new_branch)
            else:
                new_node = BranchTree()
                new_node.expression  = new_branch
                new_node.branch_name = "else"
                self.add_child(new_node)

    def insert_node_to_head(self, node):
        if type(self.first_child) is CaseTree:
            new_branch = BranchTree()
            new_branch.branch_name = "else"
            new_branch.add_child(self.first_child)
            self.first_child = new_branch
            super(BranchTree,self).insert_node_to_head(node)
        else:
            super().insert_node_to_head(node)

def branch_expression(condition,expression:Union[BaseCell,Branch]):
    '''
    1.接受Assign语句返回的值, assign返回一个元组,包含右值和左值
    2.也可能接受一个Branch实例, 其中包含嵌套条件的结果
    '''
    if isinstance(expression,Branch):
        # 嵌套的分支树，没有表达式
        if expression._tree_node.is_fake_node():
            # 底层为包含Else/Elif的分支树
            # 直接将fake_node作为if节点
            new_node = expression._tree_node
            new_node.condition = condition
        else:
           raise ValueError("Error! Branch_Ctrl() - the root of branch tree is not a fake node")
    elif isinstance(expression,BaseCell):
        # 分支表达式产生的叶子节点
        new_node = BranchTree()
        new_node.condition = condition
        new_node.expression = expression.__node__ # 必须放到expressin中
        new_node.leaf_node_list.append(expression.__node__)
    else:
        raise TypeError("Error! Illegal expression in a Branch")

    return new_node


def If(condition:Cell):
    '''
    分支控制

    example:

        C @= If(A == B)(
                If(C > D)(
                    D+E
                ).Elif(C == D)(
                    E*2
                ).Else(
                    F
                )
            ).Else(
                G
            )
    '''

    def if_expression(expression:Union[BaseCell,Branch]):
        '''
        1.接受Assign语句返回的值，assign返回一个元组,包含右值和左值
        2.也可能接受一个Branch实例，其中包含嵌套条件的结果 ，TODO
        '''

        new_node = branch_expression(condition.__node__,expression)
        new_node.branch_name = "if"

        new_root = BranchRoot()
        new_root.add_child(new_node)
        new_root.leaf_node_list.extend(new_node.leaf_node_list)

        return ElifBranch(new_root)

    return if_expression

'''
Case 语句
'''
def Case(C:Cell):
    top_branch  = Branch(BranchRoot())
    case_branch = CaseTree()
    case_branch.condition = C.__node__
    top_branch._tree_node.add_child(case_branch)

    def get_expression(*T:Iterable[Is]):
        default_case = None
        for case_node in T:
            if case_node.is_default:
                default_case = case_node
            else:
                case_branch.add_child(case_node)
            top_branch._tree_node.leaf_node_list.extend(case_node.leaf_node_list)
        if default_case is not None:
            case_branch.add_child(default_case)

        return top_branch

    return get_expression


def concat(*args:Tuple[Cell]) -> Cell:
    '''
    concatenate one or more cells into a bus

    输入: 一个或多个Cell
    '''

    tmp_op_cell = Cell(OperatorNode(","))
    tmp_op_cell.__node__.assign_list = []

    for cell in args:
        if isinstance(cell,Cell):
            tmp_op_cell.__node__.assign_list.append(cell.__node__)
        else:
            raise TypeError("Function concat(): args must be Cell")


    return tmp_op_cell

def Dec(num:int,width:Optional[int] = None, signed:Optional[bool] = None):
    '''
    返回十进制数字
    num     : 输入的十进制数字
    width   : 指定位宽
    signed  : 是否为有符号数
    '''

    return Num(num,width,signed,'d')


def Bin(num:int,width:Optional[int] = None, signed:Optional[bool] = None):
    '''
    返回十进制数字
    num     : 输入的十进制数字
    width   : 指定位宽
    signed  : 是否为有符号数
    '''

    return Num(num,width,signed,'b')

def Hex(num:int,width:Optional[int] = None, signed:Optional[bool] = None):
    '''
    返回十进制数字
    num     : 输入的十进制数字
    width   : 指定位宽
    signed  : 是否为有符号数
    '''

    return Num(num,width,signed,'h')

def Flipped(intf:Container):
    '''
    翻转接口中所有Cell的方向
    注意!!! container/interface 本身的io方向不需要修改
    '''

    for cell in intf:
        if isinstance(cell,RealCell):
            if cell.is_input :
                cell.as_output()
            elif cell.is_output:
                cell.as_input()
            else:
                #TODO
                raise Exception("cannot flip a internal signal")
        elif isinstance(cell,Container):
            cell = Flipped(cell)

    return intf


def connect(if_1:Interface,if_2:Interface):
    '''
        连接两个模块的接口，自动判断方向, 并连接。
        只有在两个Interface中名称完全相同的信号才能自动连接
    '''
    l1 = if_1.__node__.node_list.copy()
    l2 = if_2.__node__.node_list.copy()

    for i in range(len(l1)):
        if l1[i].is_input() and (l1[i].assign_list is not None or l1[i].branch_driver is not None) :
            # l1是input并且已经存在driver了，直接跳过
            ADD_DEBUG(2,if_1,if_2,l1[i],True)
            continue

        n1_name = l1[i].get_name_in_container(if_1.__node__)

        for j in range(len(l2)):
            if n1_name == l2[j].get_name_in_container(if_2.__node__):
                n2 = l2.pop(j)
                if l1[i].is_input() and n2.is_output():
                    l1[i].assign_list = (n2,)
                elif l1[i].is_output and n2.is_input():
                    if n2.assign_list is not None:
                        ADD_DEBUG(2,if_1,if_2,n2,False)
                    else:
                        n2.assign_list = (l1[i],)

                break


def AND(i_1:Cell,i_2:Cell) -> Cell:
    return comm_op_wrapper(i_1,i_2,"&&")

def OR(i_1:Cell,i_2:Cell) -> Cell:
    return comm_op_wrapper(i_1,i_2,"||")

def NOT(I:Cell) -> Cell:
    return reduce_op(I,"!")