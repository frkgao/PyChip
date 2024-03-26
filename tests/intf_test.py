
from pychip import *


class C_Container(Container):
    def __init__(self):
        self.a = logic(1)
        self.b = logic(1)

class A_IF(Interface):
    def __init__(self, width = 4):
        self.i_a = Input(width)
        self.i_b = Input(width)
        self.o_a = Output(width).as_reg_init()
        self.i_c = C_Container().as_input()

class B_IF(Interface):
    def __init__(self, width = 4):
        self.a_if   = A_IF(width).flipped()
        self.enable = Input(1)
        self.data_out = Output()

class A(Module):
    def __init__(self, width = 1):
        self.io = A_IF(width)

        self.io.o_a @= self.io.i_a + self.io.i_b + self.io.i_c.a + self.io.i_c.b

class B(Module):
    def __init__(self, width = 1):
        self.io = B_IF(width)

        self.io.a_if.i_a @= Bin(33)
        self.io.a_if.i_b @= Bin(2)
        self.io.a_if.i_c.a @= Bin(3)
        self.io.a_if.i_c.b @= Bin(4)

        self.r1 = reg(width)

        self.r1 @= If(self.io.enable)(
                        self.io.a_if.o_a

                    )
        self.io.data_out @= self.r1 << 2

class InterfaceTest(Module):
    def __init__(self):
        self.i_a = Input(32)
        self.i_b = Input(32)
        self.i_c = Input(32)
        self.m_a = A(width = 4)
        self.m_b = B(width = 4)

        self.m_b.io.enable @= NOT(self.i_a)
        # self.m_a.io.i_a @= self.m_b.io.i_a
        # self.m_a.io.i_b @= self.m_b.io.i_b
        # self.m_b.io.o_a @= self.m_a.io.o_a
        connect(self.m_a.io,self.m_b.io.a_if)


        self.a = wire(16)

        self.a @= self.i_a + self.i_b

        tmp_cell1 = self.a + self.i_b + self.m_a.io.o_a
        tmp_cell2 = self.i_c
        self.b = wire(32)
        self.c = wire(32)
        self.b @= tmp_cell1 + tmp_cell2 + self.i_b
        self.c @= self.b

if __name__ == "__main__":
    top = Top().module_gen(InterfaceTest())
    print(top.file_list)
    # top = Top().module_gen(B())