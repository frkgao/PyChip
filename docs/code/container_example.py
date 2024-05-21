"""Container 章节的示例
"""


from pychip import *
from vector_example import Complex

# class Complex(Container):
#     def __init__(self,width:int = 8):
#         self.real  = logic(width)
#         self.imag  = logic(width)


class ComplexBundle(Container):
    def __init__(self,width:int = 8):
        self.vld = logic(1)
        self.data = Complex(width)

class MyModule(Module):
    def __init__(self):
        self.my_complex_i = Complex().as_input()
        self.my_complex_o = Complex().as_output().as_reg()

        self.my_complex = Complex()
        self.my_complex.real.as_reg_init(Dec(2))
        self.my_complex @= self.my_complex_i

        self.my_complex_bundle = ComplexBundle(4).as_reg_init()
        self.my_complex_bundle.vld @= Bin(1)
        self.my_complex_bundle.data @= ZERO
        self.my_complex_bundle.data.real @= Bin(5)

        self.my_complex_bundle2 = ComplexBundle(4)
        self.my_complex_bundle2 @= If(Bin(1))(
                                    self.my_complex_bundle
                                ).Else(ZERO)
        self.my_complex_bundle2.data.imag @= Dec(4)

        self.my_complex_o @= self.my_complex_i


if __name__ == "__main__":
    top = Top().rtl_gen(MyModule())