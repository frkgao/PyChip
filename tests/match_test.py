from pychip import *

class Decoder(Module):
    def __init__(self,width = 16):
        self.i_ins    = Input(width)
        self.i_ins2   = Input(width*2)
        self.i_curr_st= Input(2)
        self.o_is_add = Output()
        self.o_is_sub = Output()
        self.o_is_r_op = Output()
        self.o_is_i_op = Output()
        self.o_is_test = Output()
        self.o_is_m_st = Output()
        self.o_priv_en = Output()

        self.o_is_add @= self.i_ins.match('HxX_b1')
        self.o_is_sub @= self.i_ins.match('hFx_A0')
        self.o_is_r_op@= self.i_ins.match('Bx010')
        self.o_is_i_op@= self.i_ins.match('b_x100')
        self.o_is_test @= self.i_ins2.match('hAxx1_Exd1')

        self.o_is_m_st@= self.i_curr_st.match(Dec(3))
        self.o_priv_en@= self.i_curr_st.match(Dec(3),"bx1",Hex(1))

if __name__ == "__main__":
    top = Top(history_clear=False).module_gen(Decoder())