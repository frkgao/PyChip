from pychip import *


class MyData(Container):
    def __init__(self):
        self.i = logic(8)
        self.q = logic(8)


class MyDataBundle(Container):
    def __init__(self):
        self.vld = logic(1)
        self.data = MyData()


class AssignTest(Module):
    def __init__(self):
        self.sel     = Input(1)
        self.sel2    = Input(1)
        self.data1_i = Input(8)
        self.data2_i = Input(8)
        self.data3_i = Input(8)
        self.my_data_i = MyData().as_input()
        self.my_data_bd1_i = MyDataBundle().as_input()
        self.my_data_bd2_i = MyDataBundle().as_input()

        self.wire_data = Wire(8)
        self.reg_data = Reg(8)
        self.reg_init_data = RegInit(8)
        self.wire_bundle1 = MyDataBundle()
        self.wire_bundle2 = MyDataBundle()
        self.wire_bundle3 = MyDataBundle()
        self.reg_bundle1 = MyDataBundle().as_reg()
        self.reg_init_bundle1 = MyDataBundle().as_reg_init()

        self.wire_data @= If(self.sel)(
            self.data2_i
        ).Else(
            self.data3_i
        )
        self.wire_data @= self.data1_i

        self.reg_data @= If(self.sel)(
            self.data2_i
        ).Elif(self.sel2)(
            self.data3_i
        )
        self.reg_data @= self.data1_i

        self.reg_init_data @= If(self.sel)(
            self.data2_i
        ).Else(              # error
            self.data3_i
        )
        self.reg_init_data @= self.data1_i

        # 容器成员单独赋值
        self.wire_bundle1 @= ZERO
        self.wire_bundle1 @= If(self.sel)(
                                self.my_data_bd1_i
                            ).Elif(self.sel2)(
                                self.my_data_bd2_i
                            )

        self.wire_bundle1.data @= self.my_data_i

        # 容器成员单独赋值后，容器整体赋值
        self.wire_bundle2.data @= self.my_data_i
        self.wire_bundle2 @= ZERO
        self.wire_bundle2 @= If(self.sel)(
                                self.my_data_bd1_i
                            ).Elif(self.sel2)(
                                self.my_data_bd2_i
                            )

        # 容器成员单独赋值后，容器整体赋值
        self.wire_bundle3.data @= self.my_data_i
        self.wire_bundle3 @= If(self.sel)(
                                self.my_data_bd1_i
                            ).Elif(self.sel2)(
                                self.my_data_bd2_i
                            )

        self.reg_bundle1 @= ZERO
        self.reg_bundle1 @= If(self.sel)(
                                self.my_data_bd1_i
                            ).Elif(self.sel2)(
                                self.my_data_bd2_i
                            )
        self.reg_bundle1.data @= self.my_data_i

        self.reg_init_bundle1 @= ZERO
        self.reg_init_bundle1 @= If(self.sel)(
                                self.my_data_bd1_i
                            ).Elif(self.sel2)(
                                self.my_data_bd2_i
                            )
        self.reg_init_bundle1.data @= self.my_data_i

if __name__ == "__main__":
    top = Top(history_clear=False).module_gen(AssignTest(),rtl_type="v")
