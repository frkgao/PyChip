"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from collections.abc import Iterable, Sequence
from copy import deepcopy
from typing import Generic, Literal, TypeVar, overload

from pychip.backend.node import OperatorNode, VectorNode, vector_equal_check
from pychip.comm.comm import verilog_pos_sel
from pychip.comm.log import ADD_CHECK, ADD_ERROR
from pychip.frontend.base_cell import BaseCell, Cell
from pychip.frontend.branch import Branch
from pychip.frontend.bundle import Bundle
from pychip.frontend.case import Case, Is
from pychip.frontend.cell import UNKNOWN, Reg, RegInit
from pychip.frontend.io_cell import Logic
from pychip.frontend.syntax import Dec, If

__all__ = []

T = TypeVar("T", covariant=True, bound=BaseCell)


class Vector(Bundle, Generic[T]):
    def __init__(self, n: int, cell):
        """Get a vector object

        Args:
           - n (int): num of the cell in vector, must > 0
           - cell (RealCell | list): the template of the members in the vector
        """

        if n <= 0:
            raise ValueError("n must be a positive number")
        if isinstance(cell, list):  # 创建临时Vector，getitem使用
            self.__vec__.extend(cell)
            for m_cell in cell:
                self.__node__._node_list.append(m_cell.__node__)
        elif isinstance(cell, BaseCell):
            self.__init_vector(n, cell)
            # 处理vector中的interface
            if cell.__node__.is_interface():
                self.__node__.interface_nodes = self.__node__._node_list.copy
            elif (
                cell.__node__.is_vector()
                and cell.__node__.interface_nodes is not None
            ):
                self.__node__.interface_nodes = []
                self.__node__.interface_nodes.extend(cell.__node__._node_list)
        else:
            raise TypeError("Illegal Cell Type in init() of Vector")

    def __init_vector(self, n: int, cell: BaseCell):
        for i in range(n):
            tmp_cell = deepcopy(cell)
            tmp_cell.__node__.cell_name = str(i)
            tmp_cell.__node__.parent_container = self.__node__
            tmp_cell.__node__.container_idx = i
            self.__vec__.append(tmp_cell)
            self.__node__._node_list.append(tmp_cell.__node__)

    def __pre__(self):
        super(Bundle, self).__init__(VectorNode())
        super().__ctn_init__()

    def __post__(self):
        """屏蔽父类方法"""
        return None

    @overload
    def __getitem__(self, idx: int) -> T: ...
    @overload
    def __getitem__(self, s: slice) -> "Vector[T]": ...
    @overload
    def __getitem__(self, c: Cell) -> Branch: ...

    def __getitem__(self, key):
        # TODO, 重载索引检查的打印信息，方便调试
        if isinstance(key, int):
            if key >= self.__len__() or key < 0:
                raise IndexError(
                    f"Index:{key} to Vector"
                    f"is out of its range[{self.__len__() -1}:0]"
                )
            else:
                return self.__vec__[key]
        elif isinstance(key, slice):
            if isinstance(key.start, int) and isinstance(key.stop, int):
                sel_list = verilog_pos_sel(key)
                tmp_vec = Vector(
                    len(sel_list), [self.__vec__[i] for i in sel_list]
                )
                tmp_vec.__node__.parent_container = self.__node__
                tmp_vec.__node__.cell_name = f"[{key.start}:{key.stop}]"
                return tmp_vec
            else:
                raise TypeError("Slice Type to Vector is Not Int")
        elif isinstance(key, Cell):
            case_list = [
                Is(Dec(i)) == self.__vec__[i] for i in range(self.__len__())
            ]
            ADD_CHECK(1, self, key.__node__)
            result = Case(key)(*case_list, default=UNKNOWN)
            result._getitem_flag = True
            result._setitem_driver = self
            return result
        else:
            raise TypeError("Illegal Type found in getitem of Vector")

    def __setitem__(self, key, value):
        if isinstance(key, int):
            self.__vec__[key] = value
            # self.__vec__[key].__node__.as_independent_cell()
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
                        self.__vec__[i].__node__.assign_list = (
                            assign_node[0]._node_list[i - min_idx],
                        )
                    if (
                        branch_driver := value.__node__.branch_driver
                    ) is not None:
                        tmp_branch = branch_driver.replicate()
                        for j in range(len(tmp_branch.leaf_node_list)):
                            tmp_leaf_node = tmp_branch.leaf_node_list[
                                j
                            ]._node_list[i - min_idx]
                            tmp_branch.leaf_node_list[j] = tmp_leaf_node
                        self.__vec__[i].__node__.branch_driver = tmp_branch
            else:
                raise TypeError("Key in slice must be int")
        elif isinstance(key, Cell):
            if value[0] is self:
                driver_cell = value[1]
                if self.__len__() > 0:
                    if type(self.__vec__[0]) == type(driver_cell):
                        if not vector_equal_check(
                            self.__vec__[0].__node__, driver_cell.__node__
                        ):
                            # 只检查第一个元素，如果是mix_vec，则依靠后续的检查
                            ADD_ERROR(
                                14,
                                self.__vec__[0].__node__,
                                driver_cell.__node__,
                            )
                            return
                    elif isinstance(driver_cell, Branch):
                        # 依靠Bundle类中的检查
                        pass
                    else:
                        ADD_ERROR(7, driver_cell)

                for i, cell in enumerate(self.__vec__):
                    if isinstance(driver_cell, Branch):
                        cell @= If(key == Dec(i))(driver_cell.copy())
                    else:
                        cell @= If(key == Dec(i))(driver_cell)
            else:
                raise TypeError("Illegal Operator setitem")

    def reduce(self, operator: Literal["+", "-", "*", "&", "|", "^"]) -> Cell:
        """
        Reduce operation for all Logic element in the vector

        Supported operators: `+`, `-`, `*`, `&`, `|`, `^`
        """

        if operator in ("+", "-", "*", "&", "|", "^"):
            pass
        else:
            raise TypeError("use a Error operator to Vector")

        flatten_list = []
        flatten_list.extend(self.__node__.node_list)
        op_cell = Cell(OperatorNode("vector_reduce"))
        op_cell.__node__.op_info = operator
        op_cell.__node__.assign_list = flatten_list
        return op_cell

    def as_reg(self) -> "Vector[Reg]":
        return super().as_reg()

    def as_reg_init(self) -> "Vector[RegInit]":
        return super().as_reg_init()


def has_interface(cell):
    cell_node = cell.__node__
    return cell_node.is_interface() or (
        cell_node.is_vector() and (cell_node.interface_nodes is not None)
    )


def get_interface_node(cell):
    cell_node = cell.__node__
    if cell_node.is_interface():
        return (cell_node,)
    elif cell_node.is_vector() and cell_node.interface_nodes is not None:
        return cell_node.interface_nodes
    else:
        return ()


class MixedVector(Vector, Generic[T]):
    """
    混合的向量，每个元素可以不同
    """

    def __init__(self, elements: Iterable[BaseCell]):
        super().__ctn_init__()

        ele_tuple = tuple(elements)

        is_interface_vec = tuple(map(has_interface, elements))
        if any(is_interface_vec):
            if all(is_interface_vec):
                self.__node__.interface_nodes = []
                for nodes in map(get_interface_node, elements):
                    self.__node__.interface_nodes.extend(nodes)
            else:
                raise Exception(
                    "Found error when initializing the mixed-vector,\
                                if there is a interface, \
                                all elements must be interface"
                )

        for i, ele in enumerate(ele_tuple):
            ele.__node__.cell_name = str(i)
            ele.__node__.parent_container = self.__node__
            ele.__node__.container_idx = i
            self.__vec__.append(ele)
            self.__node__._node_list.append(ele.__node__)
            # 针对interface需要特别处理


Sequence.register(Vector)
Sequence.register(MixedVector)


_T_vec = TypeVar("_T_vec", Logic, Bundle, covariant=True)


def vector(n: int, element: _T_vec) -> Vector[_T_vec]:
    """generate a new vector for a same cell

    Args:
        n (int): the number of members in vector, must be positive
        element (Union[Logic, Bundle]): \
            the logic repetitively stored in the vector

        Must be the instance of Logic or Bundle

    Example::

        # declare a vector with wires
        a = vector(2,logic(8))  ->  logic [7:0] a_0;
                                    logic [7:0] a_1;

        # declare a vector with registers
        a = vector(2,logic(8)).as_reg()
        a = vector(2,logic(8)).as_reg_init()

        # declare a vector with Bundle
        a = vector(5,BundleXXX())

        # declare a vector with Interface
        a = vector(12,InterfaceXXX())

    """

    if isinstance(element, Bundle):
        if element._get_init_cnt > 1:
            raise Exception(
                "Found a container that was be change the type, "
                "please check the cell"
            )
    elif not isinstance(element, Logic):
        raise Exception(
            "Found a cell that is not a Logic "
            "which is forbidden when initializing the vector"
        )

    return Vector(n, element)


def mixed_vector(elements: Iterable[_T_vec]) -> MixedVector[_T_vec]:
    """get a new vector for different cells

    Args:
        elements (Iterable[Union[Logic, Bundle]]): \
            The cells stored in mixed-vector.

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
