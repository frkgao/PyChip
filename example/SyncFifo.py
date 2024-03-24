'''
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
'''

from pychip import *
from pychip.utils import log2

class SyncFifo(Module):
    """同步FIFO

    Args:
        width: FIFO数据的位宽
        depth: FIFO的深度，作为一个简单的例子，深度只支持2的幂
    """

    def __init__(self,width:int = 8,depth:int = 8):

        # 检查FIFO深度是否为2的整数次幂
        if bin(depth).count("1") != 1:
            raise ValueError(f"The Depth[{depth}] of FIFO is not the power of 2")

        # Module类默认带有时钟复位
        # 直接定义FIFO接口信号
        self.fifo_wr        = Input(1)
        self.fifo_din       = Input(width)      # 根据参数确定输入数据位宽
        self.fifo_rd        = Input(1)
        self.fifo_dout      = Output(width)     # 根据参数确定输出数据位宽
        self.full           = Output(1)
        self.empty          = Output(1)


        # 根据FIFO深度推算存储器位宽
        addr_width = log2(depth)

        # 存储器地址控制
        self.wr_addr = reg_init(addr_width+1)
        self.rd_addr = reg_init(addr_width+1)

        self.wr_enable = wire()
        self.rd_enable = wire()

        self.wr_enable @=  ~self.full | (self.full & self.fifo_rd)

        self.rd_enable @=  ~self.empty | (self.empty & self.fifo_wr)

        self.wr_addr @= If(self.wr_enable & self.fifo_wr)(
                                self.wr_addr + Bin(1,addr_width+1)
                            )

        self.rd_addr @= If(self.rd_enable & self.fifo_rd)(
                                self.rd_addr + Bin(1,addr_width+1)
                            )

        # FIFO空满判断
        self.full   @=  (self.wr_addr[addr_width-1:0] == self.rd_addr[addr_width-1:0]) & \
                        (self.wr_addr[addr_width] != self.rd_addr[addr_width])

        self.empty  @= self.wr_addr == self.rd_addr


        # 存储器读写控制
        self.fifo_mem = vector(depth,reg_init(width))

        self.fifo_mem[self.wr_addr[addr_width-1:0]] @=  If(self.wr_enable & self.fifo_wr)(
                                                            self.fifo_din
                                                        )

        self.fifo_dout @= self.fifo_mem[self.rd_addr[addr_width-1:0]]




if __name__ == "__main__":
    top = Top(log_level=LogLevel.Debug).module_gen(SyncFifo())
