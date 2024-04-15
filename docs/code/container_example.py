"""Container 章节的示例
"""


from pychip import *


class Complex(Container):
    def __init__(self,width:int = 8):
        self.real  = logic(width)
        self.imag  = logic(width)


class MyModule(Module):
    def __init__(self):
        self.my_complex_i = Complex().as_input()
        self.my_complex_o = Complex().as_output().as_reg()

        self.my_complex_o @= self.my_complex_i


if __name__ == "__main__":
    top = Top().module_gen(MyModule())