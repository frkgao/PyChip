from pychip import *

class TestContainer(Container):
    def __init__(self):
        self.a = wire(1)
        self.b = wire(2)
        self.c = wire(3)

class DefaultZeroTest(Module):
    def __init__(self):
        self.i_1 = Input(1)
        self.i_2 = Input(2)
        self.i_3 = Input(3)
        self.i_4 = Input(4)
        self.i_5 = Input(5)
        self.sel = Input(3)
        self.o1 = Output(1)
        self.o2 = Output(2)
        self.o3 = Output()
        self.o4 = Output()



    def cell_test(self):
        self.w1 = wire(1)
        self.w2 = wire(2)
        self.w3 = wire(3)
        self.w4 = wire()
        self.w5 = wire()
        self.r1 = reg(1)
        self.r2 = reg(2)
        self.r3 = reg(3)
        self.r4 = reg()
        self.r5 = reg()
        self.ri1 = reg_init(1)
        self.ri2 = reg_init(2)
        self.ri3 = reg_init(3)
        self.ri4 = reg_init()
        self.ri5 = reg_init()
