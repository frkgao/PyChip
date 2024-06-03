"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from abc import ABCMeta, abstractmethod
from inspect import getsourcefile, getsourcelines, signature
from pathlib import Path
from typing import Any, NoReturn, final

from pychip.backend.node import ContainerNode, InterfaceNode
from pychip.backend.obj import Obj
from pychip.comm.comm import EvalMember
from pychip.comm.exception import PyChipDefError
from pychip.comm.log import ADD_ERROR, ADD_WARNING
from pychip.frontend.base_cell import BaseCell
from pychip.frontend.cell import Num, RealCell
from pychip.frontend.interface import Interface
from pychip.frontend.io_cell import Input

__all__ = []


def map_args2dict(func, *args, **kwargs):
    """
    将接收到的可变参数映射到该函数需要的字典上
    """
    sig = signature(func)
    arg_map = sig.bind_partial(*args, **kwargs).arguments
    return arg_map


MODULE_TYPE_RESERVED = ("BaseModule", "Module", "BlackBox", "Wrapper")

_all_modules_types: dict[str, tuple[str, int]] = {}


class ModuleMeta(ABCMeta):
    def __new__(cls, name, base, attrs):
        """
        拦截类的创建
        """
        if name not in MODULE_TYPE_RESERVED:
            # 禁止用户重载__pre__, __post__函数
            if "__pre__" in attrs:
                raise Exception(
                    f"Cannot override the func '__pre__' in class '{name}' "
                )
            if "__post__" in attrs:
                raise Exception(
                    f"Cannot override the func '__post__' in class '{name}' "
                )
            if "__obj__" in attrs:
                raise Exception(
                    f"Cannot override the func '__obj__' in class '{name}' "
                )
            if "__slots__" in attrs:
                raise Exception(f"'__slots__' is forbidden in Module {name}")

        return type.__new__(cls, name, base, attrs)

    def __call__(self, *args, **kwds):
        """
        拦截Module实例的创建
        """

        module_filepath = str(Path(getsourcefile(self)).resolve())
        module_start_line = getsourcelines(self)[1]
        if (name := self.__name__) in _all_modules_types:
            if (
                module_filepath,
                module_start_line,
            ) != (module_src := _all_modules_types[name]):
                raise PyChipDefError(
                    f"\n{module_filepath}, line {module_start_line}: "
                    f"Found duplicated Module: [{name}], conflicting "
                    "with the Module defined in the file: "
                    f"{module_src[0]}, line {module_src[1]}"
                )
        else:
            _all_modules_types[name] = (module_filepath, module_start_line)

        new_module = self.__new__(
            self, self.__name__, self.__base__, self.__dict__
        )
        new_module.__pre__(module_filepath)
        self.__init__(new_module, *args, **kwds)
        mapped_kwargs = map_args2dict(self.__init__, *args, **kwds)
        new_module.__post__(mapped_kwargs)

        return new_module

    def __instancecheck__(cls: ABCMeta, instance: Any) -> bool:
        return super(ABCMeta, cls).__instancecheck__(instance)

    def __subclasscheck__(cls: ABCMeta, subclass: type) -> bool:
        return super(ABCMeta, cls).__subclasscheck__(subclass)


class BaseModule(metaclass=ModuleMeta):
    __args_dic = {}

    __module_no_dic = {}

    @classmethod
    def __get_args_no(cls, kwargs) -> int:
        """
        获取参数在args_list中的序号
        """
        cls_name = cls.__name__

        if cls_name in cls.__args_dic:
            module_args_list = cls.__args_dic[cls_name]

            if kwargs in module_args_list:
                return module_args_list.index(kwargs)
            else:
                module_args_list.append(kwargs)
                return len(module_args_list) - 1
        else:
            cls.__args_dic[cls_name] = [kwargs]
            return 0

    @classmethod
    def __get_module_no_list(cls) -> list:
        """
        为每个类返回公共list，rtl生成时使用该list为每个module分配编号
        """
        cls_name = cls.__name__

        if not cls.__module_no_dic.__contains__(cls_name):
            cls.__module_no_dic[cls_name] = []

        return cls.__module_no_dic[cls_name]

    @abstractmethod
    def __init__(self) -> NoReturn:
        """The abstractmethod for initialization of modules

        Raises:
            NotImplementedError: Must be overridden!

        Returns:
            NoReturn: The initialization method of Modules must be
            overridden by Users
        """
        raise NotImplementedError(
            "The initialization method (__init__) of Modules "
            "must be overridden by Users"
        )

    def __pre__(self, filepath, clk=None, rst=None):
        self.__obj = Obj(self.__class__.__name__, filepath, clk, rst)
        self.__internal_connect_list = []
        self.__outer_connect_list = []

    def __post__(self, kwargs):
        self.__obj__.args_no = self.__get_args_no(kwargs)
        self.__obj__.module_no_list = self.__get_module_no_list()
        self.__init_son_obj()  # 初始化所有子模块
        self.__init_all_cell()  # 初始化并遍历内部所有Cell
        for obj_son in self.__obj__.son_obj_list:
            """
            所有子模块初始化完成后才能执行相关操作
            """
            obj_son._input_check(self.__obj__)
        self.__connect_clk_rst()
        for node1, node2 in self.__internal_connect_list:
            self.__connect_flipped_interface(node1, node2)
        for node1, node2 in self.__outer_connect_list:
            self.__connect_same_direction(node1, node2)
        self.__obj__.output_check()

    @property
    def __obj__(self):
        return self.__obj

    @final
    def set_default_clk(self, clk: RealCell) -> None:
        self.__obj__.default_clk = clk.__node__

    @final
    def set_default_rst(self, reset: RealCell) -> None:
        self.__obj__.default_rst = reset.__node__

    def __init_a_module(self, obj: Obj, name: str):
        if not self.__obj__.is_wrapper and obj.is_wrapper:
            raise Exception(
                "Cannot instantiation the wrapper in a normal module"
            )
        obj.set_obj_name(name)  # 只需要设置模块名，层次最后例化
        obj.obj_found_flag = True  # 该模块已经被索引到
        self.__obj__.son_obj_list.append(obj)

    def __init_son_obj(self):
        """
        获取当前对象中类型为BaseModule的成员,初始化并将其obj加入son_obj_list
        """

        for item in vars(self):
            if (tmp_var := EvalMember(self, item, BaseModule)) is not None:
                self.__init_a_module(tmp_var.__obj__, item)
            elif (tmp_var := EvalMember(self, item, ModuleVector)) is not None:
                for i in range(len(tmp_var)):
                    self.__init_a_module(
                        tmp_var[i].__obj__, item + "_" + str(i)
                    )

    def __init_all_cell(self):
        """
        扫描Module中所有Cell类型的属性，对其进行初始化
        """
        for item in vars(self):
            tmp_var = EvalMember(self, item, BaseCell)
            if (tmp_var is not None) and (not tmp_var.__node__.is_number()):
                cell_node = tmp_var.__node__
                if cell_node.get_parent_module() is not None:
                    ADD_ERROR(12, cell_node)
                if cell_node.is_operator():
                    # bypass所有操作符节点
                    ADD_WARNING(3, cell_node)
                    continue
                elif (
                    cell_node.is_vector()
                    and cell_node.interface_nodes is not None
                ):
                    # 对于包含interface的MixedVector做特殊处理，
                    # 将其中的interface加入obj的io_list中
                    cell_node.cell_name = item
                    cell_node.parent_module = self.__obj__
                    for interface in cell_node.interface_nodes:
                        self.__obj__.cell_node_list_append(interface.__node__)
                    # 跳过cell_node_list_append(cell_node)
                    continue
                elif cell_node.is_container():
                    cell_node.io_check()

                cell_node.cell_name = item
                cell_node.parent_module = self.__obj__
                self.__obj__.cell_node_list_append(cell_node)
        self.__obj__._scan_all_tmp_cell()

    def __connect_clk_rst(self):
        """
        给子模块设置默认clk和reset
        """
        for module in self.__obj__.son_obj_list:
            if (
                self.__obj__.default_clk is not None
                and module.default_clk is not None
                and module.default_clk.assign_list is None
            ):
                module.default_clk.assign_list = (self.__obj__.default_clk,)

            if (
                self.__obj__.default_rst is not None
                and module.default_rst is not None
                and module.default_rst.assign_list is None
            ):
                module.default_rst.assign_list = (self.__obj__.default_rst,)

    def __connect_same_direction(
        self, node1: InterfaceNode, node2: InterfaceNode
    ):
        node1_module = node1.get_parent_module()
        node2_module = node2.get_parent_module()

        if (
            node1_module is not self.__obj__
            and node2_module is not self.__obj__
        ):
            raise Exception("Only connect interfaces within current module")

        if node1_module in self.__obj__.son_obj_list:
            sub_obj_intf = node1
            obj_intf = node2
        elif node2_module in self.__obj__.son_obj_list:
            sub_obj_intf = node2
            obj_intf = node1
        else:
            raise Exception(
                "Only connect the interfaces with same direction "
                "from a module and its submodule"
            )
        obj_intf.set_auto()
        obj_intf.as_independent_cell()
        obj_intf.branch_driver = None
        sub_obj_intf.connect_to_parent_interface(obj_intf)

    def __connect_flipped_interface(
        self, node1: InterfaceNode, node2: InterfaceNode
    ):
        if (
            node1.get_parent_module() is None
            or node2.get_parent_module() is None
        ):
            raise Exception("Cannot connect two interfaces outside the scope!")

        internal_node = node1.convert_to_wire()
        internal_node.set_auto()
        internal_node.cell_name = "_".join(
            (
                node1.get_parent_module().obj_name,
                node1.cell_name,
                "To",
                node2.get_parent_module().obj_name,
                node2.cell_name,
            )
        )
        internal_node.parent_module = self.__obj__
        self.__obj__.cell_node_list_append(internal_node)
        node1.interface_connect(node1, internal_node)
        node2.interface_connect(node2, internal_node)

    def connect(self, interface1: Interface, interface2: Interface) -> None:
        """
        connect two interfaces with same type and parameters
        """

        if interface1 is interface2:
            raise Exception("Cannot connect a interface with itself!")

        node1: InterfaceNode = interface1.__node__
        node2: InterfaceNode = interface2.__node__

        if not isinstance(node1, InterfaceNode):
            if isinstance(node1, ContainerNode):
                raise Exception(
                    "The first input of the connect() "
                    "is a Bundle but not a Interface"
                )
            else:
                raise Exception(
                    "The first input of the connect() is not a Interface"
                )

        if not isinstance(node2, InterfaceNode):
            if isinstance(node2, ContainerNode):
                raise Exception(
                    "The second input of the connect() "
                    "is a Bundle but not a Interface"
                )
            else:
                raise Exception(
                    "The second input of the connect() is not a Interface"
                )

        if node1.interface_id != node2.interface_id:
            raise Exception("Cannot connect two interface with different type!")

        if len(node1.node_list) != len(node2.node_list):
            raise Exception(
                "Cannot connect two interface with different parameters!"
            )

        name_list1 = list(
            map(lambda x: x.get_name_in_container(node1), node1.node_list)
        )
        name_list2 = list(
            map(lambda x: x.get_name_in_container(node2), node2.node_list)
        )

        if name_list1 != name_list2:
            raise Exception(
                "Cannot connect two interface with different members!"
            )

        if node1.flipped ^ node2.flipped:
            self.__internal_connect_list.append((node1, node2))
        else:
            self.__outer_connect_list.append((node1, node2))


class RawModule(BaseModule):
    pass


class ModuleVector:
    def __init__(self, member_list: list[BaseModule]) -> None:
        module_id_list = []
        for inst in member_list:
            # 检查参数合法性
            # 必须是BaseModule的子类
            # 不能是同一个对象例化多次
            if not isinstance(inst, BaseModule):
                # TODO
                raise Exception("Illegal module instance")
            elif id(inst) in module_id_list:
                raise Exception("instantiation a same module for many times!")
            else:
                module_id_list.append(id(inst))

        self.__m_vec = member_list
        self.__m_len = len(member_list)

    def __len__(self):
        return self.__m_len

    def __getitem__(self, key):
        if isinstance(key, int):
            return self.__m_vec[key]
        elif isinstance(key, float):
            return self.__m_vec[int(key)]
        else:
            raise TypeError("can only index the ModuleVector with a number")

    def __iter__(self):
        self.__iter_idx = -1
        return self

    def __next__(self):
        self.__iter_idx += 1
        if self.__iter_idx < self.__m_len:
            return self.__m_vec[self.__iter_idx]
        else:
            raise StopIteration()


def m_group(module_list: list[BaseModule]):
    return ModuleVector(module_list)


class Module(BaseModule):
    """The module with default clock and reset_n"""

    def __pre__(self, filepath):
        self.clock = Input(1)
        self.reset_n = Input(1)
        super().__pre__(filepath, self.clock.__node__, self.reset_n.__node__)


class BBParameter:
    def __init__(self, default_value: Num) -> None:
        self._value = default_value.__node__
        self._name: str = None

    @property
    def name(self) -> str:
        return self._name

    @property
    def value(self) -> str:
        if isinstance(self._value, int):
            return str(self._value)
        else:
            return self._value.get_full_name_in_module()


class BlackBox(BaseModule):
    def __pre__(self, filepath):
        super().__pre__(filepath)
        self.__bb_path = None

    def __post__(self, kwargs, filepath):
        super().__post__(kwargs, filepath)
        if self.__bb_path is None:
            raise NotImplementedError(
                f"Must set file path for Block Box: {self.__obj__.module_name}!"
            )
        else:
            """
            设置黑盒属性
            """
            self.__obj__.file_path = self.__bb_path
            self.__obj__.son_obj_list.clear()
            self.__obj__.internal_node_list.clear()
            self.__obj__.rtl_gen_enable = False
            self.__obj__.module_no = 0

        self.__init_all_parameter()
        for node in self.__obj__.input_list:
            node.width_check_done = True

    def set_bb_file_path(self, file_path: str, is_filelist: bool = False):
        """
        Set the file path of Black Box

            file_path path : the ABSOLUTE path of the black-box module

            is_filelist : True if 'path' is the filelist path
        """
        if not Path(file_path).is_file():
            raise ValueError(
                f"The input file_path[{file_path}] of the Black Box"
                f"[{self.__obj__.module_name}] is not file"
            )

        if is_filelist:
            self.__bb_path = "-f " + file_path
        else:
            self.__bb_path = file_path

    def __init_all_parameter(self):
        """
        扫描Module中所有Parameter的属性，并对其进行初始化
        """
        for item in vars(self):
            tmp_var = EvalMember(self, item, BBParameter)
            if tmp_var is not None:
                tmp_var._name = item

                if self.__obj__.parameter_list is None:
                    self.__obj__.parameter_list = []

                self.__obj__.parameter_list.append(tmp_var)
