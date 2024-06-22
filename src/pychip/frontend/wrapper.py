"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from copy import deepcopy
from typing import NoReturn

from pychip.backend.node import InterfaceNode, IntfNodeKey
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
        self.__interface_guards: dict[IntfNodeKey, InterfaceNode] = {}

    def __post__(self, kwargs):
        super().__post__(kwargs)
        if len(self.__obj__.output_list) == 0:
            self.__obj__._output_list = None
        if len(self.__obj__.input_list) == 0:
            self.__obj__._input_list = None
        self.__auto_connection()

    def add_interface_guard(self, intf: Interface):
        if (
            key := intf.__node__.get_interface_key()
        ) in self.__interface_guards:
            raise Exception("Found duplicated interfaces in interface guards")

        self.__interface_guards[key] = intf.__node__
        return intf

    def __interface_guard_check(self, unconnected_nodes: list[InterfaceNode]):
        if len(self.__interface_guards) > 0:
            for i in range(len(unconnected_nodes) - 1, -1, -1):
                node = unconnected_nodes[i]
                if (
                    intf_key := node.get_interface_key()
                ) in self.__interface_guards:
                    top_node = self.__interface_guards.pop(intf_key)
                    if top_node.flipped != node.flipped:
                        raise Exception(
                            "Direction mismatch between guard interface "
                            "and interface in submodule"
                        )
                    if top_node.cell_name is not None:
                        # 如果guard被初始化,则进行连接
                        top_node.set_auto()
                        top_node.origin = node.get_origin()
                        node.connect_to_parent_interface(top_node)
                        # 连接完成后删除未匹配node
                        unconnected_nodes.pop(i)
                else:
                    raise Exception(
                        f"Found illegal interface: {node.interface_name}"
                        "which is not allowed to elevate"
                    )

            # 检查是否有未匹配的接口存在
            if len(self.__interface_guards) != 0:
                raise Exception(
                    "Found remaining interfaces that should appear "
                    f"at the current level: {self.__obj__.get_full_path_str()}"
                )

    def __auto_connection(self):
        """take off the auto-connection for all interfaces in sub-modules

        wrapper only search for the interface declared in sub modules,
        ignore all other signals like clock and reset_n
        """
        self.__interface_pool: dict[IntfNodeKey, InterfaceNode] = {}
        # 保存已经完成配对的接口,用于后续的检查
        connected_pairs: list[IntfNodeKey] = []
        for sub_module in self.__obj__.son_obj_list:
            for io in sub_module.io_list:
                if isinstance(io, InterfaceNode):
                    key = io.get_interface_key()
                    if key in connected_pairs:
                        raise Exception(
                            "Find repetitive interfaces:"
                            f"[{io.interface_name}(id:{io.sub_id})], "
                            "when taking auto-connect operation, Please check!"
                        )
                    if key in self.__interface_pool:
                        # interface id 和 sub_id 匹配成功
                        pair_node = self.__interface_pool.pop(key)
                        # 进行检查
                        # 1. 检查成员内容(数量和名称)是否一致
                        # 2. 检查方向是否相反
                        pair_node.interface_connect_check(io)

                        # 检查成功后,建立中间变量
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

                        # 保存已完成的连接的key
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

        unconnected_nodes = list(self.__interface_pool.values())
        self.__interface_guard_check(unconnected_nodes)
        for node in unconnected_nodes:
            # 将未连接的io提升到上层模块
            node_to_upper = deepcopy(node)
            node_to_upper.parent_module = self.__obj__
            self.__obj__.io_list.append(node_to_upper)
            node_to_upper.cell_name = "_".join(
                (node.interface_name, str(node.sub_id))
            )
            node_to_upper.set_auto()
            node_to_upper.origin = node.get_origin()
            # 将顶层的接口连接到子模块上
            node.connect_to_parent_interface(node_to_upper)

    def connect(self, interface1: Interface, interface2: Interface) -> NoReturn:
        raise NotImplementedError("Cannot use the connect method of Wrapper")
