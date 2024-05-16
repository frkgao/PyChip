from collections.abc import Iterable, Sequence
from pychip import *

class TestContainer(Container):
    def __init__(self,width:int = 4):
        self.a = logic(1)
        self.b = logic(2)
        self.c = logic(3)
        self.d = logic(width)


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
        self.o3 = Output(3)
        self.o4 = Output()

        # default test
        # 测试具有位宽的cell的0赋值
        self.t_w1 = Wire(1)
        self.t_w2 = Wire(2)
        self.t_w3 = Wire(3)
        self.t_w1 @= ZERO
        self.t_w2 @= ZERO
        self.t_w3 @= ZERO

        #测试自动推断位宽时的0赋值
        self.t_w_any = Wire()
        self.t_w_any @= ZERO

        # 测试分支里的0赋值
        # loader带位宽
        self.o1 @= If(self.i_1)(
                        self.t_w1
                   ).Elif(self.i_2 > 0)(
                        ZERO
                   ).Else(
                       ZERO
                   )
        self.o2 @= If(self.i_1 <0 )(
                        self.t_w2
                   ).Elif(self.i_2 > 0)(
                        self.t_w3
                   ).Else(
                       ZERO
                   )

        self.o3 @= Case(self.i_3)(
                    Is(ZERO) == self.t_w3,
                    Is(Bin(1)) == (self.i_1 + self.i_3),
                    default = UNKNOWN
        )

        self.o4 @= Case(self.i_3)(
                    Is(ZERO) == concat(self.t_w1,self.t_w3),
                    Is(Bin(1))(
                        If(self.i_1 == ZERO)(
                            self.t_w2
                        )
                    ),
                    Is(Dec(2))(
                        If(self.i_2 < Dec(1))(
                            self.i_3
                        )
                    ),
                    default=ZERO
                   )

        self.container_test()
        self.vector_test()
        self.vector_slice_test()

    def container_test(self):
        self.t_c1 = TestContainer()
        self.t_c2 = TestContainer(4)
        self.t_c3 = TestContainer(5)

        self.t_c1 @= ZERO
        self.t_c2 @= UNKNOWN
        self.t_c3 @= If(self.i_1)(
                        self.t_c1
                     ).Elif(self.i_2 < Bin(0))(
                         self.t_c2
                     ).Else(
                         ZERO
                     )

    def vector_test(self):
        self.t_v0 = vector(2,logic(3))
        self.t_v1 = vector(2,logic(3)).as_reg()
        self.t_v2 = vector(3,logic(5)).as_reg_init()

        self.t_v3 = vector(2,logic(3))
        self.t_v4 = vector(4,logic(3)).as_reg()
        self.t_v5 = vector(3,logic(5)).as_reg_init()

        #测试直接整体赋值
        self.t_v0 @= ZERO
        self.t_v1 @= ZERO
        self.t_v2 @= ZERO

        # #测试分支里整体赋值
        self.t_v3 @= If(self.i_1)(
                        self.t_v0
                    ).Else(
                        ZERO
                    )

        self.t_v4[1:0] @= If(self.i_2 < Bin(0))(
                              self.t_v1
                          ).Else(
                              ZERO
                          )

        self.t_v4[3:2] @= If(self.i_2 > Bin(0))(
                              self.t_v3
                          ).Else(
                              ZERO
                          )

        self.t_v5 @= If(self.i_3 > Bin(0))(
                        self.t_v2
                    ).Else(
                        ZERO
                    )

        self.t_vc1 = vector(3,TestContainer())
        self.t_vc2 = vector(3,TestContainer())

        print(isinstance(self.t_vc1,Sequence))
        print(isinstance(self.t_vc1,Iterable))
        print(isinstance(self.t_vc1[0],Sequence))
        print(isinstance(self.t_vc1[0],Iterable))
        print(isinstance(self.t_vc1[0],Interface))

        self.t_vc1 @= ZERO

        self.t_vc2 @= If(self.i_3)(
                        self.t_vc1
                    ).Else(
                        ZERO
                    )

        self.t_vv1 = vector(2,vector(4,logic(1)))
        self.t_vv2 = vector(2,vector(4,logic(1)))

        self.t_vv1 @= ZERO
        self.t_vv2 @= If(self.i_4 + self.i_1 > 0)(
                        self.t_vv1
                    ).Else(
                        ZERO
                    )

    def vector_slice_test(self):
        self.t_vs1 = vector(4,logic(3)).as_reg()
        # self.t_vs2 = vector(4,logic(3)).as_reg()

        self.t_vs1[0] @= self.t_v0[0]
        self.t_vs1[2:1] @= self.t_v1
        self.t_vs1[3] @= ZERO

        self.tvs3 = vector(4,logic(3)).as_reg_init()
        self.tvs4 = vector(2,vector(2,logic(3)))

        self.tvs3[1:0] @= If(self.i_1)(
                            self.t_v0
                        ).Elif(self.i_2)(
                            self.t_v1
                        ).Else(
                            ZERO
                        )

        self.tvs3[3:2] @= If(self.i_3)(
                            self.t_v3
                        ).Else(
                            self.t_v2[2:1]
                        )

        self.tvs4[0] @= If(self.i_5)(
                            self.tvs3[3:2]
                        ).Elif(self.i_4)(
                             self.tvs3[1:0]
                        ).Else(
                            ZERO
                        )

        self.tvs4[1] @= If(self.i_5)(
                            self.tvs3[1:0]
                        ).Elif(self.i_4)(
                             self.tvs3[3:2]
                        ).Else(
                            ZERO
                        )

if __name__ == "__main__":
    top = Top(history_clear=False).module_gen(DefaultZeroTest(),rtl_type='v')

