"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""


class PyChipError(Exception):
    """
    自定义异常基类
    """

    pass


class PyChipDefError(PyChipError):
    """
    定义类型时发生的错误
    """

    pass


class PyChipTypeError(PyChipError):
    """
    类型处理错误
    """

    pass


class PyChipAttributeError(PyChipError):
    """
    成员属性错误
    """

    pass


class PyChipIndexError(PyChipError):
    """
    切片中的Index错误
    """

    pass


class PyChipSystemError(PyChipError):
    """
    系统错误, 无法继续处理
    """

    pass


class PyChipValueError(PyChipError):
    """
    值错误
    """

    pass


class PyChipWidthError(PyChipError):
    """
    位宽错误
    """

    pass
