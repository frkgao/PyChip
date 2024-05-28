"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from collections.abc import Iterable
from copy import copy, deepcopy
from typing import NoReturn

from pychip.backend.node import InterfaceNode
from pychip.comm.log import WARNING
from pychip.frontend.base_module import RawModule
from pychip.frontend.interface import Interface

__all__ = []


class Wrapper(RawModule):
    """The wrapper that will \
        automatically connect the all interface of its member modules"""

    def __pre__(self, filepath, clk=None, rst=None):
        super().__pre__(filepath, clk, rst)
        self.__obj__.is_wrapper = True
        self.__interface_guards: set[str] = set()

    def __post__(self, kwargs):
        super().__post__(kwargs)
        if len(self.__obj__.output_list) == 0:
            self.__obj__._output_list = None
        if len(self.__obj__.input_list) == 0:
            self.__obj__._input_list = None
        self.__auto_connection()

    def add_interface_guard(self, interface_type: type):
        if issubclass(interface_type, Interface):
            self.__interface_guards.add(interface_type.__name__)
        else:
            raise Exception(
                f"set a illegal type: {interface_type.__name__}"
                "which is not the subclass of Interface"
            )

    def __interface_guard_check(
        self, unconnected_nodes: Iterable[InterfaceNode]
    ):
        if len(self.__interface_guards) > 0:
            tmp_set = copy(self.__interface_guards)
            for node in unconnected_nodes:
                if node.interface_name in self.__interface_guards:
                    tmp_set.discard(node.interface_name)
                else:
                    raise Exception(
                        f"Found illegal interface: {node.interface_name}"
                        "which is not allowed to elevate"
                    )

            # 检查是否有未匹配的接口存在
            if len(tmp_set) != 0:
                names = "\n".join([x for x in tmp_set])
                raise Exception(
                    "Found remaining interfaces "
                    f"that not appear at the current level: {names}"
                )

    def __auto_connection(self):
        """take off the auto-connection for all interfaces in sub-modules

        wrapper only search for the interface declared in sub modules,
        ignore all other signals like clock and reset_n
        """
        self.__interface_pool: dict[int, InterfaceNode] = {}
        connected_pairs: list[
            tuple[int, int]
        ] = []  # 保存已经完成配对的接口，用于后续的检查
        for sub_module in self.__obj__.son_obj_list:
            for io in sub_module.io_list:
                if io.is_container() and io.is_interface():
                    key = io.get_interface_key()
                    if key in connected_pairs:
                        raise Exception(
                            "Find repetitive interfaces when "
                            "taking auto-connect operation, please check"
                        )
                    if key in self.__interface_pool:
                        # interface id 和 sub_id 匹配成功
                        pair_node = self.__interface_pool.pop(key)
                        # 进行检查
                        # 1. 检查成员内容(数量和名称)是否一致
                        # 2. 检查方向是否相反
                        pair_node.interface_connect_check(io)

                        # 检查成功后，建立中间变量
                        internal_node = pair_node.convert_to_wire()
                        internal_node.set_auto()
                        internal_node.cell_name = "_".join(
                            (
                                "_AUTO_CONNECT",
                                pair_node.interface_name,
                                str(pair_node.sub_id),
                            )
                        )

                        internal_node.parent_module = self.__obj__
                        internal_node.assign_list = (
                            pair_node.get_origin(),
                            io.get_origin(),
                        )

                        self.__obj__.cell_node_list_append(internal_node)

                        # 使用中间变量连接两个接口
                        pair_node.interface_connect(pair_node, internal_node)
                        io.interface_connect(io, internal_node)
                        pair_node.get_origin().pair = io
                        io.get_origin().pair = pair_node

                        # 保存已完成的连接的interface_id和sub_id
                        connected_pairs.append(key)
                    else:
                        self.__interface_pool[key] = io
                else:
                    if not (
                        (
                            io is sub_module.default_clk
                            and self.__obj__.default_clk is not None
                        )
                        or (
                            io is sub_module.default_rst
                            and self.__obj__.default_rst is not None
                        )
                    ):
                        WARNING(
                            0, "Found normal io cells in submodule of wrapper!"
                        )

        unconnected_nodes = self.__interface_pool.values()
        self.__interface_guard_check(unconnected_nodes)
        for node in unconnected_nodes:
            # 将未连接的io提升到上层模块
            node_to_upper = deepcopy(node)
            node_to_upper.set_auto()
            node_to_upper.cell_name = "_".join(
                (node.interface_name, str(node.sub_id))
            )
            node_to_upper.parent_module = self.__obj__
            node_to_upper.origin = node.get_origin()
            self.__obj__.io_list.append(node_to_upper)
            # 将顶层的接口连接到子模块上
            node.connect_to_parent_interface(node_to_upper)

    def connect(self, interface1: Interface, interface2: Interface) -> NoReturn:
        raise NotImplementedError("Cannot use the connect method of Wrapper")
