from pychip import *
from pychip.utils import log2

class MemTest(Module):
    def __init__(self,width,depth):

        addr_width      = log2(depth)

        self.wr         = Input(1)
        self.wr_1       = Input(1)
        self.wdata      = Input(width) 
        self.wdata_1    = Input(width) 
        self.waddr      = Input(addr_width) 
        self.raddr      = Input(addr_width) 
        self.rdata      = Output(width) 

        self.mem  = ram(width,depth)
        self.mem1 = ram(width,depth)


        self.rdata @= self.mem[self.raddr]

        self.mem[self.waddr] @= If(self.wr)(
                                    self.wdata
                                )

        self.mem[self.waddr] @= If( self.wr_1)(
                                    self.wdata_1
                                )


if __name__ == "__main__":
    top = Top(log_level=LogLevel.Debug).module_gen(MemTest(6,10))