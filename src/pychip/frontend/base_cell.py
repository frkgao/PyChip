"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Generic, Optional, TypeVar, Union

from ..backend.node import NumNode, OperatorNode, WireNode
from ..comm.comm import get_min_width, verilog_range
from ..comm.exception import PyChipIndexError, PyChipTypeError, PyChipValueError
from ..comm.log import add_error

_T_Nodes = TypeVar("_T_Nodes", WireNode, OperatorNode)


class BaseCell(Generic[_T_Nodes]):
    __slots__ = ("_BaseCell__node", "__node")

    def __init__(self, node: _T_Nodes):
        """
        Cell 基类
        """
        self.__node = node

    @property
    def __node__(self) -> _T_Nodes:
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
        return self.__node__.is_io()

    def __add__(self, other):
        """
        禁止 "+" 操作
        """
        raise PyChipTypeError("Error! Operator “+” Forbidden ")

    def __sub__(self, other):
        """
        禁止 "-" 操作
        """
        raise PyChipTypeError("Error! Operator “-” Forbidden ")

    def __mul__(self, other):
        """
        禁止 "*" 操作
        """
        raise PyChipTypeError("Error! Operator “*” Forbidden ")

    def __truediv__(self, other):
        """
        "/" 操作符重载
        """
        raise PyChipTypeError("Error! Operator “/” Forbidden ")

    def __imatmul__(self, other):
        # 禁止赋值
        raise PyChipTypeError("Error:assign(@=) something to a Base Cell")

    def __getitem__(self, key):
        # 禁止切片
        raise PyChipTypeError("Error:Cannot get slice of a BaseCell")

    def __setitem__(self, key, value):
        raise PyChipTypeError("Error:Cannot setitem of a BaseCell")

    def __len__(self):
        return 0

    def is_container(self) -> bool:
        return self.__node__.is_container()


def op_comm(self: "Cell", other, op: str):
    tmp_op_cell = Cell(OperatorNode(op))
    tmp_op_cell.__node__.op_info = op
    if self.__node__.is_number():
        self.__node__.assign_list = (other.__node__,)
    elif other.__node__.is_number():
        other.__node__.assign_list = (self.__node__,)
    tmp_op_cell.__node__.assign_list = (self.__node__, other.__node__)
    return tmp_op_cell


def rop_comm(self: "Cell", op: str, op_num: int, pos: bool = True):
    tmp_op_cell = Cell(OperatorNode(op))
    num_node = NumNode()
    num_node.value = op_num
    num_node.min_width = get_min_width(op_num, op_num < 0)
    if op == ">>" or op == "<<" or op == ">>>":
        num_node.signed = False
    elif op_num >= 0:
        num_node.signed = self.__node__.signed
    else:
        num_node.signed = True
    num_node.assign_list = (self.__node__,)
    tmp_op_cell.__node__.op_info = op
    tmp_op_cell.__node__.assign_list = (
        (num_node, self.__node__) if pos else (self.__node__, num_node)
    )
    return tmp_op_cell


def comm_op_wrapper(self: "Cell", other, op_str: str):
    if isinstance(other, Cell):
        return op_comm(self, other, op_str)
    if isinstance(other, int):
        return rop_comm(self, op_str, other, False)
    if isinstance(other, float):
        return rop_comm(self, op_str, int(other))
    raise PyChipTypeError(
        "TypeError! found illegal type of the operand "
        f"for operation: {op_str}"
    )


def right_op_wrapper(self: "Cell", other, op_str: str):
    if isinstance(other, int):
        return rop_comm(self, op_str, other)
    if isinstance(other, float):
        return rop_comm(self, op_str, int(other))
    add_error(6, self.__node__, other, op_str)


def reduce_op(cell: "Cell", op_str):
    tmp_op_cell = Cell(OperatorNode("reduce"))
    tmp_op_cell.__node__.op_info = op_str
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    return tmp_op_cell


def mon_op(cell: "Cell", op_str):
    "Monocular operation"
    tmp_op_cell = Cell(OperatorNode("mon_op"))
    tmp_op_cell.__node__.op_info = op_str
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    return tmp_op_cell


def comm_sign_gen(cell: "Cell"):
    sign = True
    for node in cell.__node__.assign_list:
        sign = sign and node.signed
    cell.__node__.signed = sign
    return cell


def shifter_sign_gen(cell: "Cell"):
    cell.__node__.signed = cell.__node__.assign_list[0].signed

    return cell


class Cell(BaseCell):
    """
    器件类,数字和硬件器件的基类
    """

    def __init__(self, node: Union[WireNode, OperatorNode]):
        super().__init__(node)

    def andR(self):
        return mon_op(self, "&")

    def orR(self):
        return mon_op(self, "|")

    def xorR(self):
        return mon_op(self, "^")

    def __add__(self, other):
        """
        "+" 操作符重载
        """
        return comm_sign_gen(comm_op_wrapper(self, other, "+"))

    def __sub__(self, other):
        """
        "-" 操作符重载
        """
        return comm_sign_gen(comm_op_wrapper(self, other, "-"))

    def __mul__(self, other):
        """
        "*" 操作符重载
        """
        return comm_sign_gen(comm_op_wrapper(self, other, "*"))

    def __truediv__(self, other):
        """
        "/" 操作符重载
        """
        return comm_sign_gen(comm_op_wrapper(self, other, "/"))

    def __mod__(self, other):
        return comm_sign_gen(comm_op_wrapper(self, other, "%"))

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
        return comm_sign_gen(comm_op_wrapper(self, other, "&"))

    def __or__(self, other):
        return comm_sign_gen(comm_op_wrapper(self, other, "|"))

    def __xor__(self, other):
        return comm_sign_gen(comm_op_wrapper(self, other, "^"))

    def __invert__(self):
        return comm_sign_gen(mon_op(self, "~"))

    def __rshift__(self, other):
        if isinstance(other, (int, float)) and other < 0:
            raise PyChipValueError("Cannot shift by a negative numbers")
        return shifter_sign_gen(comm_op_wrapper(self, other, ">>"))

    def __lshift__(self, other):
        if isinstance(other, (int, float)) and other < 0:
            raise PyChipValueError("Cannot shift by a negative numbers")
        return shifter_sign_gen(comm_op_wrapper(self, other, "<<"))

    def arith_rshift(self, shamt: "Cell | int") -> "Cell":
        """Arithmetic Right Shift

        Args:
            shamt (Cell | int): the shift amount
        """
        if isinstance(shamt, (int, float)) and shamt < 0:
            raise PyChipValueError("Cannot shift by a negative numbers")
        return shifter_sign_gen(comm_op_wrapper(self, shamt, ">>>"))

    # right operator
    def __rmul__(self, other):
        """
        the multiplication between cell and number:
        cell_c @= cell_a[n * cell_b]
        """
        return comm_sign_gen(right_op_wrapper(self, other, "*"))

    def __radd__(self, other):
        """
        the add operation between cell and number:
        cell_c @= cell_a[n + cell_b]
        """
        return comm_sign_gen(right_op_wrapper(self, other, "+"))

    def __rsub__(self, other):
        """
        the sub operation between cell and number:
        cell_c @= cell_a[n + cell_b]
        """
        return comm_sign_gen(right_op_wrapper(self, other, "-"))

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
            raise PyChipTypeError("Cannot use [] on result of operator!")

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
                            raise PyChipIndexError("slice step cannot be zero!")
                        elif key_start <= key_stop and key_step < 0:
                            raise PyChipIndexError(
                                "Step must be positive when!"
                                " the start is less than stop"
                            )
                        elif key_start >= key_stop and key_step > 0:
                            raise PyChipIndexError(
                                "Step must be negative when!"
                                " the start is less than stop"
                            )

                        if abs(key_step) == 1:
                            return self.__op_get_no_step(key_start, key_stop)

                        sel_list = verilog_range(key_start, key_stop, key_step)
                        return self.__op_get_step(sel_list)
                    else:
                        raise PyChipTypeError(
                            f"Found illegal type [{type(key.step)}] for "
                            "the step in the slice, which must be int"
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
                raise PyChipTypeError(
                    f"Found illegal type [start:{type(key.start)} and "
                    f"stop:{type(key.stop)}] in slice of the Cell"
                )

        elif isinstance(key, (int, float)):
            # 位选择
            key_ = key if isinstance(key, int) else int(key)
            return self.__op_bit_sel(key_)

        elif isinstance(key, Cell):
            # MUX
            return self.__op_bit_mux(key)
        else:
            raise PyChipTypeError(
                f"Found illegal type [key:{type(key)} in slice of the Cell"
            )

    @property
    def get_width(self) -> Optional[int]:
        return self.__node__._width

    @property
    def is_signed(self) -> bool:
        return self.__node__.signed
