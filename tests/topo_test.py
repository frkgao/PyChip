
from pychip import *

"""
    测试自动连线功能
    1. ModuleVector中的interface连线
    2. MixedVector中interface的连线
    3. 多对多和一对多连线
"""

class CrgComm(Interface):
    def __init__(self):
        self.clk = Input(1)
        self.rst_n = Input(1)

class EF(Interface):
    def __init__(self,sub_id :int):
        self.set_sub_id(sub_id)
        self.a = Input(1)
        self.b = Output(1)

class E(Module):
    def __init__(self,sub_id:int):
        self.EF_INTF = EF(sub_id)

        self.dff = reg_init(1)
        self.dff @= self.EF_INTF.a
        self.EF_INTF.b @= self.dff

class F(Module):
    def __init__(self,n:int):
        self.EF_INTF_VEC = vector(n,EF(0).flipped())

        for i,vec in enumerate(self.EF_INTF_VEC):
            vec.set_sub_id(i)
            self.EF_INTF_VEC[i].a @= Bin(1)

        self.dff_vec = vector(n,logic(1)).as_reg()

        for i in range(n):
            self.dff_vec[i] @= self.EF_INTF_VEC[i].b


class WrapperEF(Wrapper):
    def __init__(self,n:int):

        self.cr_comm = CrgComm()
        self.set_default_clk(self.cr_comm.clk)
        self.set_default_rst(self.cr_comm.rst_n)

        self.u_e = m_group([E(i) for i in range(n)])
        self.u_f = F(n)

if __name__ == "__main__":
    top = Top().module_gen(WrapperEF(2))
    top.auto_connect_report()
