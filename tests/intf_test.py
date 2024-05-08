
from pychip import *


class C_Container(Container):
    def __init__(self):
        self.a = logic(5)
        self.b = logic(6)

class A_IF(Interface):
    def __init__(self, width = 4):
        self.i_a = Input(width)
        self.i_b = Input(width)
        self.o_a = Output(width)
        self.i_c = C_Container().as_input()

class B_IF(Interface):
    def __init__(self, width = 4):
        self.a_if   = A_IF(width).flipped()
        self.enable = Input(1)
        self.data_out = Output()

class C_IF(Interface):
    def __init__(self, width = 4):
        self.a_if   = A_IF(width)
        self.enable = Input(1)
        self.data_out = Output(10)

class A(Module):
    def __init__(self, width = 1):
        self.io = A_IF(width)
        self.intf_c = C_IF()
        self.io.o_a.as_reg_init()

        self.intf_c.a_if.o_a @= self.intf_c.a_if.i_a + self.intf_c.a_if.i_b + Bin(1)
        self.intf_c.data_out @= If(self.intf_c.enable)(
            self.intf_c.a_if.o_a + self.intf_c.a_if.i_c.a + self.intf_c.a_if.i_c.b
        )
        self.io.o_a @= self.io.i_a + self.io.i_b + self.io.i_c.a + self.io.i_c.b

class B(Module):
    def __init__(self, width = 1):
        self.io = B_IF(width)

        self.io.a_if.i_a @= Bin(6)
        self.io.a_if.i_b @= Bin(7)
        self.io.a_if.i_c.a @= Bin(8)
        self.io.a_if.i_c.b @= Bin(9)

        self.r1 = Reg(width)

        self.r1 @= If(self.io.enable)(
                        self.io.a_if.o_a

                    )
        self.io.data_out @= self.r1 << 2

class InterfaceTest(Module):
    def __init__(self):
        self.i_a = Input(32)
        self.i_b = Input(32)
        self.i_c = Input(32)
        self.dout = Output(4)
        self.intf_c = C_IF()

        self.m_a = A(width = 4)
        self.m_b = B(width = 4)

        self.m_b.io.enable @= NOT(self.i_a)
        # self.m_a.io.i_a @= self.m_b.io.i_a
        # self.m_a.io.i_b @= self.m_b.io.i_b
        # self.m_b.io.o_a @= self.m_a.io.o_a
        self.connect(self.m_a.io,self.m_b.io.a_if)

        self.dout @= self.m_b.io.data_out

        self.a = Wire(32)

        self.a @= self.i_a + self.i_b

        tmp_cell1 = self.a + self.i_b + self.m_a.io.o_a
        tmp_cell2 = self.i_c
        self.b = Wire(32)
        self.c = Wire(32)
        self.b @= tmp_cell1 + tmp_cell2 + self.i_b
        self.c @= self.b

        self.connect(self.m_a.intf_c,self.intf_c)

class Complex(Container):
    def __init__(self,width:int = 8):
        self.real  = logic(width)
        self.imag  = logic(width)

class MyInterface(Interface):
    def __init__(self,width:int):
        self.sel = Input(1)
        self.data = Complex(width).as_input()
        self.outcome = Output(width)

class MyModule(Module):
    def __init__(self):
        self.my_intf = MyInterface(8)
        self.my_intf2 = MyInterface(10).flipped()

        self.my_intf2.outcome.as_reg_init()

        self.my_intf.outcome @= If(self.my_intf.sel)(
                                        self.my_intf.data.real
                                    ).Else(self.my_intf.data.imag)
class AnotherModule(Module):
    def __init__(self):
        self.my_intf = MyInterface(8).flipped()
        self.my_intf.sel @= Bin(1)
        self.my_intf.data @= ZERO

class InterfaceTest2(Module):
    def __init__(self):
        self.intf2 = MyInterface(10).flipped()

        self.u_mm = MyModule()
        self.u_am = AnotherModule()

        self.connect(self.intf2,self.u_mm.my_intf2)

        self.connect(self.u_mm.my_intf,self.u_am.my_intf)


if __name__ == "__main__":
    # top = Top(history_clear=False).module_gen(InterfaceTest())
    top = Top(history_clear=False).module_gen(InterfaceTest2())
    # print(top.file_list)
    # top = Top().module_gen(B())