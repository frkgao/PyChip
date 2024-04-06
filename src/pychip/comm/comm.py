"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from functools import wraps
from os import getcwd, makedirs, path
from typing import List, Literal, Optional

__all__ = []


def UValueWidth(value: int):
    """
    计算存储一个无符号数所需要的最小位宽\n
    最小为1
    """

    if value == 0:
        return 1
    elif value < 0:
        raise ValueError("value must be unsigned")
    else:
        return value.bit_length()


def SValueWidth(value: int):
    """
    计算存储一个有符号数所需要的最小位宽
    """

    if value == 0:
        return 2
    elif value > 0:
        return value.bit_length() + 1

    abs_value = abs(value)

    result = 0 if (abs_value & (abs_value - 1) == 0) else 1

    while abs_value > 0:
        abs_value = abs_value >> 1
        result += 1

    return result


def ValueWidth(value: int, signed: bool):
    if signed:
        return SValueWidth(value)
    else:
        return UValueWidth(value)


def negative_singed_formatter(value: int, width: int, base: Literal["b","h","d"]) -> str:
    """
    1. 将负数十进制数转换为二进制数\n
    2. 指定的位宽不足时，会截高位\n
    3. 指定的位宽多时，有符号数补符号位，无符号数补0\n
    """

    if base == "d":
        return str(abs(value))

    tmp_list = []
    for _ in range(width):
        tmp_list.append(value%2)
        value >>= 1

    if base == "b":
        tmp_list.reverse()
        return "".join(map(lambda x:str(x),tmp_list))
    else:
        i:int = 0
        hex_list = []
        while(i < len(tmp_list)):
            if (remain := (len(tmp_list) - i)) < 4:
                proc_len = remain
            else:
                proc_len = 4
            sum = 0
            for j in range(proc_len):
                sum += tmp_list[i+j] * (2**j)
                assert(sum < 16)
            hex_list.append(hex(sum)[-1])
            i+=4
        hex_list.reverse()
        return "".join(hex_list)

def GetInitVarList(obj: object, append_list=None):
    """
    获取obj中在本函数执行前存在的成员变量
    """
    InitVarList = []
    for var in vars(obj):
        InitVarList.append(var)

    # 可以传入表项
    InitVarList.append(append_list)

    return InitVarList


def EvalMember(self: object, member_name: str, obj_type: type):
    """
    根据member_name判断该变量是否为存在于self中，然后判断该成员是否为obj_type类型\n
    如果存在，则返回该成员\n
    否则返回None\n
    """

    member = getattr(self, member_name)
    if isinstance(member, obj_type):
        return member
    else:
        return None


def GetUsrTmpCellName() -> str:
    """
    产生用户定义的临时变量名称
    """
    return "_Tmp_Cell_"


def GetUsrTmpModuleName() -> str:
    """
    产生用户定义的临时变量名称
    """
    return "_T_"


def ModuleNameGen(name: str):
    """
    根据不同的格式，生成ModuleName
    TODO
    """
    return name


def get_current_path(file_name):
    """
    返回文件的绝对路径
    """
    return path.abspath(file_name)


def get_file_info(file_path):
    """
    获取文件路径和名称信息\n
    输入：文件绝对路径
    输出：
        tuple[0]: file_path所在的目录的绝对地址
        tuple[1]: file_path对应文件的文件名（去除后缀）
    """
    current_dir = path.dirname(file_path)  # 获取目标文件夹
    file_name = path.basename(file_path)  # 获取原始Python文件的名称
    file_name_no_suf = path.splitext(file_name)[0]  # 去除后缀

    return current_dir, file_name_no_suf


def PRINT_TAG_NUM() -> int:
    return 4


def get_curdir():
    return getcwd()


def get_tmp_dir_path():
    return path.join(get_curdir(), ".py_chip")


def make_tmp_dir(target_dir: str):
    if path.exists(target_dir):
        pass
    else:
        makedirs(target_dir)


def file_list_parse(file_path) -> List:
    file_list = []
    with open(file_path) as f:
        line = f.readline()
        while line:
            # 去除换行符
            tmp_str = line.replace("\n", "")
            if path.splitext(tmp_str)[-1] == ".v":
                # 判断是否为.v文件
                file_list.append(tmp_str)
            line = line = f.readline()

    return file_list


def FLIST_NAME():
    return "file_list.f"


def BB_FLIST_NAME():
    return "bb_file_list.f"


def verilog_range(start: int, stop: int, step: int) -> List:
    """
    [4:1:2] -> [4,2] -> [2,4]
    [0:4:2] -> [0,2,4] -> [4,2,0]
    """

    tmp_start = start
    tmp_list = []
    while tmp_start >= stop:
        tmp_list.append(tmp_start)
        tmp_start += step

    if len(tmp_list) > 0:
        tmp_list.reverse()
        return tmp_list

    while tmp_start <= stop:
        tmp_list.append(tmp_start)
        tmp_start += step

    if len(tmp_list) > 0:
        tmp_list.reverse()
        return tmp_list


def verilog_pos_sel(key: slice) -> List:
    if key.step is None:
        if key.start >= key.stop:
            return [i for i in range(key.stop, key.start + 1)]
        else:
            tmp_list = [i for i in range(key.start, key.stop + 1)]
            tmp_list.reverse()
            return tmp_list
    else:
        return verilog_range(key.start, key.stop, key.step)


def clog2(x: int):
    """
    获取正数x的以2为底数的对数，结果向上取整\n
    x为无符号数，如果输入数字<=0，则报错
    """
    if x <= 0:
        raise ValueError("X in func:[clog2] should be positive")
    else:
        result = 0
        tmp_x = x
        while tmp_x > 0:
            result += 1
            tmp_x >>= 1

        return result


def log2(x: int):
    """
    x : A positive num
    """
    if x <= 0:
        raise ValueError("X in func:[log2] should be positive")
    else:
        if x == 1:
            return 1

        result = 0
        tmp_x = x - 1
        while tmp_x > 0:
            tmp_x >>= 1
            result += 1
        return result


def remove_brackets(a: str) -> str:
    if len(a) > 0 and a[0] == "(" and a[-1] == ")":
        return a[1:-1]
    else:
        return a


def width_type_check(width, cell) -> Optional[int]:
    if (isinstance(width, int) and width > 0) or (width is None):
        return width
    elif isinstance(width, float) and width > 0:
        return int(width)
    elif isinstance(width, (int, float)):
        raise ValueError(f"set a minus number[{width}] to width,  width of Cell must be positive!")
    else:
        raise ValueError(f"the Type of signal must be int or None, error type is {type(width)}")


def singleton(cls):
    """
    单例类装饰器
    """
    _instance = {}

    @wraps(cls)
    def wrapper(*args, **kw):
        if cls not in _instance:
            _instance[cls] = cls(*args, **kw)
        return _instance[cls]

    return wrapper
