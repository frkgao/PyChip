"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from pychip.backend.node import ContainerNode, MemoryNode, OperatorNode
from pychip.comm.log import ADD_ERROR
from pychip.frontend.base_cell import BaseCell, Cell
from pychip.frontend.branch import Branch
from pychip.frontend.cell import RealCell

__all__ = []


class MemCell(Cell):
    def __init__(self, node):
        super().__init__(node)

    def __imatmul__(self, other):
        return self, other


class Memory(BaseCell):
    """
    存储器
    """

    def __init__(self, depth: int, width: int):
        if depth <= 0 or width <= 0:
            raise ValueError(
                "Illegal memory parameters, " f"depth:{depth}, width:{width}"
            )

        super().__init__(MemoryNode())

        self.__node__.mem_width = width
        self.__node__.mem_depth = depth

    @property
    def mem_width(self) -> int:
        return self.__node__.mem_width

    @property
    def mem_depth(self) -> int:
        return self.__node__.mem_depth

    def __imatmul__(self, other):
        raise ValueError("Cannot assign value to mem directly!")

    def __getitem__(self, key):
        if isinstance(key, int):
            raise IndexError("Cannot use int to index a memory")
        elif isinstance(key, slice):
            raise IndexError("Cannot use slice to index a memory")
        elif isinstance(key, Cell):
            tmp_op_cell = MemCell(OperatorNode("bit_mux"))
            tmp_op_cell.__node__.op_info = (
                "reserved",
                self.mem_width,
                self.mem_width,
            )
            tmp_op_cell.__node__.assign_list = (self.__node__, key.__node__)
            return tmp_op_cell
        else:
            raise TypeError("Illegal Type found in getitem of Vector")

    def __setitem__(self, key, value):
        if key.__node__.is_wire() or key.__node__.is_reg():
            if value[0].__node__.assign_list[0] is self.__node__:
                # 检查
                driver_cell = value[1]
                if isinstance(driver_cell, Cell):
                    # 写mem必须有条件
                    raise TypeError("Losing wr condition of mem")
                elif isinstance(driver_cell, Branch):
                    self.__branch__(driver_cell)
                    self.__node__.wr_addr = key.__node__
                    for node in driver_cell.__tree_node__.leaf_node_list:
                        if isinstance(node, (ContainerNode, MemoryNode)):
                            ADD_ERROR(7, self.__node__, node)
                            return self
            else:
                raise TypeError("wr addr must be a RealCell")

    def set_clock(self, clock: RealCell):
        self.__node__.default_clk = clock.__node__
        return self

    def set_clock_edge(self, edge: bool):
        self.__node__.clk_posedge = edge
        return self


def ram(width: int, depth: int):
    return Memory(depth, width)
