from pychip import *

class Adder(Module):
    def __init__(self,width = 16):
        self.i_a = Input(width)
        self.i_b = Input(width)
        self.o   = Output()
        self.o @= self.i_a + self.i_b



if __name__ == "__main__":
    top = Top().module_gen(Adder())