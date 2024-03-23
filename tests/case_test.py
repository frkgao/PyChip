from pychip import *

class CaseTest(Module):
    def __init__(self):
        self.i_a = Input(1)
        self.i_b = Input(2)
        self.i_c = Input(3)
        self.i_d = Input(8)
        self.o_a = Output()


        self.addr = wire(2)
        self.data = wire(3)

        self.data @= Case(self.addr)(
                        Is(Bin(0))  == self.i_a * self.i_d,
                        Is(Bin(1))  == self.i_b,
                        Is(Bin(2))  == self.i_c,
                        Default     == Bin(0)
                     )

        self.o_a @= Case(concat(self.i_a,self.i_b))(
                        Is(Bin(0))(
                            If(self.i_b >= Bin(2))(
                                self.i_c
                            )
                        ),
                        Is(Bin(2))(
                            self.data
                        )
                    )
        self.case_test_1()
        self.default_case_append()
        self.iter_case_test()

    def case_test_1(self):
        self.tc_1_0 = wire(12)
        self.tc_1_1 = wire(2)
        self.tc_1_3 = wire(4)
        self.tc_1_4 = reg_init()

        self.tc_1_4 @=  Case(self.addr)(
                            Is(Bin(0)) == self.i_a,
                            Is(Bin(2)) == self.i_b,
                            Is(self.tc_1_1)(
                                If(self.tc_1_3 >= 12)(
                                    self.i_d
                                )
                            ),
                            # Default == Bin(9)
                        )
        self.tc_1_4 @= If(self.i_a)(
                            self.i_d
                        )


    def default_case_append(self):
        '''
        测试分支添加时能否检测default分支
        '''
        self.tc_2_1 = reg_init()
        self.tc_2_1 @= Case(self.i_b)(
                        Is(Bin(0))  == self.i_a * self.i_d,
                        Is(Bin(1))  == self.i_b,
                        Is(Bin(2))  == self.i_c,
                     )
        self.tc_2_1 @= Bin(0)

    def iter_case_test(self):
        self.tc_3_1 = reg()

        l1 = [1,2,4,6]

        self.tc_3_1 @= Case(self.i_c)(
            *[Is(Dec(i)) == self.i_d[i-1:0] for i in l1]
        )
        self.tc_3_1 @= Bin(0)


if __name__ == "__main__":

    Top().module_gen(CaseTest())