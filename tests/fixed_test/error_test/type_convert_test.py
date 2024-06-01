from pychip import *
import pytest

from pychip.comm.exception import PyChipTypeError

class TypeConvertC1(Container):
    def __init__(self):
        self.a = logic(1)
        self.b = logic(1)

class TypeConvertI1(Interface):
    def __init__(self):
        self.a = Input(1)
        self.b = Output(1)

class TypeConvertM1(Module):
    def __init__(self):
        # 测试 input转化为reg
        self.a = Input(2)
        self.a.as_reg()

class TypeConvertM2(Module):
    def __init__(self):
        # 测试 input转化为reg_init
        self.a = Input(3)
        self.a.as_reg_init()

class TypeConvertM3(Module):
    def __init__(self):
        # 测试logic转化为input后转化为reg
        self.a = Input(4)
        self.b = Output()
        self.c = logic(1).as_input()
        self.c.as_reg()

class TypeConvertM4(Module):
    def __init__(self):
        # 测试logic转化为input后转化为reg
        self.a = Input(5)
        self.b = Output()
        self.c = logic(1).as_input()
        self.c.as_reg_init()


class TypeConvertM5(Module):
    def __init__(self):
        # 测试container 转化为input后转化为reg
        self.a = TypeConvertC1().as_input()
        self.a.as_reg()

class TypeConvertM6(Module):
    def __init__(self):
        # 测试container 转化为input后转化为reg
        self.a = TypeConvertC1().as_input()
        self.a.as_reg_init()

class TypeConvertM7(Module):
    def __init__(self):
        # 测试container 转化为reg后转化为input
        self.a = TypeConvertC1().as_reg()
        self.a.as_input()

class TypeConvertM8(Module):
    def __init__(self):
        # 测试interface转化为input
        self.a = TypeConvertI1().as_input()

class TypeConvertM9(Module):
    def __init__(self):
        # 测试interface转化为output
        self.a = TypeConvertI1().as_output()

class TypeConvertM10(Module):
    def __init__(self):
        # 测试interface中的input转化为reg
        self.a = TypeConvertI1().as_reg()

class TypeConvertM11(Module):
    def __init__(self):
        # 测试interface中的input转化为reg_init
        self.a = TypeConvertI1().as_reg_init()

class TypeConvertM12(Module):
    def __init__(self):
        # 测试interface先转换为reg，再转为input
        self.a = TypeConvertI1().as_reg().as_input()

def test_type_covert_err():
    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM1())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM2())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM3())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM4())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM5())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM6())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM7())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM8())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM9())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM10())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM11())

    with pytest.raises(PyChipTypeError):
        get_verilog(TypeConvertM12())

if __name__ == "__main__":
    top = Top().rtl_gen(TypeConvertM12())