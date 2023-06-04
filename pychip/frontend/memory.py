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

from pychip.frontend.cell import Cell, RealCell
from pychip.frontend.base_cell import BaseCell
from pychip.backend.branch import Branch
from pychip.backend.node import MemoryNode, OperatorNode, ContainerNode
from pychip.comm.log import ADD_CHECK, ADD_ERROR


class MemCell(Cell):

    def __init__(self, node):
        super().__init__(node)
    
    def __imatmul__(self, other):
        return self,other


class Memory(BaseCell):
    '''
    存储器
    '''

    def __init__(self, depth: int, width:int ):
        if depth <= 0 or width <= 0:
            raise ValueError(f"Illegal memory parameters, depth:{depth}, width:{width}")

        super().__init__(MemoryNode())

        self.__node__.mem_width        = width
        self.__node__.mem_depth        = depth


    @property
    def mem_width(self) -> int:
        return self.__node__.mem_width

    @property
    def mem_depth(self) -> int:
        return self.__node__.mem_depth


    def __imatmul__(self, other):
        raise ValueError('Cannot assign value to mem directly!')

    def __getitem__(self, key):
        
        if type(key) is int:
            raise IndexError("Cannot use int to index a memory")
        elif (type(key) is slice) :
            raise IndexError("Cannot use slice to index a memory")
        elif isinstance(key,Cell):

            tmp_op_cell = MemCell(OperatorNode("bit_mux"))
            tmp_op_cell.__node__.op_info = ("rsvd",self.mem_width,self.mem_width)
            tmp_op_cell.__node__.assign_list= (self.__node__,key.__node__)
            return tmp_op_cell    
        else:
            raise TypeError("Illegal Type found in getitem of Vector")

    def __setitem__(self, key, value):
        if key.__node__.is_wire() or key.__node__.is_reg():
            if value[0].__node__.assign_list[0] is self.__node__:
                # 检查
                driver_cell = value[1]
                if isinstance(driver_cell,Cell):
                    # 写mem必须有条件
                    raise TypeError("Losing wr condition of mem")
                elif isinstance(driver_cell,Branch):
                    self.__branch__(driver_cell)
                    self.__node__.wr_addr = key.__node__
                    for node in driver_cell._tree_node.leaf_node_list:
                        if isinstance(node,(ContainerNode,MemoryNode)):
                            ADD_ERROR(7,self.__node__,node)
                            return self
            else:
                raise TypeError("wr addr must be a RealCell")

    def set_clock(self,clock:RealCell):
        self.__node__.default_clk = clock.__node__
        return self

    def set_clock_edge(self,edge:bool):
        self.__node__.clk_posedge = edge
        return self


def ram(width:int,depth:int):
    return Memory(depth,width)