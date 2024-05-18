"""测试模块连接是否正常，部分符合条件的信号可以不在顶层声明
"""

from pychip import *

class Complex(Container):
    def __init__(self,width:int):
        self.real = logic(width)
        self.imag = logic(width)


class A(Module):
    def __init__(self):
        self.data_vld_i = Input(1)
        self.data_a_i   = Input(2)
        self.data_b_i   = Input(3)
        self.data_c_i   = Input(4)
        self.data_d_i   = Input(2)
        self.data_a_o   = Output(2)
        self.data_b_o   = Output(2).as_reg_init()
        self.data_c_o   = Output(3).as_reg()
        self.data_d_o   = Output(3)
        self.data_e_o   = Output(3)
        self.data_f_o   = Output(3).as_reg_init()
        self.data_g_o   = Output(3)
        self.data_h_o   = Output(3)
        self.data_i_o   = Output(3).as_reg_init()
        self.data_j_o   = Output(3)
        self.complex_a_i = Complex(8).as_input()
        self.complex_b_i = Complex(8).as_input()
        self.complex_c_i = Complex(8).as_input()
        self.complex_a_o = Complex(8).as_output().as_reg()
        self.complex_b_o = Complex(8).as_output().as_reg_init()
        self.complex_c_o = Complex(8).as_output()
        self.complex_d_o = Complex(8).as_output().as_reg()
        self.complex_e_o = Complex(8).as_output()
        self.complex_f_o = Complex(8).as_output()
        # self.complex_g_o = Complex(8).as_output()

        self.data_a_o     @= UNKNOWN
        self.data_b_o     @= ZERO
        self.data_c_o     @= If(self.data_vld_i)(self.data_a_i)
        self.data_d_o     @= ZERO
        self.data_e_o     @= ZERO
        self.data_f_o     @= ZERO
        self.data_g_o     @= ZERO
        self.data_h_o     @= ZERO
        self.data_i_o     @= ZERO
        self.data_j_o     @= ZERO
        self.complex_a_o  @= ZERO
        self.complex_b_o  @= ZERO
        self.complex_c_o  @= ZERO
        self.complex_d_o  @= ZERO
        self.complex_e_o  @= ZERO
        self.complex_f_o  @= ZERO
        # self.complex_g_o @= ZERO

class B(Module):

    def __init__(self):
        self.data_vld_i = Input(1)
        self.sel_i = Input(1)
        self.data_a_i = Input(2)
        self.data_b_i = Input(2)
        self.complex_i = Complex(8).as_input()
        self.complex_a_o = Complex(8).as_output().as_reg_init()
        self.complex_b_o = Complex(8).as_output()
        self.complex_c_o = Complex(8).as_output()
        self.complex_d_o = Complex(8).as_output()

        self.complex_a = Complex(8)
        self.complex_b = Complex(8)
        self.data_a_o = Output(2).as_reg()
        self.data_b_o = Output(2)

        self.data_a = Reg(2)
        self.data_b = RegInit()


        self.u_a = A()
        # 输入测试
        # 直接连接某个信号
        self.u_a.data_vld_i @= self.data_vld_i
        # 直接连接数字
        self.u_a.data_a_i @= Bin(1)
        # 连接运算结果
        self.u_a.data_b_i @= self.data_a_i + self.data_b_i
        # 控制语句
        self.u_a.data_c_i @= If(self.sel_i)(
                                self.data_a
                            ).Else(
                                self.data_b
                            )
        # 连接运算结果和控制语句
        self.u_a.data_d_i @= self.data_a_i
        self.u_a.data_d_i @= If(self.sel_i)(
                                self.data_a
                            ).Else(
                                self.complex_i.real[1:0]
                            )
        # 输出测试
        # 子模块输出直接连接一个寄存器信号，且该信号只有一个驱动
        self.data_a @= self.u_a.data_a_o
        # 子模块输出直接连接一个寄存器信号，该信号有branch和直接赋值
        self.data_b @= self.u_a.data_b_o
        self.data_b @= If(self.sel_i)(
                        self.data_a
                    )
        # 子模块输出直接连接某个信号，该信号只有branch
        self.data_c =Wire(3)
        self.data_c @= If(self.sel_i)(
                            self.data_b
                        ).Else(
                            self.u_a.data_c_o
                        )
        # 子模块输出驱动多个信号
        self.data_d = Wire()
        self.data_e = RegInit()
        self.data_d @= self.u_a.data_d_o
        self.data_e @= self.u_a.data_d_o

        # 子模块输出驱动一个线网信号
        self.data_f = Wire()
        self.data_f @= self.u_a.data_e_o # ERROR

        # 子模块输出驱动多个信号，其中有直接赋值，也有branch
        self.data_g = Reg()
        self.data_h = Wire()
        self.data_g @= self.u_a.data_f_o
        self.data_g @= If(self.sel_i)(
                            self.data_c
                        )
        self.data_h @= self.u_a.data_f_o

        # 子模块的输出连接到本模块的输出，且本模块的输出为寄存器
        self.data_a_o @= self.u_a.data_g_o
        # 子模块的输出连接到本模块的线网输出
        self.data_b_o @= self.u_a.data_h_o
        # 子模块的输出连接到本模块的输出，且本模块代输出驱动有branch
        self.data_c_o = Output()
        self.data_c_o @= If(self.sel_i)(
                            self.u_a.data_i_o
                        )
        # 子模块的输出连接到本模块的输出，且本模块代输出驱动有branch和assign
        self.data_d_o = Output()
        self.data_d_o @= self.u_a.data_j_o
        self.data_d_o @= If(self.sel_i)(
                            self.data_a
                        ).Else(self.data_b)

        # 容器测试
        # 子模块的输入容器直接连接模块的输入
        self.u_a.complex_a_i @= self.complex_i
        # 子模块的输入容器只存在branch
        self.u_a.complex_b_i @= If(self.sel_i)(
                                    self.complex_i
                                ).Else(
                                    self.complex_a
                                )

        # 子模块的输入容器存在branch和赋值
        self.u_a.complex_c_i @= self.complex_i
        self.u_a.complex_c_i @= If(self.sel_i)(
                                    self.complex_a
                                ).Else(
                                    self.complex_b
                                )

        # 容器输出测试
        # 子模块的容器输出连接到本模块的信号 # ERROR
        self.complex_a @= self.u_a.complex_a_o
        # 子模块的容器输出连接到本模块的信号的Branch
        self.complex_b @= If(self.sel_i)(
                                self.complex_i
                            ).Else(
                                self.u_a.complex_b_o
                            )

        # 子模块的容器输出连接到本模块的信号上，且本模块存在赋值
        self.complex_c = Complex(8)
        self.complex_c @= self.u_a.complex_c_o
        self.complex_c @= If(self.sel_i)(
                            self.complex_a
                        ).Else(
                            self.complex_b
                        )

        # 子模块的容器输出连接到本模块的输出信号上
        # 且本模块的输出为寄存器类型
        self.complex_a_o @= self.u_a.complex_d_o
        # 子模块的容器输出连接到本模块的输出信号上
        # 且本模块的输出信号存在branch
        self.complex_b_o @= self.u_a.complex_e_o
        self.complex_b_o @= If(self.sel_i)(
                                self.complex_i
                            ).Else(
                                self.complex_a
                            )

        # 子模块的容器输出连接到本模块的输出信号上
        self.complex_c_o @= self.u_a.complex_f_o # Error

        # 子模块的容器输出连接到本模块的输出信号上
        # 其中一部分被branch覆盖
        self.complex_d_o @= self.u_a.complex_f_o
        self.complex_d_o.imag @= If(self.sel_i)(
                                    self.u_a.complex_c_o.imag
                                ).Else(UNKNOWN)


if __name__ == "__main__":
    top = Top(history_clear=False).module_gen(B())
    # print(top.get_module_hierarchy())