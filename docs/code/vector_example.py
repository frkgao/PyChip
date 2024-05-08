"""
    Vector章节的代码示例
"""

from pychip import *

class Complex(Container):
    def __init__(self,width:int = 8):
        self.real  = logic(width)
        self.imag  = logic(width)


class MyModule(Module):
    def __init__(self):

        self.wr_en  = Input(1)
        self.waddr  = Input(2)
        self.vec1_i = vector(4,logic(16)).as_input()
        self.vec2_i = vector(4,logic(16)).as_input()
        self.complex_i = Complex(10).as_input()
        self.data_o = Output()

        self.wire_vec = vector(8,logic(16))

        self.reg_vec = vector(3,logic(16)).as_reg()

        self.complex_vec = vector(4,Complex(10)).as_reg()

        self.nd_vec = vector(2,vector(3,logic(16))).as_reg_init()

        # 对向量中的部分元素赋值
        self.wire_vec[3:0] @= self.vec1_i
        self.wire_vec[7:4] @= self.vec2_i

        # 索引向量中的部分元素
        self.reg_vec @= self.wire_vec[2:0]

        # 根据地址匹配选择赋值的元素
        self.complex_vec[self.waddr] @= If(self.wr_en)(
                                            self.complex_i
                                        )

        # 对多维向量中的单个向量赋值
        self.nd_vec[0] @= self.reg_vec
        self.nd_vec[1] @= self.wire_vec[4:2]

        # 访问多维向量中的某个元素
        self.data_o @= self.nd_vec[0][1]

        self.vector_reduce()

    def vector_reduce(self):
        self.vec_reduce_or = Reg()
        self.vec_reduce_and = Wire()
        self.vec_reduce_xor = RegInit()
        self.vec_reduce_add = Wire()
        self.vec_reduce_minus = Wire()
        self.vec_reduce_mul = Wire()

        self.vec_reduce_or  @= self.nd_vec.reduce("|")
        self.vec_reduce_and @= self.nd_vec.reduce("&")
        self.vec_reduce_xor @= self.nd_vec.reduce("^")
        self.vec_reduce_add @= self.nd_vec.reduce("+")
        self.vec_reduce_minus @= self.nd_vec.reduce("-")
        self.vec_reduce_mul @= self.nd_vec.reduce("*")


if __name__ == "__main__":
    top = Top().module_gen(MyModule())