"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from copy import deepcopy
from inspect import getfile, signature
from pathlib import Path
from typing import List

from pychip.backend.node import WireNode
from pychip.backend.obj import Obj
from pychip.comm.comm import EvalMember
from pychip.comm.log import ADD_ERROR
from pychip.frontend.base_cell import BaseCell, RealCell
from pychip.frontend.cell import Num
from pychip.frontend.io_cell import Input


def map_args2dict(func, *args, **kwargs):
    """
    将接收到的可变参数映射到该函数需要的字典上
    """
    sig = signature(func)
    arg_map = sig.bind_partial(*args, **kwargs).arguments
    return arg_map


class ModuleMeta(type):
    def __new__(cls, name, base, attrs):
        """
        拦截类的创建
        """
        if name != "BaseModule" and name != "Module" and name != "BlackBox":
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

        return type.__new__(cls, name, base, attrs)

    def __call__(self, *args, **kwds):
        """
        拦截类实例的创建
        """
        new_module = self.__new__(self, self.__name__, self.__base__, self.__dict__)
        module_filepath = str(Path(getfile(self)).resolve())
        new_module.__pre__(module_filepath)
        self.__init__(new_module, *args, **kwds)
        mapped_kwargs = map_args2dict(self.__init__, *args, **kwds)
        new_module.__post__(mapped_kwargs, module_filepath)

        return new_module


class BaseModule(metaclass=ModuleMeta):
    __args_dic = {}

    __module_no_dic = {}

    @classmethod
    def __get_args_no(cls, kwargs, filepath: str) -> int:
        """
        获取参数在args_list中的序号
        """
        cls_name = cls.__name__

        if cls.__args_dic.__contains__(cls_name):
            if filepath != cls.__args_dic[cls_name][0]:
                raise NameError(
                    f"class[{cls_name}] declared in file {filepath} \
                    has same name with class declared in {cls.__args_dic[cls_name][0]}"
                )

            if kwargs in cls.__args_dic[cls_name]:
                return cls.__args_dic[cls_name].index(kwargs)
            else:
                cls.__args_dic[cls_name].append(kwargs)
                return len(cls.__args_dic[cls_name]) - 1
        else:
            cls.__args_dic[cls_name] = [filepath, kwargs]
            return 1

    @classmethod
    def __get_module_no_list(cls) -> List:
        """
        为每个类返回公共list，rtl生成时使用该list为每个module分配编号
        """
        cls_name = cls.__name__

        if not cls.__module_no_dic.__contains__(cls_name):
            cls.__module_no_dic[cls_name] = []

        return cls.__module_no_dic[cls_name]

    def __init__(self):
        raise NotImplementedError("Module Is NOT Implemented")

    def __pre__(self, filepath, clk=None, rst=None):
        self.__obj = Obj(self.__class__.__name__, filepath, clk, rst)

    def __post__(self, kwargs, filepath):
        self.__obj__.args_no = self.__get_args_no(kwargs, filepath)
        self.__obj__.module_no_list = self.__get_module_no_list()
        self.__init_son_obj()  # 初始化所有子模块
        self.__init_all_cell()  # 初始化并遍历内部所有Cell
        for obj_son in self.__obj__.son_obj_list:
            """
            所有子模块初始化完成后才能执行相关操作
            """
            obj_son._input_check(self.__obj__)

    @property
    def __obj__(self):
        return self.__obj

    def set_default_clk(self, clk: RealCell):
        self.__obj__.default_clk = clk.__node__

        return self

    def set_default_rst(self, reset: RealCell):
        self.__obj__.default_rst = reset.__node__

        return self

    def __init_a_module(self, obj: Obj, name: str):
        obj.set_obj_name(name)  # 只需要设置模块名，层次最后例化
        obj.obj_found_flag = True  # 该模块已经被索引到
        self.__obj__.son_obj_list.append(obj)

    def __init_son_obj(self):
        """
        获取当前对象中类型为BaseModule的成员，初始化并将其obj加入son_obj_list
        """

        for item in vars(self):
            if (tmp_var := EvalMember(self, item, BaseModule)) is not None:
                self.__init_a_module(tmp_var.__obj__, item)
            elif (tmp_var := EvalMember(self, item, ModuleVector)) is not None:
                for i in range(len(tmp_var)):
                    self.__init_a_module(tmp_var[i].__obj__, item + "_" + str(i))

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
                    # 如果直接赋值操作类节点，则新增一个cell
                    new_node = WireNode()
                    new_node.assign_list = (cell_node,)
                    new_node.cell_name = item
                    new_node.parent_module = self.__obj__
                    self.__obj__.cell_node_list_append(new_node)
                    ADD_ERROR(13, new_node)
                    continue
                elif cell_node.is_container():
                    cell_node.io_check()
                cell_node.cell_name = item
                cell_node.parent_module = self.__obj__  # !实际是父模块中的OBJ
                self.__obj__.cell_node_list_append(cell_node)
        self.__obj__._scan_all_tmp_cell()

    def __mul__(self, other):
        return m_replicate(self, other)

    def __rmul__(self, other):
        return m_replicate(self, other)


class RawModule(BaseModule):
    pass


class ModuleVector:
    def __init__(self, member_list: List[BaseModule]) -> None:
        for inst in member_list:
            if not isinstance(inst, BaseModule):
                # TODO
                raise Exception("Illegal module instance")
        self._m_vec = member_list
        self.__m_len = len(member_list)

    def __len__(self):
        return self.__m_len

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._m_vec[key]
        elif isinstance(key, float):
            return self._m_vec[int(key)]
        else:
            raise TypeError("can only index the ModuleVector with a number")

    def __iter__(self):
        self.__iter_idx = -1
        return self

    def __next__(self):
        self.__iter_idx += 1
        if self.__iter_idx < self.__m_len:
            return self._m_vec[self.__iter_idx]
        else:
            raise StopIteration()


def m_replicate(member: BaseModule, number: int) -> ModuleVector:
    if isinstance(number, int):
        if number <= 0:
            raise ValueError("arg:number for func[m_replicate] must be positive")
        return ModuleVector([deepcopy(member) for _ in range(number)])
    elif isinstance(number, float):
        if number <= 0:
            raise ValueError("arg:number for func[m_replicate] must be positive")
        return ModuleVector([deepcopy(member) for _ in range(int(number))])
    else:
        raise TypeError("arg of number must be a Number")


def m_group(module_list: List[BaseModule]):
    return ModuleVector(module_list)


class Module(BaseModule):
    def __pre__(self, filepath):
        self.clock = Input(1)
        self.reset_n = Input(1)
        super().__pre__(filepath, self.clock.__node__, self.reset_n.__node__)

    def __post__(self, kwargs, filepath):
        super().__post__(kwargs, filepath)
        self.__connect_clk_rst()

    def __connect_clk_rst(self):
        """
        给子模块设置默认clk
        优先给名为clock和reset_n的信号连接
        如果没有,则找default clk和reset
        """
        for module in self.__obj__.son_obj_list:
            if (
                module.io_list[0].cell_name == "clock"
                and module.io_list[0].is_input()
                and module.io_list[0].assign_list is None
            ):
                module.io_list[0].assign_list = (self.__obj__.default_clk,)
            elif (
                module.default_clk is not None
                and module.default_clk.assign_list is None
            ):
                module.default_clk.assign_list = (self.__obj__.default_clk,)

            if (
                module.io_list[1].cell_name == "reset_n"
                and module.io_list[1].is_input()
                and module.io_list[1].assign_list is None
            ):
                module.io_list[1].assign_list = (self.__obj__.default_rst,)
            elif (
                module.default_rst is not None
                and module.default_rst.assign_list is None
            ):
                module.default_rst.assign_list = (self.__obj__.default_rst,)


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
                f"The input file_path[{file_path}] of the Black Box[{self.__obj__.module_name}] is not file"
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
