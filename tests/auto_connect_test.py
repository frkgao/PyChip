
from pychip import *

"""
    测试自动连线功能
    1. 基本的点对点interface连线
    2. 拓扑测试: crossbar和mesh
    3. 非对称层次的连线
    4. 连线报告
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


# new_type = type("A_B",(Interface,),{}) # ERROR

class ModuleA(Module):
    def __init__(self):
        self.a_b = A_B()

        self.a_b.c @= concat(self.a_b.a,self.a_b.b)

class ModuleB(RawModule):
    def __init__(self):
        self.a_b = A_B().flipped()
        # self.a_D = A_B() # ERROR

        self.a_b.a @= Bin(1)
        self.a_b.b @= Bin(2)

class WrapperA(Wrapper):
    def __init__(self):
        self.a_cr = AClk()
        self.set_default_clk(self.a_cr.clk)
        self.set_default_rst(self.a_cr.rst_n)
        self.u_a = ModuleA()
        self.u_b = ModuleB()

class WrapperB(Wrapper):
    def __init__(self):
        self.add_interface_guard(A_B)
        # self.add_interface_guard(AClk)
        self.u_b = ModuleB()

class WrapperC(Wrapper):
    def __init__(self):
        self.a_cr = AClk()
        self.set_default_clk(self.a_cr.clk)
        self.set_default_rst(self.a_cr.rst_n)
        self.u_a = ModuleA()
        self.w_b = WrapperB()

if __name__ == "__main__":
    # top = Top().module_gen(WrapperA())
    top = Top(history_clear=False).module_gen(WrapperC())
    top.auto_connect_report()
    print(top.get_module_hierarchy())
