"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from abc import ABCMeta, abstractmethod
from inspect import getsourcefile, getsourcelines
from pathlib import Path
from types import MethodType
from typing import Any, Generic, Literal, TypeVar, overload

from ..backend.node import ContainerNode, UnknownNode, UnPackNode, ZeroNode
from ..comm.comm import get_member
from ..comm.exception import (
    PyChipDefError,
    PyChipSystemError,
    PyChipTypeError,
    PyChipWidthError,
)
from ..comm.log import add_error
from .base_cell import BaseCell
from .branch import Branch
from .cell import Num, RealCell, Reg, RegInit

BUNDLE_TYPE_RESERVED = ("Bundle", "Interface", "Vector", "MixedVector")
_all_container_types: dict[str, tuple[str, int]] = {}


class BundleMeta(ABCMeta):
    def __new__(cls, name, base, attrs):
        if name not in BUNDLE_TYPE_RESERVED:
            if "__pre__" in attrs:
                raise Exception(
                    f"Cannot override the func '__pre__' in class '{name}' "
                )
            if "__post__" in attrs:
                raise Exception(
                    f"Cannot override the func '__post__' in class '{name}' "
                )

            if "__slots__" in attrs:
                raise Exception(
                    f"'__slots__' is forbidden in PyChip Bundles: {name}"
                )

        return super().__new__(cls, name, base, attrs)

    def __init__(self, *args, **kwds):
        super().__init__(*args, **kwds)

        if (file_name := getsourcefile(self)) is not None:
            curr_src = (
                str(Path(file_name).resolve()),
                getsourcelines(self)[1],
            )
        else:
            raise PyChipSystemError(
                f"Cannot get the source file of the module: {self.__name__}"
            )

        if (name := self.__name__) in _all_container_types:
            if curr_src != (container_src := _all_container_types[name]):
                raise PyChipDefError(
                    f"\n{curr_src[0]}, line {curr_src[1]}: "
                    f"Found duplicated Bundle: [{name}], whose name "
                    "conflicts with Bundle defined in file: "
                    f"{container_src[0]}, line {container_src[1]}"
                )
        else:
            _all_container_types[name] = curr_src

    def __call__(self, *args, **kwds):
        """
        拦截实例的创建
        """

        new_container = self.__new__(
            self, self.__name__, self.__base__, self.__doc__
        )
        new_container.__pre__()
        self.__init__(new_container, *args, **kwds)
        new_container.__post__()

        return new_container

    def __instancecheck__(cls: ABCMeta, instance: Any) -> bool:
        return super(ABCMeta, cls).__instancecheck__(instance)

    def __subclasscheck__(cls: ABCMeta, subclass: type) -> bool:
        return super(ABCMeta, cls).__subclasscheck__(subclass)


T = TypeVar("T", covariant=True, bound=BaseCell)


class Bundle(BaseCell, Generic[T], metaclass=BundleMeta):
    """
    The Base Class of Bundles
    """

    __slots__ = ("__current_idx", "__init_cnt", "__vec")

    @abstractmethod
    def __init__(self):
        """The initialization method of Bundles"""
        pass

    def __scan_node(self):
        self.__vec: list[BaseCell] = []
        self.__node__.node_list_clear()
        i = 0
        for item in vars(self):
            tmp_var = get_member(self, item, BaseCell)
            if tmp_var is None or isinstance(tmp_var, Num):
                continue
            tmp_node = tmp_var.__node__
            tmp_node.cell_name = item
            tmp_node.parent_container = self.__node__
            tmp_node.container_idx = i
            # 用户在定义container时的逻辑将会被清空
            tmp_node.assign_list = ()
            tmp_node.branch_driver = None
            tmp_node.loaders.clear()
            self.__node__._node_list.append(tmp_node)
            self.__vec.append(tmp_var)
            i += 1

    def __pre__(self):
        super().__init__(ContainerNode())
        self.__ctn_init__()

    def __ctn_init__(self):
        self.__init_cnt = 0
        self.__vec = []

    def __post__(self):
        self.__scan_node()
        self.__init_cnt += 1

    @property
    def _get_init_cnt(self):
        return self.__init_cnt

    @property
    def __vec__(self):
        return self.__vec

    def __imatmul__(self, other):
        """
        @= 操作符重载, 右值必须和左值类型相同
        """

        if isinstance(other, Branch):
            self.__node__.assign_branch_proc(other.__tree_node__)
        elif (
            isinstance(other, Bundle)
            or other.__node__ is ZeroNode
            or other.__node__ is UnknownNode
        ):
            self.__node__.assign_proc(other.__node__)
        else:
            add_error(4, self, other)
        return self

    def __set_io(self, io_type: Literal["i", "o", "io"]):
        # 设置子节点属性
        for node in self.__node__.node_list:
            if io_type == "i":
                node.set_input()
            elif io_type == "o":
                node.set_output()
            else:
                node.set_inout()

    def as_input(self):
        self.__node__.set_input()
        self.__set_io("i")
        return self

    def as_output(self):
        self.__node__.set_output()
        self.__set_io("o")
        return self

    def __convert_to_reg(self, has_reset: bool):
        self.set_clock = MethodType(set_clock, self)
        self.set_clock_edge = MethodType(set_clock_edge, self)
        if has_reset:
            self.set_reset = MethodType(set_reset, self)
            self.set_reset_edge = MethodType(set_reset_edge, self)
            self.__node__.reset_flag = True
        for i, vec_member in enumerate(self.__vec):
            if isinstance(vec_member, Bundle):
                vec_member.__convert_to_reg(has_reset)
            else:
                old_cell = vec_member
                if vec_member.__node__.is_input():
                    raise PyChipTypeError(
                        "Cannot convert an input into a reg cell"
                    )
                cell_name = old_cell.__node__.cell_name
                new_cell = (
                    RegInit(old_cell.__node__._width)
                    if has_reset
                    else Reg(old_cell.__node__._width)
                )
                new_cell.__node__.copy_from_wire(old_cell.__node__)
                setattr(self, cell_name, new_cell)
                self.__vec[i] = new_cell
                self.__node__._node_list[i] = new_cell.__node__
        self.__node__.node_list_clear()
        self.__init_cnt += 1

    def as_reg(self):
        """
        Convert the cell type of all the members into register WITHOUT reset pin
        """
        self.__convert_to_reg(False)
        if self.__node__.parent_container is not None:
            self.__node__.as_independent_cell()
            self.__node__.parent_container.node_list_clear()
        return self

    def as_reg_init(self):
        """
        Convert the cell type of all the members into register WITH reset pin

        The reset value will be set to zero

        User could change the set value of each member individually
        """
        self.__convert_to_reg(True)
        if self.__node__.parent_container is not None:
            self.__node__.as_independent_cell()
            self.__node__.parent_container.node_list_clear()
        return self

    def as_signed(self):
        self.__node__.signed = True
        for cell in self:
            cell.as_signed()

        return self

    def __iter__(self):
        self.__current_idx = 0
        return self

    @overload
    def __next__() -> T: ...

    def __next__(self):
        if self.__current_idx > len(self.__vec) - 1:
            raise StopIteration
        else:
            _tmp = self.__vec[self.__current_idx]
            self.__current_idx += 1
            return _tmp

    def __len__(self):
        return len(self.__vec)

    def unpack(self, cell: RealCell):
        op_node = UnPackNode("unpack")
        for node in self.__node__.node_list:
            if node._width is None:
                raise PyChipWidthError(
                    "Found uncertain width of the member: "
                    f"{node.get_name_in_container(self.__node__)}"
                    "in Bundle when take unpack operation"
                )
        op_node.assign_list = (cell.__node__,)
        op_node.op_info = (self.__node__,)
        return op_node


"""
used when container is converted to register
"""


def set_clock(self, clock: RealCell):
    if self.__node__.default_clk is not clock.__node__:
        self.__node__.default_clk = clock.__node__
        self.__node__.as_independent_cell()
        for cell in self:
            if isinstance(cell, Bundle):
                cell.set_clock(clock)
            else:
                cell.__node__.default_clk = clock.__node__
    return self


def set_clock_edge(self, edge: bool):
    if self.__node__.clk_posedge != edge:
        self.__node__.as_independent_cell()
        self.__node__.clk_posedge = edge
        for cell in self:
            if isinstance(cell, Bundle):
                cell.set_clock_edge(edge)
            else:
                cell.__node__.clk_posedge = edge
    return self


def set_reset(self, reset: RealCell):
    if self.__node__.default_rst is not reset.__node__:
        self.__node__.default_rst = reset.__node__
        self.__node__.as_independent_cell()
        for cell in self:
            if isinstance(cell, Bundle):
                cell.set_reset(reset)
            else:
                cell.__node__.default_rst = reset.__node__
    return self


def set_reset_edge(self, edge: bool):
    if self.__node__.reset_active_edge != edge:
        self.__node__.as_independent_cell()
        self.__node__.reset_active_edge = edge
        for cell in self:
            if isinstance(cell, Bundle):
                cell.set_reset_edge(edge)
            else:
                cell.__node__.reset_active_edge = edge
    return self
