"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from copy import deepcopy
from typing import Dict

from pychip.backend.node import InterfaceNode
from pychip.comm.log import WARNING
from pychip.frontend.base_module import RawModule


class Wrapper(RawModule):
    """The wrapper that will automatically connect the all interface of its member modules
    """

    def __pre__(self, filepath, clk=None, rst=None):
        super().__pre__(filepath, clk, rst)
        self.__obj__.is_wrapper = True

    def __post__(self, kwargs, filepath):
        super().__post__(kwargs, filepath)
        self.__auto_connection()


    def __auto_connection(self):
        """take off the auto-connection for all interfaces in sub-modules

        wrapper only search for the interface declared in sub modules,
        ignore all other signals like clock and reset_n
        """
        self.__interface_pool : Dict[int,InterfaceNode]  = {}
        for sub_module in self.__obj__.son_obj_list:
            for io in sub_module.io_list:
                if io.is_container() and io.is_interface():
                    key = io.get_interface_key()
                    if key in self.__interface_pool:
                        #匹配成功
                        pair_node = self.__interface_pool.pop(key)
                        # 进行检查
                        pair_node.interface_connect_check(io)
                        io.check_repetitive_interfaces()

                        # 建立中间变量
                        internal_node = pair_node.convert_to_wire()
                        internal_node.auto = True
                        internal_node.cell_name = "_".join(("_AUTO_CONNECT",
                                                           pair_node.interface_name))

                        internal_node.parent_module = self.__obj__
                        internal_node.assign_list = (pair_node.get_origin(),io.get_origin())

                        self.__obj__.cell_node_list_append(internal_node)

                        #使用中间变量连接两个接口
                        pair_node.interface_connect(internal_node)
                        io.interface_connect(internal_node)
                        pair_node.get_origin().pair = io
                        io.get_origin().pair = pair_node
                    else:
                        io.check_repetitive_interfaces()
                        self.__interface_pool[key] = io
                else:
                    if not ((io is sub_module.default_clk and self.__obj__.default_clk is not None) or (
                        io is sub_module.default_rst and self.__obj__.default_rst is not None)):
                        WARNING(0,"Found normal io cells in submodule of wrapper!")

        for unconnected_node in self.__interface_pool.values():
            # 将未连接的io提升到上层模块
            node_to_upper = deepcopy(unconnected_node)
            node_to_upper.auto = True
            node_to_upper.cell_name = unconnected_node.interface_name
            node_to_upper.parent_module = self.__obj__
            node_to_upper.origin = unconnected_node.get_origin()
            self.__obj__.io_list.append(node_to_upper)
            # 将顶层的接口连接到子模块上
            unconnected_node.connect_to_parent_interface(node_to_upper)