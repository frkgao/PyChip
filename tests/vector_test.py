
from pychip import *

class VecIF(Container):
    def __init__(self):
        self.a = logic(1)
        self.b = logic(2)
        self.c = logic(3)


class VecTest(Module):
    def __init__(self,width):
        self.i_0 = Input(width)
        self.i_1 = Input(width)
        self.i_2 = Input(width)
        self.i_3 = Input(width*2)
        self.o_1 = Output()


        self.v_0 = vector(4,logic(2))
        self.v_1 = vector(2,logic(2)).as_reg()
        self.v_2 = vector(4,logic(2)).as_reg()
        self.v_3 = vector(3,logic(3)).as_reg()

        self.v_0[0].as_reg()
        a = self.v_0[0]
        self.v_0[1].as_reg()
        # self.v_0[2].as_reg_init()
        self.v_0[0] @= self.i_0
        self.v_0[1] @= self.i_1
        self.v_0[2] @= self.i_2
        self.v_0[3] @= self.i_3

        self.v_1        @= self.v_0[2:3]
        self.v_2[2:1]   @= self.v_1
        self.v_2[0]     @= self.i_2
        self.v_2[3]     @= self.i_3
        self.v_3        @= self.v_0[3:1]
        b = self.v_0[3:1]

        self.nested_vector_test()
        self.mixed_vector_test()
        self.vector_container_test()
        self.vector_error_test()

        self.o_1 @= self.v_0[0] + self.v_1[1] + self.vv_1[0][1]

    def nested_vector_test(self):
        self.vv_1 = vector(2,vector(4,logic(4)))
        self.vv_1[0] @= self.v_0
        self.vv_1[1] @= self.v_2

    def mixed_vector_test(self):
        self.m_vec = mixed_vector((vector(i,logic(2)).as_reg() for i in range(1,4)))
        self.m_vec[0][0] @= self.v_0[0]
        self.m_vec[1]    @= self.v_1
        self.m_vec[2]    @= self.v_3

    def vector_container_test(self):
        self.v_c_0 = vector(2,VecIF())
        self.v_c_0[0].a @= self.i_0
        self.v_c_0[0].b @= self.v_0[self.i_0]
        self.v_c_0[0].c @= self.v_2[self.i_1]
        self.v_c_0[1].a @= self.v_1[self.i_2]
        self.v_c_0[1].b @= self.vv_1[0][self.i_3]
        self.v_c_0[1].c @= self.m_vec[2][self.i_3]

    def vector_error_test(self):
        self.v_err  = vector(8,vector(2,logic(3))).as_reg()
        self.v0_err = vector(2,logic(3)).as_reg()
        self.v1_err = vector(2,vector(2,logic(3))).as_reg()
        self.v3_err = vector(2,logic(3)).as_reg()
        self.w0_err = Wire(3)

        self.v0_err @= self.v_err[2]  # pass
        self.v1_err @= self.v_err[4:3] # pass
        self.v3_err @= self.v_err[self.i_0] # pass
        # self.w0_err @= self.v_err[self.i_1] fail
        self.v_err @= ZERO


if __name__ == "__main__":
    top = Top(log_level=PYCHIP_DEBUG,history_clear=False).module_gen(VecTest(width = 4))
    # print(top.get_module_hierarchy())
    # top.print_all_expression()
    for cell in VecTest(width = 4).v_0:
        print(cell.__node__.get_original_name())

    for cell in reversed(VecTest(width = 4).v_0):
        print(cell.__node__.get_original_name())