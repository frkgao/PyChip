"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from types import MethodType
from typing import Iterable, List, Literal, Optional

from pychip.backend.branch import Branch
from pychip.backend.node import ContainerNode, NumNode, ResetZero, ZeroNode
from pychip.comm.comm import EvalMember, width_type_check
from pychip.comm.log import ADD_DEBUG, ADD_ERROR
from pychip.frontend.base_cell import BaseCell, RealCell
from pychip.frontend.cell import Logic, Num, reg, reg_init

__all__ = []


_container_type_names = []


class ContainerMeta(type):
    def __new__(cls, name, base, attrs):
        if name != "Container" and name != "Interface" and name != "Vector" and name != "MixedVector":
            if "__pre__" in attrs:
                raise Exception(f"Cannot override the func '__pre__' in class '{name}' ")
            if "__post__" in attrs:
                raise Exception(f"Cannot override the func '__post__' in class '{name}' ")

        if name in _container_type_names:
            raise Exception(f"Found duplicated container type defined: {name}")
        else:
            _container_type_names.append(name)

        return type.__new__(cls, name, base, attrs)

    def __call__(self, *args, **kwds):
        """
        拦截实例的创建
        """
        new_container = self.__new__(self, self.__name__, self.__base__, self.__doc__)
        new_container.__pre__()
        self.__init__(new_container, *args, **kwds)
        new_container.__post__()

        return new_container


def logic(width: Optional[int] = None):
    """Get a logic cell which is the alias of the and is only used in containers


    Args:
      - width (Optional[int], optional):

            the width of the wire, must be a POSITIVE integer if it is set;

            it will be inferred automatically if unset.

    Example::

        class ABC(Container):
            def __init__(self):
                self.a = logic(1)
                self.b = logic(2)
                self.c = logic(3)

        #OR

        vec_a = vector(8,logic(16))

    """

    tmp_cell = Logic()
    tmp_cell.__node__._width = width_type_check(width, tmp_cell)

    return tmp_cell


class Container(BaseCell, metaclass=ContainerMeta):
    """
    The Base Class of Containers, should be inherited by Child class
    """

    def __init__(self):
        """User must override this method"""
        raise NotImplementedError("Container NOT implemented")

    def __scan_node(self):
        self.__vec: List[BaseCell] = []
        self.__node__.node_list_clear()
        i = 0
        for item in vars(self):
            tmp_var = EvalMember(self, item, BaseCell)
            if tmp_var is None or isinstance(tmp_var, Num):
                continue
            tmp_var.__node__.cell_name = item
            tmp_var.__node__.parent_container = self.__node__
            tmp_var.__node__.container_idx = i
            self.__node__._node_list.append(tmp_var.__node__)
            self.__vec.append(tmp_var)
            i += 1
        self.__vec_len = i

    def __pre__(self):
        super().__init__(ContainerNode())
        self.__init_cnt = 0
        self.__vec = []
        self.__vec_len = 0

    def __post__(self):
        self.__scan_node()
        self.__init_cnt += 1

    @property
    def _get_init_cnt(self):
        return self.__init_cnt

    @property
    def __vec__(self):
        return self.__vec

    @property
    def __v_len__(self):
        return self.__vec_len

    def __setvec__(self, vec: Iterable[BaseCell]):
        self.__vec = vec
        self.__vec_len = len(self.__vec)

    def _assign_check(self, other):
        if other.__node__ is ZeroNode:
            return True
        self_node_name_lst = tuple(
            map(
                lambda x: x.get_name_in_container(self.__node__),
                self.__node__.node_list,
            )
        )
        other_node_name_lst = tuple(
            map(
                lambda x: x.get_name_in_container(other.__node__),
                other.__node__.node_list,
            )
        )
        return self_node_name_lst == other_node_name_lst

    def _branch_check(self, other_list):
        """
        check branch
        """
        self_node_name_lst = tuple(
            map(
                lambda x: x.get_name_in_container(self.__node__),
                self.__node__.node_list,
            )
        )
        for i in range(len(other_list)):
            # 检查branch中的driver
            node = other_list[i]
            if node is ZeroNode:
                other_list[i] = gen_reset_node(get_default_zero(self))
                return True
            if not isinstance(node, ContainerNode):
                ADD_ERROR(4, self, node)
                return False
            else:
                other_node_name_lst = tuple(map(lambda x: x.get_name_in_container(node), node.node_list))
                if self_node_name_lst != other_node_name_lst:
                    ADD_ERROR(14, self.__node__, node)
                    ADD_DEBUG(1, self.__node__, node)
                    return False
        return True

    def __imatmul__(self, other):
        """
        @= 操作符重载, 右值必须和左值类型相同
        """

        if isinstance(other, Branch):
            if self._branch_check(other._tree_node.leaf_node_list):
                if not self.__node__.independent_flag:
                    for node in self.__node__.node_list:
                        node.assign_list = None
                        node.branch_driver = None
                self.__branch__(other)
                for node in other._tree_node.leaf_node_list:
                    if not isinstance(node, ContainerNode) and (node is not ZeroNode()):
                        ADD_ERROR(7, self.__node__, node)
                self.__node__.as_independent_cell()
            else:
                return self
        elif isinstance(other.__node__, ContainerNode) or (other.__node__ is ZeroNode):
            if self._assign_check(other):
                if not self.__node__.independent_flag:
                    for node in self.__node__.node_list:
                        node.assign_list = None
                        node.branch_driver = None
                self.__node__.as_independent_cell()
                if other.__node__ is ZeroNode:
                    for i in range(len(self.__node__.node_list)):
                        self.__node__.node_list[i].assign_list = (ResetZero(),)
                    self.__node__.assign_list = (gen_reset_node(get_default_zero(self)),)
                    return self
                for i in range(len(self.__node__.node_list)):
                    self.__node__.node_list[i].assign_list = (other.__node__.node_list[i],)
                self.__node__.assign_list = (other.__node__,)
            else:
                ADD_ERROR(14, self.__node__, other.__node__)
                ADD_DEBUG(1, self.__node__, other.__node__)
                return self
        else:
            ADD_ERROR(4, self, other)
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

    def as_inout(self):
        self.__node__.set_inout()
        self.__set_io("io")
        return self

    def __convert_to_reg(self, has_reset: bool):
        self.set_clock = MethodType(set_clock, self)
        self.set_clock_edge = MethodType(set_clock_edge, self)
        if has_reset:
            self.set_reset = MethodType(set_reset, self)
            self.set_reset_edge = MethodType(set_reset_edge, self)
            # self.set_reset_value= MethodType(set_reset_value,self)
        for i, vec_member in enumerate(self.__vec):
            if isinstance(vec_member, Container):
                vec_member.__convert_to_reg(has_reset)
            else:
                old_cell = vec_member
                cell_name = old_cell.__node__.cell_name
                new_cell = reg_init(old_cell.__node__._width) if has_reset else reg(old_cell.__node__._width)
                new_cell.__node__.io_type = old_cell.__node__.io_type
                new_cell.__node__.parent_container = self.__node__
                new_cell.__node__.cell_name = cell_name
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
        self.__node__.as_independent_cell()
        return self

    def as_reg_init(self):
        """
        Convert the cell type of all the members into register WITH reset pin

        The reset value will be set to zero, user could change the set value of each member individually
        """
        self.__convert_to_reg(True)
        set_reset_value(self)
        self.__node__.as_independent_cell()
        return self

    def __iter__(self):
        self.__current_idx = 0
        return self

    def __next__(self):
        if self.__current_idx > self.__vec_len - 1:
            raise StopIteration
        else:
            self.__current_idx += 1
            return self.__vec[self.__current_idx - 1]

    def __len__(self):
        return self.__vec_len


"""
    used when container is converted to register
"""


def set_clock(self, clock: RealCell):
    if self.__node__.default_clk is not clock.__node__:
        self.__node__.default_clk = clock.__node__
        self.__node__.as_independent_cell()
        for cell in self:
            if isinstance(cell, Container):
                cell.set_clock(clock)
            else:
                cell.__node__.default_clk = clock.__node__


def set_clock_edge(self, edge: bool):
    if self.__node__.clk_posedge != edge:
        self.__node__.as_independent_cell()
        self.__node__.clk_posedge = edge
        for cell in self:
            if isinstance(cell, Container):
                cell.set_clock_edge(edge)
            else:
                cell.__node__.clk_posedge = edge


def set_reset(self, reset: RealCell):
    if self.__node__.default_rst is not reset.__node__:
        self.__node__.default_rst = reset.__node__
        self.__node__.as_independent_cell()
        for cell in self:
            if isinstance(cell, Container):
                cell.set_reset(reset)
            else:
                cell.__node__.default_rst = reset.__node__


def set_reset_edge(self, edge: bool):
    if self.__node__.reset_active_edge != edge:
        self.__node__.as_independent_cell()
        self.__node__.reset_active_edge = edge
        for cell in self:
            if isinstance(cell, Container):
                cell.set_reset_edge(edge)
            else:
                cell.__node__.reset_active_edge = edge


def set_reset_value(container):
    container.__node__.set_reset_value(gen_reset_node(get_default_zero(container)))


def get_default_zero(container):
    default_list = []
    for cell in container:
        if isinstance(cell, Container):
            default_list.append(get_default_zero(cell))
        else:
            default_list.append(ResetZero())
    return default_list


def gen_reset_node(init_list: Iterable[Num]) -> ContainerNode:
    reset_node = ContainerNode()
    reset_node.cell_name = "Error_ignored_container"
    reset_node.cell_init_completed = True
    for init_value in init_list:
        if isinstance(init_value, Iterable):
            reset_node._node_list.append(gen_reset_node(init_value))
        else:
            if isinstance(init_value, NumNode):
                reset_node._node_list.append(init_value)
            else:
                raise TypeError("The type of reset value must be a ResetZero")
    return reset_node
