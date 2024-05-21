from pychip import *

class Adder(Module):
    def __init__(self,width = 16):
        self.i_a = Input(width)
        self.i_b = Input(width)
        self.i_c = Input(width)
        self.o_sum = Output()
        self.o_sum @= self.i_a - self.i_b
        self.o_sum @= If(self.i_c)(
            self.i_a + self.i_b
        )

class IQ(Container):
    def __init__(self,width:int = 8):
        self.data_i = logic(width)
        self.data_q = logic(width)

class IQPath(Container):
    def __init__(self, width: int = 8):
        self.data = IQ(width)
        self.data_vld = logic(1)

class ALU(Module):
    def __init__(self,width = 32):
        self.i_a      = Input(width)
        self.i_b      = Input(width)
        self.i_op     = Input(10)
        self.o_data   = Output(width).as_reg_init().as_signed()
        self.iq_a_i   = IQ(16).as_input()
        self.iq_b_i   = IQ(16).as_input()
        self.iq_comb0_o= IQ(16).as_output()
        self.iq_comb1_o= IQPath(16).as_output()
        '''
        单独对某个成员进行类型转换
        '''
        self.iq_comb1_o.data.as_reg()
        self.iq_comb2_o= IQPath(16).as_output().as_reg_init()
        self.iq_comb2_o.data.data_i.set_reset_value(Dec(3))

        self.iq_a_i_data_i = RegInit()
        self.iq_a_i_data_i @= self.iq_b_i.data_q

        self.adder      = Adder(width)
        self.adder.i_a  @= UNKNOWN
        self.adder.i_b  @= self.i_b
        self.adder.i_c  @= (self.i_op == Bin(1))

        self.adder_2    = Adder(width/2)
        self.adder_2.i_a  @= self.i_a[width/2-1:0]
        self.adder_2.i_b  @= self.i_b[width/2-1:0]
        self.adder_2.i_c  @= (self.i_op == Bin(1))

        self.o_data @=  If(self.i_op <= Bin(1))(
                            signed(self.adder.o_sum)
                        ).Elif(self.i_op == Bin(2))(
                            self.i_a * self.i_b
                        ).Elif(self.i_op == Hex(-512))(
                            self.i_a.reduce("|")
                        ).Elif(self.i_op == Hex(4))(
                            self.i_a.reduce("+")
                        ).Elif(self.i_op == Bin(5,signed=True))(
                            self.i_a[0:7:1]
                        ).Elif(self.i_op == Dec(-6))(
                            self.i_a[self.i_b]
                        ).Elif(self.i_op == Bin(-7))(
                            self.i_a[self.i_b*2:2]
                        ).Elif(self.i_op == Bin(8))(
                            self.adder_2.o_sum
                        ).Elif(self.i_op == Dec(9))(
                            repeat(4,self.adder.o_sum)
                        ).Else(
                            Bin(0)
                        )

        self.iq_comb0_o @= self.iq_a_i
        self.iq_comb0_o @= If(self.i_op <= Bin(1))(
                            self.iq_a_i
                        ).Elif(self.i_op == Bin(2))(
                            self.iq_b_i
                        ).Elif(self.i_op == Dec(-3))(
                            self.iq_a_i
                        ).Elif(self.i_op == Hex(-8,4))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(5))(
                            self.iq_a_i
                        ).Elif(self.i_op == Dec(6))(
                            self.iq_b_i
                        ).Elif(self.i_op == Hex(0xffff))(
                            self.iq_a_i
                        ).Else(
                            ZERO
                        )

        self.iq_comb1_o.data_vld @= self.i_op == Bin(1)
        self.iq_comb1_o.data @= self.iq_a_i
        self.iq_comb1_o.data @= If(self.i_op <= Bin(1))(
                            self.iq_a_i
                        ).Elif(self.i_op == Bin(2,signed=True))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(3))(
                            self.iq_a_i
                        ).Elif(self.i_op == Hex(4))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(5))(
                            self.iq_a_i
                        ).Elif(self.i_op == Dec(6))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(7))(
                            self.iq_a_i
                        )
        self.iq_comb2_o.data_vld @= self.i_op == Bin(3)
        # self.iq_comb2_o.data @= self.iq_a_i
        self.iq_comb2_o.data @= If(self.i_op <= Bin(1))(
                            self.iq_a_i
                        ).Elif(self.i_op == Bin(2,signed=True))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(3))(
                            self.iq_a_i
                        ).Elif(self.i_op == Hex(4))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(5))(
                            self.iq_a_i
                        ).Elif(self.i_op == Dec(6))(
                            self.iq_b_i
                        ).Elif(self.i_op == Bin(7))(
                            self.iq_a_i
                        ).Else(
                            UNKNOWN
                        )

        self.num1 = RegInit().set_reset_edge(True)
        self.num2 = Reg().set_clock_edge(False)
        self.num1 @= Dec(10)
        self.num2 @= Dec(1,signed=True)

        self.any1 = Wire()
        self.any1 @= Any(self.i_a == self.i_b,self.i_op == Bin(1),self.iq_a_i.data_i)

class TestTop():

    top = Adder()

    def test_adder_inst(self):
        assert TestTop.top.i_a.__node__.cell_name == "i_a"
        assert TestTop.top.i_b.__node__.cell_name == "i_b"
        assert TestTop.top.i_c.__node__.cell_name == "i_c"
        assert TestTop.top.o_sum.__node__.cell_name == "o_sum"
        assert TestTop.top.o_sum.__node__.width == 16

if __name__ == "__main__":
    # dut = ALU()
    top = Top(PYCHIP_ERROR,history_clean=True).rtl_gen(ALU(),rtl_type="v")
    # print(get_verilog(ALU()))