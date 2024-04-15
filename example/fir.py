'''
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
'''

#######################
# file name: fir.py
#######################

from random import randint
from pychip import *

class FIR(Module):
    def __init__(self, coef_table:list, dw = 16):
        self.data_in     = Input(dw)
        self.data_out    = Output()

        n  = len(coef_table)

        self.z_vec = vector(n,logic()).as_reg_init()
        self.m_vec = vector(n,logic())

        self.z_vec[0] @= self.data_in
        for i in range(1,n):
            self.z_vec[i] @= self.z_vec[i-1]

        for i in range(n):
            self.m_vec[i] @= self.z_vec[i] * coef_table[i]

        self.data_out @= self.m_vec.reduce("+")

if __name__ == "__main__":
    coef_table = [randint(1,8) for _ in range(500)]
    try:
        top = Top().module_gen(FIR(coef_table=coef_table,dw = 8))
    except RecursionError as e:
        print(e)