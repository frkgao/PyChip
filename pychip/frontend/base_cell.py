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


from pychip.backend.base_node import BaseNode

class BaseCell():
    __slots__ = ('_BaseCell__node',)
    def __init__(self,node:BaseNode):
        '''
        Cell 基类
        '''
        self.__node        = node

    @property
    def __node__(self):
        '''
        获取Cell中的Node
        '''
        return self.__node

    @property
    def is_io(self) -> bool:
        '''
        判断Cell是否为IO
        '''
        return self.__node.is_io

    def __add__(self,other):
        '''
        禁止 "+" 操作
        '''
        raise TypeError("Error! Operator “+” Forbidden ")

    def __sub__(self,other):
        '''
        禁止 "-" 操作
        '''
        raise TypeError("Error! Operator “-” Forbidden ")

    def __mul__(self,other):
        '''
        禁止 "*" 操作
        '''
        raise TypeError("Error! Operator “*” Forbidden ")

    def __truediv__(self,other):
        '''
        "/" 操作符重载
        '''
        raise TypeError("Error! Operator “/” Forbidden ")

    def __imatmul__(self,other):
        # 禁止赋值
        raise TypeError("Error:assign(@=) something to a Base Cell")

    def __getitem__(self, key):
        # 禁止切片
        raise TypeError("Error:Cannot get slice of a BaseCell")

    def __setitem__(self,key,value):
        raise TypeError("Error:Cannot setitem of a BaseCell")

    def __branch__(self,other):
        if self.__node__.branch_driver is None:
            self.__node__.branch_driver = other._tree_node
        else:
            # 已经存在branch，需要判断是否有Else，并在分支后追加
            if not self.__node__.branch_driver.have_default_branch:
                # 不会创造新的driver
                self.__node__.branch_driver.add_new_branch(other._tree_node.first_child)
                self.__node__.branch_driver.leaf_node_list.extend(other._tree_node.first_child.leaf_node_list)
            else:
                # Error_010，branch有else语句，无法追加新的branch
                raise ValueError("Error_010: Cannot append new branch to an Else branch")

    def __len__(self):
        return 0       