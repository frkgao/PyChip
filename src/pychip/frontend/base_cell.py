"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from pychip.backend.base_node import BaseNode
from pychip.backend.node import NumNode, OperatorNode
from pychip.comm.comm import get_min_width, verilog_range
from pychip.comm.log import ADD_ERROR


class BaseCell:
    __slots__ = ("_BaseCell__node", "__node")

    def __init__(self, node: BaseNode):
        """
        Cell 基类
        """
        self.__node: BaseNode = node

    @property
    def __node__(self):
        """
        获取Cell中的Node
        """
        return self.__node

    @property
    def is_input(self) -> bool:
        return self.__node__.is_input()

    @property
    def is_output(self) -> bool:
        return self.__node__.is_output()

    @property
    def is_io(self) -> bool:
        """
        判断Cell是否为IO
        """
        return self.__node.is_io()

    def __add__(self, other):
        """
        禁止 "+" 操作
        """
        raise TypeError("Error! Operator “+” Forbidden ")

    def __sub__(self, other):
        """
        禁止 "-" 操作
        """
        raise TypeError("Error! Operator “-” Forbidden ")

    def __mul__(self, other):
        """
        禁止 "*" 操作
        """
        raise TypeError("Error! Operator “*” Forbidden ")

    def __truediv__(self, other):
        """
        "/" 操作符重载
        """
        raise TypeError("Error! Operator “/” Forbidden ")

    def __imatmul__(self, other):
        # 禁止赋值
        raise TypeError("Error:assign(@=) something to a Base Cell")

    def __getitem__(self, key):
        # 禁止切片
        raise TypeError("Error:Cannot get slice of a BaseCell")

    def __setitem__(self, key, value):
        raise TypeError("Error:Cannot setitem of a BaseCell")

    def __branch__(self, other):
        if self.__node__.branch_driver is None:
            self.__node__.branch_driver = other.__tree_node__
        else:
            # 已经存在branch,需要判断是否有Else,并在分支后追加
            if not self.__node__.branch_driver.have_default_branch:
                # 不会创造新的driver
                self.__node__.branch_driver.add_new_branch(
                    other.__tree_node__.first_child
                )
                self.__node__.branch_driver.leaf_node_list.extend(
                    other.__tree_node__.first_child.leaf_node_list
                )
            else:
                # Error_010,branch有else语句,无法追加新的branch
                raise ValueError(
                    "Error_010: Cannot append new branch to an Else branch"
                )

    def __len__(self):
        return 0

    def is_container(self) -> bool:
        return self.__node__.is_container()


def op_comm(self, other, op: str):
    tmp_op_cell = Cell(OperatorNode(op))
    tmp_op_cell.__node__.op_info = op
    if self.__node__.is_number():
        self.__node__.assign_list = (other.__node__,)
    elif other.__node__.is_number():
        other.__node__.assign_list = (self.__node__,)
    tmp_op_cell.__node__.assign_list = (self.__node__, other.__node__)
    return tmp_op_cell


def mon_op_comm(self, op: str, op_num: int, pos: bool = True):
    tmp_op_cell = Cell(OperatorNode(op))
    num_node = NumNode()
    num_node.value = op_num
    num_node.min_width = get_min_width(op_num, op_num < 0)
    num_node.signed = op_num < 0
    num_node.assign_list = (self.__node__,)
    tmp_op_cell.__node__.op_info = op
    tmp_op_cell.__node__.assign_list = (
        (num_node, self.__node__) if pos else (self.__node__, num_node)
    )
    return tmp_op_cell


def comm_op_wrapper(self, other, op_str: str):
    if isinstance(other, Cell):
        return op_comm(self, other, op_str)
    if isinstance(other, int):
        return mon_op_comm(self, op_str, other, False)
    if isinstance(other, float):
        return mon_op_comm(self, op_str, int(other))
    raise Exception(f"TypeError! found illegal type of the operand of {op_str}")


def right_op_wrapper(self, other, op_str: str):
    if isinstance(other, int):
        return mon_op_comm(self, op_str, other)
    if isinstance(other, float):
        return mon_op_comm(self, op_str, int(other))
    ADD_ERROR(6, self.__node__, other, op_str)


def reduce_op(cell, op_str):
    tmp_op_cell = Cell(OperatorNode("reduce"))
    tmp_op_cell.__node__.op_info = op_str
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    return tmp_op_cell


class Cell(BaseCell):
    """
    器件类,数字和硬件器件的基类
    """

    def __init__(self, node):
        super().__init__(node)

    def andR(self):
        return reduce_op(self, "&")

    def orR(self):
        return reduce_op(self, "|")

    def xorR(self):
        return reduce_op(self, "^")

    def __add__(self, other):
        """
        "+" 操作符重载
        """
        return comm_op_wrapper(self, other, "+")

    def __sub__(self, other):
        """
        "-" 操作符重载
        """
        return comm_op_wrapper(self, other, "-")

    def __mul__(self, other):
        """
        "*" 操作符重载
        """
        return comm_op_wrapper(self, other, "*")

    def __truediv__(self, other):
        """
        "/" 操作符重载
        """
        return comm_op_wrapper(self, other, "/")

    def __mod__(self, other):
        return comm_op_wrapper(self, other, "%")

    def AND(self, other):
        return comm_op_wrapper(self, other, "&&")

    def OR(self, other):
        return comm_op_wrapper(self, other, "||")

    def __lt__(self, other):
        return comm_op_wrapper(self, other, "<")

    def __le__(self, other):
        return comm_op_wrapper(self, other, "<=")

    def __eq__(self, other):
        return comm_op_wrapper(self, other, "==")

    def __ne__(self, other):
        return comm_op_wrapper(self, other, "!=")

    def __gt__(self, other):
        return comm_op_wrapper(self, other, ">")

    def __ge__(self, other):
        return comm_op_wrapper(self, other, ">=")

    def __and__(self, other):
        return comm_op_wrapper(self, other, "&")

    def __or__(self, other):
        return comm_op_wrapper(self, other, "|")

    def __xor__(self, other):
        return comm_op_wrapper(self, other, "^")

    def __invert__(self):
        return reduce_op(self, "~")

    def __rshift__(self, other):
        return comm_op_wrapper(self, other, ">>")

    def __lshift__(self, other):
        return comm_op_wrapper(self, other, "<<")

    def arith_rshift(self, shamt: "Cell | int") -> "Cell":
        """Arithmetic Right Shift

        Args:
            shamt (Cell | int): the shift amount
        """
        return comm_op_wrapper(self, shamt, ">>>")

    # right operator
    def __rmul__(self, other):
        """
        the multiplication between cell and number:
        cell_c @= cell_a[n * cell_b]
        """
        return right_op_wrapper(self, other, "*")

    def __radd__(self, other):
        """
        the add operation between cell and number:
        cell_c @= cell_a[n + cell_b]
        """
        return right_op_wrapper(self, other, "+")

    def __rsub__(self, other):
        """
        the sub operation between cell and number:
        cell_c @= cell_a[n + cell_b]
        """
        return right_op_wrapper(self, other, "-")

    def __op_bit_sel(self, bit_sel: int):
        """
        位选择,输出单比特结果
        cell[n], n >= 0
        """
        range_str = f"[{bit_sel}]"

        tmp_op_cell = Cell(OperatorNode("slice"))
        tmp_op_cell.__node__.op_info = (range_str, bit_sel, bit_sel)
        tmp_op_cell.__node__.assign_list = (self.__node__,)
        return tmp_op_cell

    def __op_get_no_step(self, start: int, stop: int):
        """
        连续切片, 只需要生成OP临时变量
        """
        range_str = f"[{start}:{stop}]"
        tmp_op_cell = Cell(OperatorNode("slice"))
        tmp_op_cell.__node__.op_info = (
            range_str,
            max(start, stop),
            min(start, stop),
        )
        tmp_op_cell.__node__.assign_list = (self.__node__,)
        return tmp_op_cell

    def __op_get_step(self, sel_list: list[int]):
        """
        带有step的切片操作,生成新的cell
        """

        tmp_op_cell = Cell(OperatorNode("slice_step"))
        tmp_op_cell.__node__.op_info = (sel_list, max(sel_list), min(sel_list))
        tmp_op_cell.__node__.assign_list = (self.__node__,)

        return tmp_op_cell

    def __op_slice_cell(self, start, width: int):
        """
        生成多bit的Mux
        cell[cell:width], width为任意整数
        """
        tmp_op_cell = Cell(OperatorNode("bus_mux"))
        sel_pos = "+" if width > 0 else "-"
        tmp_op_cell.__node__.op_info = (sel_pos, abs(width), abs(width))
        tmp_op_cell.__node__.assign_list = (self.__node__, start.__node__)
        return tmp_op_cell

    def __op_bit_mux(self, sel):
        """
        单比特MUX
        bus[cell]
        """
        tmp_op_cell = Cell(OperatorNode("bit_mux"))
        tmp_op_cell.__node__.op_info = ("reserved", 1, 1)
        tmp_op_cell.__node__.assign_list = (self.__node__, sel.__node__)
        return tmp_op_cell

    def __getitem__(self, key):
        """
        重载 [] 操作符
        """

        if type(self.__node__) is OperatorNode:
            raise TypeError("Cannot use [] on result of operator!")

        if isinstance(key, slice):
            if isinstance(key.start, (int, float)) and isinstance(
                key.stop, (int, float)
            ):
                # start和stop都是int
                key_start = (
                    key.start if isinstance(key.start, int) else int(key.start)
                )
                key_stop = (
                    key.stop if isinstance(key.stop, int) else int(key.stop)
                )
                if key.step is not None:
                    # 存在step
                    if isinstance(
                        key.step, (int, float)
                    ):  # stop,start,step必须全部是int
                        key_step = (
                            key.step
                            if isinstance(key.step, int)
                            else int(key.step)
                        )
                        # 检查step是否合法
                        if key_step == 0:
                            raise IndexError("Step cannot be zero!")
                        elif key_start <= key_stop and key_step < 0:
                            raise IndexError("Step must be positive!")
                        elif key_start >= key_stop and key_step > 0:
                            raise IndexError("Step must be negative!")

                        key_step = (
                            (key_step + 1) if key_step > 0 else (key_step - 1)
                        )
                        sel_list = verilog_range(key_start, key_stop, key_step)
                        return self.__op_get_step(sel_list)
                    else:
                        raise TypeError(
                            "Error type found in step of Slice, "
                            "step must be int"
                        )
                else:
                    # 没有step
                    return self.__op_get_no_step(key_start, key_stop)
            elif isinstance(key.start, Cell):
                # start是cell
                if isinstance(key.stop, (int, float)):
                    key_stop = (
                        key.stop if isinstance(key.stop, int) else int(key.stop)
                    )
                    if key.step is None:
                        return self.__op_slice_cell(key.start, key_stop)
                    else:
                        raise TypeError("Step in Slice of Cell must be of num")

            else:
                raise TypeError("Error type found in slice of Cell")

        elif isinstance(key, (int, float)):
            # 位选择
            key_ = key if isinstance(key, int) else int(key)
            return self.__op_bit_sel(key_)

        elif isinstance(key, Cell):
            # MUX
            return self.__op_bit_mux(key)
        else:
            raise TypeError("Error type found in []")
