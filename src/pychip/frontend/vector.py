"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from copy import copy, deepcopy
from typing import Iterable, Literal, Union

from pychip.backend.branch import Branch
from pychip.backend.node import OperatorNode, UnknownNode, ZeroNode, vector_equal_check
from pychip.comm.comm import verilog_pos_sel
from pychip.comm.log import ADD_CHECK, ADD_ERROR
from pychip.frontend.base_cell import BaseCell, Cell
from pychip.frontend.case import Default
from pychip.frontend.cell import DefaultZero, UnknownX
from pychip.frontend.container import Container, gen_reset_node, get_default_zero
from pychip.frontend.interface import Interface
from pychip.frontend.io_cell import Logic
from pychip.frontend.syntax import Case, Dec, If, Is

__all__ = []


class Vector(Container):
    def __init__(self, n: int, cell):
        """Get a vector object

        Args:
           - n (int): num of the cell in vector, must > 0
           - cell (RealCell | list): the template of the members in the vector
        """

        if n <= 0:
            raise ValueError("n must be a positive number")
        self._Container__vec_len = n
        self.__interface_vec = None
        if isinstance(cell, list):  # 创建临时Vector，getitem使用
            self._Container__vec = cell
            for m_cell in cell:
                self.__node__._node_list.append(m_cell.__node__)
        elif isinstance(cell, BaseCell):
            self.__init_vector(n, cell)
            if isinstance(cell, Interface):
                self.__interface_vec = copy(self._Container__vec)
            elif isinstance(cell, Vector) and cell._get_interface_vec is not None:
                raise
        else:
            raise TypeError("Illegal Cell Type in init() of Vector")

    @property
    def _get_interface_vec(self):
        return self.__interface_vec

    def __init_vector(self, n: int, cell: BaseCell):
        for i in range(n):
            tmp_cell = deepcopy(cell)
            tmp_cell.__node__.cell_name = str(i)
            tmp_cell.__node__.parent_container = self.__node__
            tmp_cell.__node__.container_idx = i
            self._Container__vec.append(tmp_cell)
            self.__node__._node_list.append(tmp_cell.__node__)

    def __post__(self):
        pass

    def _assign_check(self, other) -> bool:
        if other is DefaultZero() or other is UnknownX():
            return True

        if not isinstance(other, Vector):
            return False

        return vector_equal_check(self.__node__, other.__node__)

    def _branch_check(self, other_list) -> bool:
        for i, node in enumerate(other_list):
            if node is ZeroNode or (node is UnknownNode()):
                other_list[i] = gen_reset_node(get_default_zero(self,node))
            elif not vector_equal_check(self.__node__, node):
                return False
        return True

    def __getitem__(self, key):
        # TODO, 重载索引检查的打印信息，方便调试
        if isinstance(key, int):
            if key >= self.__len__() or key < 0:
                raise IndexError(f"Index:{key} to Vector is out of its range[{self.__len__() -1}:0]")
            else:
                return self.__vec__[key]
        elif isinstance(key, slice):
            if isinstance(key.start, int) and isinstance(key.stop, int):
                sel_list = verilog_pos_sel(key)
                tmp_vec = Vector(len(sel_list), [self.__vec__[i] for i in sel_list])
                tmp_vec.__node__.parent_container = self.__node__
                tmp_vec.__node__.cell_name = f"[{key.start}:{key.stop}]"
                return tmp_vec
            else:
                raise TypeError("Slice Type to Vector is Not Int")
        elif isinstance(key, Cell):
            case_list = [Is(Dec(i)._set_depend(key)) == self.__vec__[i] for i in range(self.__len__())]
            case_list.append(Default == self.__vec__[-1])
            ADD_CHECK(1, self, key.__node__)
            result = Case(key)(*case_list)
            result._getitem_flag = True
            result._setitem_driver = self
            return result
        else:
            raise TypeError("Illegal Type found in getitem of Vector")

    def __setitem__(self, key, value):
        if isinstance(key, int):
            self.__vec__[key] = value
            self.__vec__[key].__node__.as_independent_cell()
        elif isinstance(key, slice):
            """
            对应 v1[m:n] @= v2[m:n] 的场景
            """
            if isinstance(key.start, int) and isinstance(key.stop, int):
                sel_list = verilog_pos_sel(key)
                min_idx = min(sel_list)
                for i in sel_list:
                    self.__vec__[i] = value.__vec__[i - min_idx]
                    self.__vec__[i].__node__.as_independent_cell()
                    if (assign_node := value.__node__.assign_list) is not None:
                        self.__vec__[i].__node__.assign_list = (assign_node[0]._node_list[i - min_idx],)
                    if (branch_driver := value.__node__.branch_driver) is not None:
                        tmp_branch = branch_driver.replicate()
                        for j in range(len(tmp_branch.leaf_node_list)):
                            tmp_leaf_node = tmp_branch.leaf_node_list[j]._node_list[i - min_idx]
                            tmp_branch.leaf_node_list[j] = tmp_leaf_node
                        self.__vec__[i].__node__.branch_driver = tmp_branch
            else:
                raise TypeError("Key in slice must be int")
        elif isinstance(key, Cell):
            if value[0] is self:
                driver_cell = value[1]
                if self.__len__() > 0:
                    if type(self.__vec__[0]) == type(driver_cell):
                        if not vector_equal_check(self.__vec__[0].__node__, driver_cell.__node__):
                            # 只检查第一个元素，如果是mix_vec，则依靠后续的检查
                            ADD_ERROR(14, self.__vec__[0].__node__, driver_cell.__node__)
                            return
                    elif isinstance(driver_cell, Branch):
                        # 依靠Container类中的检查
                        pass
                    else:
                        ADD_ERROR(7, driver_cell)

                for i, cell in enumerate(self.__vec__):
                    if isinstance(driver_cell, Branch):
                        cell @= If(key == Dec(i)._set_depend(key))(driver_cell.copy())
                    else:
                        cell @= If(key == Dec(i)._set_depend(key))(driver_cell)
            else:
                raise TypeError("Illegal Operator setitem")

    def reduce(self, operator: Literal["+", "-", "*", "&", "|", "^"]) -> Cell:
        """
        Reduce operation for all Logic element in the vector, only support operator of +, -, *, &, |, ^
        """

        if operator in ("+", "-", "*", "&", "|", "^"):
            pass
        else:
            raise TypeError("use a Error operator to Vector")

        flatten_list = []
        for cell in self.__vec__:
            cell_node = cell.__node__
            if cell_node.is_container():
                flatten_list.extend(cell_node.node_list)
            else:
                flatten_list.append(cell_node)

        op_cell = Cell(OperatorNode("vector_reduce"))
        op_cell.__node__.op_info = operator
        op_cell.__node__.assign_list = flatten_list
        return op_cell


class MixedVector(Vector):
    """
    混合的向量，每个元素可以不同
    """

    def __init__(self, elements: Iterable[BaseCell]):
        self._Container__vec = []
        self._Container__vec_len = 0
        self._Vector__interface_vec = None

        tmp_elements = tuple(elements)

        is_interface_vec = tuple(map(lambda x: isinstance(x, Interface), tmp_elements))
        if any(is_interface_vec):
            if all(is_interface_vec):
                self._Vector__interface_vec = copy(elements)
            else:
                raise Exception(
                    "Found error when initializing the mixed-vector,\
                                if there is a interface, \
                                all elements must be interface"
                )

        for ele in tmp_elements:
            ele.__node__.cell_name = str(self._Container__vec_len)
            ele.__node__.parent_container = self.__node__
            ele.__node__.container_idx = self._Container__vec_len
            self._Container__vec.append(ele)
            self.__node__._node_list.append(ele.__node__)
            self._Container__vec_len += 1
            # 针对interface需要特别处理

            if isinstance(ele, Vector) and ele._get_interface_vec is not None:
                # 禁止在多维向量中例化interface
                raise Exception("Cannot create a multi-dimension vector for interface")


def vector(n: int, cell: Union[Logic, Container]) -> Vector:
    """generate a new vector for a same cell

    Args:
        n (int): the number of members in vector, must be positive
        cell (Union[Logic, Container]): the logic repetitively stored in the vector

        Must be the instance of Logic or Container

    Example::

        # declare a vector with wires
        a = vector(2,logic(8))  ->  logic [7:0] a_0;
                                    logic [7:0] a_1;

        # declare a vector with registers
        a = vector(2,logic(8)).as_reg()
        a = vector(2,logic(8)).as_reg_init()

        # declare a vector with Container
        a = vector(5,ContainerXXX())

        # declare a vector with Interface
        a = vector(12,InterfaceXXX())

    """

    if isinstance(cell, Container):
        if cell._get_init_cnt > 1:
            raise Exception("Found a container that was be change the type, please check the cell")
    elif not isinstance(cell, Logic):
        raise Exception("Found a cell that is not a Logic which is forbidden when initializing the vector")

    return Vector(n, cell)


def mixed_vector(elements: Iterable[Union[Logic, Container]]) -> MixedVector:
    """get a new vector for different cells

    Args:
        elements: The cells stored in mixed-vector. Must be the Iterable of instance of Logic or Container

    Example::

        # construct a mixed-vector by wires with different widths
        a = mixed_vector([logic(i) for i in range(1,5)])
        ->
        logic       a_0;
        logic [1:0] a_1;
        logic [2:0] a_2;
        logic [3:0] a_3;

        # construct a mixed-vector by interface with different parameters
        a = mixed_vector([InterfaceXXX(i) for i in range(1,5)])

    """
    return MixedVector(elements)
