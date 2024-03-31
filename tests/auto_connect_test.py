
from pychip import *

"""
    测试自动连线功能
    1. 基本的点对点interface连线
    2. ModuleVector中的interface连线
    3. MixedVector中interface的连线
    4. 多对多和一对多连线
    5. 拓扑测试: crossbar和mesh
    6. 非对称层次的连线
    7. 连线报告
"""

class A_B(Interface):
    def __init__(self):
        self.a = Input(1)
        self.b = Input(1)
        self.c = Output(2)

class AClk(Interface):
    def __init__(self):
        self.clk = Input(1)
        self.rst_n = Input(1)


class ModuleA(RawModule):
    def __init__(self):
        self.a_b = A_B()

        self.a_b.c @= concat(self.a_b.a,self.a_b.b)

class ModuleB(RawModule):
    def __init__(self):
        self.a_b = A_B().flipped()

        self.a_b.a @= Bin(1)
        self.a_b.b @= Bin(2) # TODO, 这个应该报错，因为2bit数字赋值到了1bit信号上

class WrapperA(Wrapper):
    def __init__(self):
        self.a_cr = AClk()
        self.u_a = ModuleA()
        self.u_b = ModuleB()

if __name__ == "__main__":
    top = Top().module_gen(WrapperA())
