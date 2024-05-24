__all__ = []


class PyChipError(Exception):
    """
    自定义异常基类
    """

    pass


class PyChipRepeatedModule(PyChipError):
    """
    重复定义了名字相同的模块类型
    """

    def __init__(self, *args: object) -> None:
        super().__init__(*args)
