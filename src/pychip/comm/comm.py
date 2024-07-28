"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

import sys
from functools import wraps
from pathlib import Path
from typing import Literal, Optional

from .types import FileList

"""
内部常量
"""

PRINT_TAG_NUM = 4

USER_TEMP_CELL_NAME = "_Tmp_Cell_"

USER_TEMP_MOD_NAME = "_T_"

DESIGN_FILE = "design.json"


"""
内部使用的公共函数
"""


def unsigned_value_width(value: int):
    """
    计算存储一个无符号数所需要的最小位宽,最小为1
    """

    if value == 0:
        return 1
    elif value < 0:
        raise ValueError("value must be unsigned")
    else:
        return value.bit_length()


def signed_value_width(value: int):
    """
    计算存储一个有符号数所需要的最小位宽,最小为2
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


def get_min_width(value: int, signed: bool):
    """获取表示一个数字需要的最小位宽"""
    if signed:
        return signed_value_width(value)
    else:
        return unsigned_value_width(value)


def negative_singed_formatter(
    value: int, width: int, base: Literal["b", "h", "d"]
) -> str:
    """
    将负数转化为对应进制的数字并匹配指定的位宽
    """

    if base == "d":
        return str(abs(value))

    tmp_list = []
    for _ in range(width):
        tmp_list.append(value % 2)
        value >>= 1

    if base == "b":
        tmp_list.reverse()
        return "".join(map(lambda x: str(x), tmp_list))
    else:
        i: int = 0
        hex_list = []
        while i < len(tmp_list):
            proc_len = remain if (remain := len(tmp_list) - i) < 4 else 4
            sum = 0
            for j in range(proc_len):
                sum += tmp_list[i + j] * (2**j)
                assert sum < 16
            hex_list.append(hex(sum)[-1])
            i += 4
        hex_list.reverse()
        return "".join(hex_list)


def get_member(self: object, member_name: str, obj_type: type):
    """
    get the member of the object according to the member's name and type.
    return None if the member is not the instance of the type
    """

    member = getattr(self, member_name)
    if isinstance(member, obj_type):
        return member
    else:
        return None


def get_current_path(file_name) -> Path:
    """
    返回文件的绝对路径
    """
    return Path(file_name).resolve()


def get_file_info(file_path) -> tuple[Path, str]:
    """
    get the information of the file
    file_path (str): the path of the file

    return: tuple[Path, Path]
        tuple[0]: file_path所在的目录的绝对地址
        tuple[1]: file_path对应文件的文件名, 无后缀
    """
    filepath = Path(file_path)
    current_dir = filepath.parent
    file_name = filepath.stem
    return current_dir, file_name


def get_curdir() -> Path:
    return Path.cwd()


def get_tmp_dir_path() -> Path:
    file_dir = Path(sys.argv[0]).resolve().parent
    return file_dir.joinpath(".py_chip")


def make_tmp_dir(target_dir: Path) -> None:
    if not target_dir.exists():
        target_dir.mkdir(parents=True)


def file_list_parse(file_path: Path, formats: tuple["str"]) -> FileList:
    file_list = []
    with file_path.open() as f:
        line = f.readline()
        while line:
            # 去除换行符
            tmp_str = line.replace("\n", "")
            if Path(tmp_str).suffix in formats:
                # 判断是否为.v文件
                file_list.append(tmp_str)
            line = f.readline()

    return file_list


def verilog_range(start: int, stop: int, step: int) -> list[int]:
    """
    [4:1:2] -> [4,2] -> [2,4]
    [0:4:2] -> [0,2,4] -> [4,2,0]
    """

    tmp_start = start
    tmp_list: list[int] = []
    while tmp_start >= stop:
        assert step < 0
        tmp_list.append(tmp_start)
        tmp_start += step

    if len(tmp_list) > 0:
        tmp_list.reverse()
        return tmp_list

    while tmp_start <= stop:
        assert step > 0
        tmp_list.append(tmp_start)
        tmp_start += step

    assert len(tmp_list) > 0
    tmp_list.reverse()

    return tmp_list


def verilog_pos_sel(key: slice) -> list:
    if key.step is None:
        if key.start >= key.stop:
            return [i for i in range(key.stop, key.start + 1)]
        else:
            tmp_list = [i for i in range(key.start, key.stop + 1)]
            tmp_list.reverse()
            return tmp_list
    else:
        return verilog_range(key.start, key.stop, key.step)


def clog2(x: int) -> int:
    """get the ceil of the logarithm(integer) of number `x` to base 2

    Note that if `x` is 1, this function return `1` rather than `0`

    Args:
        x (int): the number

    Raises:
        ValueError: if x <= 0

    Returns:
        int: ceil of log2(x)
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


def log2(x: int) -> int:
    """get the logarithm(integer) of number `x` to base 2

    Note that if `x` is 1, this function return `1` rather than `0`

    Args:
        x (int): the number

    Raises:
        ValueError: if x <= 0

    Returns:
        int: log2(x)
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
        raise ValueError(
            f"set a minus number[{width}] to width, "
            " width of Cell must be positive!"
        )
    else:
        raise ValueError(
            f"the Type of signal must be int or None, "
            f"error type is {type(width)}"
        )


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
