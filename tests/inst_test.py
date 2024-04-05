from pychip import *

class Adder2(Module):
    def __init__(self,width:int):
        self.i_a = Input(width)
        self.i_b = Input(width)
        self.o_d = Output(width)

        self.d_reg = Reg()

        self.d_reg @= self.i_a + self.i_b
        self.o_d @= self.d_reg


class AluWrapper(Module):
    def __init__(self):

        self.i_a = Input(16)
        self.i_b = Input(16)
        self.o_d = Output()

        self.u_alu = Adder2(16)
        self.u_alu.i_a @= self.i_a
        self.u_alu.i_b @= self.i_b

        self.u_alu.o_d @= self.i_a + self.i_b
        self.o_d @= self.u_alu.o_d


if __name__ == "__main__":
    top = Top().module_gen(AluWrapper())