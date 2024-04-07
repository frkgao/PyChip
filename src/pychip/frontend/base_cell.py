"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Iterable, List, Literal, Union

from pychip.backend.base_node import BaseNode
from pychip.backend.branch import Branch
from pychip.backend.node import ContainerNode, NumNode, OperatorNode, ZeroNode
from pychip.comm.comm import singleton, verilog_range
from pychip.comm.log import ADD_ERROR, ERROR

__all__ = []


class BaseCell:
    __slots__ = ("_BaseCell__node", "__node")

    def __init__(self, node: BaseNode):
        """
        Cell 基类
        """
        self.__node = node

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
        return self.__node.is_io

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
    tmp_op_cell = Cell(OperatorNode("mon_op"))
    tmp_op_cell.__node__.op_info = (pos, op, op_num)
    tmp_op_cell.__node__.assign_list = (self.__node__,)
    return tmp_op_cell


def comm_op_wrapper(self, other, op_str: str):
    if isinstance(other, int):
        return mon_op_comm(self, op_str, other, False)
    elif isinstance(other, Cell):
        return op_comm(self, other, op_str)
    else:
        ADD_ERROR(6, self.__node__, other, op_str)


def right_op_wrapper(self, other, op_str: str):
    if isinstance(other, int):
        return mon_op_comm(self, op_str, other)
    else:
        ADD_ERROR(6, self.__node__, other, op_str)


def reduce_op(cell, op_str):
    tmp_op_cell = Cell(OperatorNode("reduce"))
    tmp_op_cell.__node__.op_info = op_str
    tmp_op_cell.__node__.assign_list = (cell.__node__,)
    return tmp_op_cell


class Cell(BaseCell):
    """
    器件类，数字和硬件器件的基类
    """

    def __init__(self, node):
        super().__init__(node)

    def reduce(self, operator: Literal["+", "&", "|", "^"]):
        """
        reduce operator, support operator [+, &, |, ^]
        """
        if operator not in ("+", "&", "|", "^"):
            ADD_ERROR(11, self.__node__, operator)
        else:
            return reduce_op(self, operator)

    def andR(self):
        return self.reduce("&")

    def orR(self):
        return self.reduce("|")

    def xorR(self):
        return self.reduce("^")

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

    def arith_rshift(self, shamt:Union["Cell"|int]) -> "Cell":
        """Arithmetic Right Shift

        Args:
            shamt (Cell|int): the shift amount
        """
        return comm_op_wrapper(self, shamt, ">>>")

    # right operator
    def __rmul__(self, other):
        """
        常数乘法，只能在切片中使用，如：
        cell_c @= cell_a[n * cell_b]
        """
        return right_op_wrapper(self, other, "*")

    def __radd__(self, other):
        """
        常数加法，只能在切片中使用，如：
        cell_c @= cell_a[n + cell_b]
        """
        return right_op_wrapper(self, other, "+")

    def __rsub__(self, other):
        """
        常数加法，只能在切片中使用，如：
        cell_c @= cell_a[n + cell_b]
        """
        return right_op_wrapper(self, other, "-")

    def __op_get_no_step(self, start: int, stop: int):
        """
        连续切片, 只需要生成OP临时变量
        """
        range_str = f"[{start}:{stop}]"
        tmp_op_cell = Cell(OperatorNode("slice"))
        tmp_op_cell.__node__.op_info = (range_str, max(start, stop), min(start, stop))
        tmp_op_cell.__node__.assign_list = (self.__node__,)
        return tmp_op_cell

    def __op_get_step(self, sel_list: List[int]):
        """
        带有step的切片操作，生成新的cell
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

    def __op_bit_sel(self, bit_sel: int):
        """
        位选择，输出单比特结果
        cell[n], n >= 0
        """
        range_str = f"[{bit_sel}]"

        tmp_op_cell = Cell(OperatorNode("slice"))
        tmp_op_cell.__node__.op_info = (range_str, bit_sel, bit_sel)
        tmp_op_cell.__node__.assign_list = (self.__node__,)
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
            if isinstance(key.start, (int, float)) and isinstance(key.stop, (int, float)):
                # start和stop都是int
                key_start = key.start if isinstance(key.start, int) else int(key.start)
                key_stop = key.stop if isinstance(key.stop, int) else int(key.stop)
                if key.step is not None:
                    # 存在step
                    if isinstance(key.step, (int, float)):  # stop,start,step必须全部是int
                        key_step = key.step if isinstance(key.step, int) else int(key.step)
                        # 检查step是否合法
                        if key_step == 0:
                            raise IndexError("Step cannot be zero!")
                        elif (key_start <= key_stop and key_step < 0):
                            raise IndexError("Step must be positive!")
                        elif (key_start >= key_stop and key_step > 0):
                            raise IndexError("Step must be negative!")

                        if key_step == 1 or key_step == -1:
                            # 相当于没有step
                            return self.__op_get_no_step(key_start, key_stop)
                        else:
                            sel_list = verilog_range(key_start, key_stop, key_step)

                            return self.__op_get_step(sel_list)
                    else:
                        raise TypeError("Error type found in step of Slice, step must be int")
                else:
                    # 没有step
                    return self.__op_get_no_step(key_start, key_stop)
            elif isinstance(key.start, Cell):
                # start是cell
                if isinstance(key.stop, (int, float)):
                    key_stop = key.stop if isinstance(key.stop, int) else int(key.stop)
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


@singleton
class DefaultZero(Cell):
    def __init__(self):
        """
        A cell represents zero that could adapt to loader(cells/containers) in any type and width

        Example::

            a = wire(1)
            b = reg(2)
            c = containerXXX() # with the 2 members of a and b in it

            a @= DefaultZero
            b @= DefaultZero
            c @= DefaultZero

             ->

            logic       a;
            logic [1:0] b;
            logic       c_a;
            logic [2:0] c_b;
            ...
            assign a = '0;
            assign b = '0;
            assign c_a = '0;
            assign c_b = '0;
            ...
        """
        super().__init__(ZeroNode)

    def __getitem__(self, key):
        raise Exception("Cannot index a default zero '0")

    def __setitem__(self, key, value):
        raise Exception("Cannot index a default zero '0")


class RealCell(Cell):
    """
    RTL级的器件类型
    """

    def __init__(self, node):
        super().__init__(node)

    def __imatmul__(self, other):
        """
        @= 操作符重载
        """

        if isinstance(other, Branch):
            if not self.__node__.independent_flag:
                self.__node__.assign_list = None
                self.__node__.branch_driver = None
            self.__branch__(other)
            for node in other._tree_node.leaf_node_list:
                if isinstance(node, ContainerNode):
                    ADD_ERROR(7, self.__node__, node)
            self.__node__.as_independent_cell()
        elif isinstance(other, Cell):
            # 如果已存在直接赋值，则会覆盖之前的赋值
            self.__node__.assign_list = (other.__node__,)
            self.__node__.as_independent_cell()
            if other.__node__.is_number():
                other.__node__.assign_list = (self.__node__,)
        else:
            ADD_ERROR(7, self.__node__, other)

        return self

    def __match_cell(self, other: Cell):
        if other.__node__.is_number() or other.__node__.is_wire() or other.__node__.is_reg():
            return self == other
        else:
            raise TypeError("only can compare between cells of number/reg/wire")

    def __match_pattern(self, pattern: str):
        tmp_str = pattern.replace("_", "").lower()
        base_type = tmp_str[0]
        if base_type != "b" and base_type != "h":
            ERROR(
                99,
                f"Format error, the pattern must begin with the 'b' or 'h', But input Pattern is {pattern}",
            )
        base = 2 if base_type == "b" else 16
        tmp_str = tmp_str[1:]
        cmp_step = 1 if base_type == "b" else 4
        legal_char = "01" if base_type == "b" else ("0123456789abcd")
        cmp_len = len(tmp_str) * cmp_step
        cmp_sections = []
        cmp_str_tmp = []
        start_loc = cmp_len - 1
        for char in tmp_str:
            cmp_len -= cmp_step
            if char == "x":
                if len(cmp_str_tmp) != 0:
                    cmp_sections.append((start_loc, cmp_len, "".join(cmp_str_tmp)))
                    cmp_str_tmp.clear()
                start_loc = cmp_len - 1
            elif char in legal_char:
                cmp_str_tmp.append(char)
            else:
                raise TypeError(f"Found illegal char: {char} in pattern '{pattern}'")

        if len(cmp_str_tmp) != 0:
            cmp_sections.append((start_loc, cmp_len, "".join(cmp_str_tmp)))
            cmp_str_tmp.clear()

        match_all_cell = Cell(OperatorNode("&&"))
        match_all_cell.__node__.assign_list = []
        for cmp_section in cmp_sections:
            tmp_cell = self[cmp_section[0] : cmp_section[1]]
            num_node = NumNode()
            num_node.value = int(cmp_section[2], base)
            num_node.base = base_type
            num_node._width = cmp_section[0] - cmp_section[1] + 1
            match_op = Cell(OperatorNode("=="))
            match_op.__node__.assign_list = (tmp_cell.__node__, num_node)
            match_all_cell.__node__.assign_list.append(match_op.__node__)
        return match_all_cell

    def match(self, *args: Union[Cell, str, Iterable[Cell], Iterable[str]]):
        """Match the cell with number, pattern or other signals

        1. Match with Number
            a.match(Bin(1)) -> a == 'b1
        2. Match with signals
            a.match(b) -> a == b
        3. Match with pattern
            a.match('b011X_0010') -> a[7:5] == 3'b001 && a[3:0] == 4'b0010
            a.match('hx900_AbCd') -> a[27:16] == 12'h900 && a[15:0] == 16'hABCD
        4. Multiple matches
            a.match(Bin(4), 'b011x_0010') ->
            (a = 'b100) || (a[7:5] == 3'b001 && a[3:0] == 4'b0010)

        Raises:
            TypeError: If arguments are not Number/Signal or illegal pattern

        """

        tmp_op_cell = Cell(OperatorNode("||"))
        tmp_op_cell.__node__.assign_list = []
        for i in range(len(args)):
            if isinstance(args[i], Cell):
                tmp_cell = self.__match_cell(args[i])
            elif isinstance(args[i], str):
                tmp_cell = self.__match_pattern(args[i])
            else:
                raise TypeError("cannot match the cell or pattern{args[i]}")
            tmp_op_cell.__node__.assign_list.append(tmp_cell.__node__)
        return tmp_op_cell

    def as_signed(self):
        """declare a singed cell

        Returns:
            RealCell: the cell declared

        Example::

            a = wire(10).as_signed() -> logic signed [9:0] a # (in verilog)
        """
        self.__node__.signed = True
        return self
