'''
Copyright 2024 gaoxuchao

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

from typing import Iterable, Literal
from pychip.frontend.base_cell import BaseCell, Cell, comm_op_wrapper, DefaultZero
from copy import deepcopy
from pychip.comm.comm import verilog_pos_sel
from pychip.frontend.container import Container
from pychip.backend.node import VectorNode, vector_equal_check, node_equal_check
from pychip.frontend.syntax import Case, Is, Dec, If
from pychip.frontend.case import Default
from pychip.comm.log import ADD_CHECK, ADD_ERROR
from pychip.backend.branch import Branch


class Vector(Container):
    '''
    向量容器
    '''

    def __init__(self, n: int, cell):
        '''
        n: num of the cell in vector, an int > 0
        '''
        if n <= 0:
            raise ValueError("n must be a positive number")

        self.__vec_len = n
        self.__vec = []

        if type(cell) is list:  # 创建临时Vector，getitem使用
            self.__vec = cell
            for m_cell in cell:
                self.__add_node_to_list(m_cell)
        elif isinstance(cell, BaseCell):
            self.__init_vector(self.__vec_len, cell)
        else:
            raise TypeError("Illegal Cell Type in init() of Vector")

    def __add_node_to_list(self, cell):
        self.__node__._node_list.append(cell.__node__)

    def __init_vector(self, n: int, cell: BaseCell):
        for i in range(n):
            tmp_cell = deepcopy(cell)
            tmp_cell.__node__.cell_name = str(i)
            tmp_cell.__node__.parent_container = self.__node__
            self.__vec.append(tmp_cell)
            self.__add_node_to_list(tmp_cell)

    def __pre__(self):
        super(Container, self).__init__(VectorNode())

    def __post__(self):
        self.__setvec__(self.__vec)

    def _assign_check(self, other) -> bool:

        if id(other) == id(DefaultZero()):
            return True

        if not isinstance(other, Vector):
            return False

        return vector_equal_check(self.__node__, other.__node__)

    def _branch_check(self, other_list) -> bool:
        for node in other_list:
            if not isinstance(node, VectorNode):
                return False
            if not vector_equal_check(self.__node__, node):
                return False
        return True

    def __getitem__(self, key):

        # TODO, 重载索引检查的打印信息，方便调试
        if type(key) is int:
            if key >= self.__v_len__ or key < 0:
                raise IndexError(f"Index:{key} to Vector is out of its range[{self.__v_len__ -1}:0]")
            else:
                return self.__vec__[key]
        elif (type(key) is slice):
            if type(key.start) is int and type(key.stop) is int:
                sel_list = verilog_pos_sel(key)
                tmp_vec = Vector(
                    len(sel_list), [self.__vec__[i] for i in sel_list])
                tmp_vec.__node__.parent_container = self.__node__
                tmp_vec.__node__.cell_name = f"[{key.start}:{key.stop}]"
                return tmp_vec
            else:
                raise TypeError("Slice Type to Vector is Not Int")
        elif isinstance(key, Cell):
            case_list = [Is(Dec(i)._set_depend(key)) == self.__vec__[i]
                         for i in range(self.__len__())]
            case_list.append(Default == self.__vec__[-1])
            ADD_CHECK(1, self, key.__node__)
            result = Case(key)(*case_list)
            result._getitem_flag = True
            result._setietm_driver = self
            return result

        else:
            raise TypeError("Illegal Type found in getitem of Vector")

    def __setitem__(self, key, value):
        if type(key) is int:
            self.__vec__[key] = value
            self.__vec__[key].__node__.as_independent_cell()
        elif type(key) is slice:
            if (type(key.start) is int) and (type(key.stop) is int):
                self.__vec__[key] = value.__vec__[key]
                for cell in self.__vec__[key]:
                    cell.__node__.as_independent_cell()
            else:
                raise TypeError("Key in slice must be int")
        elif isinstance(key, Cell):
            if value[0] is self:
                driver_cell = value[1]
                if self.__len__() > 0:
                    if type(self.__vec[0]) == type(driver_cell):
                        if node_equal_check(self.__vec[0].__node__, driver_cell.__node__) == False:
                            # 只检查第一个元素，如果是mix_vec，则依靠后续的检查
                            ADD_ERROR(
                                14, self.__vec[0].__node__, driver_cell.__node__)
                            return
                    elif isinstance(driver_cell, Branch):
                        # 依靠Container类中的检查
                        pass
                    else:
                        ADD_ERROR(7, driver_cell)

                idx = 0
                for cell in self.__vec:
                    if isinstance(driver_cell, Branch):
                        cell @= If(key == Dec(idx)._set_depend(key)
                                   )(driver_cell.copy())
                    else:
                        cell @= If(key == Dec(idx)._set_depend(key)
                                   )(driver_cell)
                    idx += 1
            else:
                raise TypeError("Illegal Operator setitem")

    def reduce(self, operator: Literal["+", "-", "*", "&", "|", "^"]):
        '''
        支持递归操作：+, -, *, &, |, ^
        TODO, 支持任意维度的reduce
        '''

        if operator in ("+", "-", "*", "&", "|", "^"):
            pass
        else:
            raise TypeError("use a Error operator to Vector")

        tmp_cell = self.__vec__[0]
        for i in range(1, self.__v_len__):
            tmp_cell = comm_op_wrapper(tmp_cell, self.__vec__[i], operator)

        return tmp_cell


class MixedVector(Vector):
    '''
    混合的向量，每个元素可以不同
    '''

    def __init__(self, elements: Iterable[BaseCell]):
        self.__vec = []
        self.__vec_len = 0
        for ele in elements:
            ele.__node__.cell_name = str(self.__vec_len)
            ele.__node__.parent_container = self.__node__
            self.__vec.append(ele)
            self.__node__._node_list.append(ele.__node__)
            self.__vec_len += 1

    def __post__(self):
        self.__setvec__(self.__vec)


def vector(n: int, cell: BaseCell):
    return Vector(n, cell)


def mixed_vector(elements: Iterable[BaseCell]):
    return MixedVector(elements)
