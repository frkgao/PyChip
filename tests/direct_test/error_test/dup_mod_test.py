"""测试在不同的命名空间中定义具有相同名称的模块，并例化在同一Design中
"""

from pychip import *
import pytest

from pychip.comm.exception import PyChipRepeatedModule

def mod_a():
    class ModuleA(Module):
        def __init__(self):
            self.a = Input(2)
            self.b = Output(4).as_reg()

            self.b @= self.a

    return ModuleA

def mod_b():
    class ModuleA(Module):
        def __init__(self):
            self.a = Input(1)
            self.b = Output(2).as_reg()

            self.b @= self.a

    return ModuleA

class ModuleC(Module):
    def __init__(self):
        self.a1 = Input(2)
        self.a2 = Input(1)
        self.b = Output()


        self.u_a1 = mod_a()()
        self.u_a1.a @= self.a1

        self.u_a2 = mod_b()()
        self.u_a2.a @= self.a2

        self.b @= self.u_a1.b + self.u_a2.b

def test_dup_mod():
    with pytest.raises(PyChipRepeatedModule):
        get_verilog(ModuleC())

    with pytest.raises(PyChipRepeatedModule):
        get_sverilog(ModuleC())
