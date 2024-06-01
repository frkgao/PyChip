from pychip import *
from dup_bd_module import DupTM1

import pytest

from pychip.comm.exception import PyChipDefError

class DupBd(Bundle):
    def __init__(self):
        self.c = logic(3)
        self.d = logic(4)

class DupTM2(Module):
    def __init__(self):
        self.bd_i = DupBd().as_input()
        self.bd_o = DupBd().as_output()

class DupTop(Module):
    def __init__(self):
        self.i_a = Input(1)
        self.o_a = DupBd()


        self.m1 = DupTM1()
        self.m1.intf_bd @= ZERO

        self.m2 = DupTM2()
        self.m2.bd_i @= ZERO

        self.o_a @= ZERO


def test_dup_mod():
    with pytest.raises(PyChipDefError):
        get_verilog(DupTop())

    with pytest.raises(PyChipDefError):
        get_sverilog(DupTop())

if __name__ == "__main__":
    top = Top().rtl_gen(DupTop())