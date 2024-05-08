from pychip import *

class ContainA(Container):
    def __init__(self,width:int):

        self.Cell1 = logic(width)
        self.Cell2 = logic(width)

class ContainerB(Container):

    def __init__(self,width = 4):
        self.container1 = ContainA(width)
        self.cell1 = logic(width>>1)
        self.cell2 = logic(width>>1)

class ContainerC(Container):

    def __init__(self):
        self.container1 = ContainA(None)
        self.cell1 = logic()
        self.cell2 = logic()

class Complex(Container):
    def __init__(self,width:int):
        self.real = logic(width)
        self.imag = logic(width)

class ContainerModule(Module):
    def __init__(self,width):

        self.en  = Input(1)
        self.clk_sys  = Input(1)
        self.sel = Input(1)
        self.addr= Input(2)
        self.i_0 = ContainerB().as_input()
        self.i_1 = ContainerB().as_input()
        self.O_1 = ContainerB().as_output().as_reg()

        self.c_0 = ContainerB().as_reg()
        self.c_1 = ContainerB()
        self.c_2 = ContainerC().as_reg_init()
        self.c_3 = ContainerC()

        self.my_complex = Complex(8)
        self.my_complex.real.as_reg().set_clock(self.clk_sys)
        self.my_complex.imag.as_reg_init(Dec(10)).set_clock(self.clk_sys)

        self.my_complex.real @= Bin(1)
        self.my_complex.imag @= Bin(2)

        self.c_0 @= self.i_0
        self.c_0 @= If(self.sel)(
                        self.i_1
                    )

        self.c_1 @= If(self.en)(
                        self.c_0
                    ).Elif(self.sel)(
                        self.i_0
                    )
        self.c_1 @= If(self.en)(
                        self.i_1
                    )

        # self.c_1.cell1 @= If(self.en)(self.i_0.cell2)
        # self.c_1.cell1 @= If(self.en)(self.i_1.cell2)

        self.c_2 @= If(self.en)(
                        self.c_3
                    )

        # self.c_2.container1 @= If(self.en)(
        #                         self.c_3.container1
        #                         )

        tmp = ContainerB()
        tmp @= If(self.en)(
            self.c_1
        )

        self.container_case_test()
        self.container_width()

    def container_case_test(self):
        self.O_1 @= Case(self.addr)(
                    Is(Bin(0)) == self.i_0,
                    Is(Bin(1)) == self.i_1,
                    Is(Bin(2)) == self.c_0,
                    Is(Bin(3)) == self.c_1,
                    default     = self.c_1
                    )

    def container_width(self):
        self.c_3 @= If(self.en)(
            self.i_0
        )

if __name__ == "__main__":
   top = Top(history_clear=False).module_gen(ContainerModule(width = 4))