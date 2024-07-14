import logging
from pychip import *

import pytest

from pychip.comm.exception import PyChipValueError

def test_add_unsigned():
    a = Wire(2)
    b = Wire(2)
    assert (a + b).__node__.signed == False
    assert (a + 12).__node__.signed == False
    assert (b + 20).__node__.signed == False

    e = Wire(3).as_signed()
    f = Wire(5)
    assert (e + f).__node__.signed == False
    assert (e + f + 12).__node__.signed == False

    h = Wire(3).as_signed()
    i = Wire(5).as_signed()
    assert (h + i + f).__node__.signed == False



def test_add_signed():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    assert (a + b).__node__.signed == True
    assert (a + b + 12).__node__.signed == True

def test_sub_unsigned():
    a = Wire(2)
    b = Wire(2)
    assert (a - b).__node__.signed == False

    e = Wire(3).as_signed()
    f = Wire(5)
    assert (e - f).__node__.signed == False

    h = Wire(3).as_signed()
    i = Wire(5).as_signed()
    assert (h - i - f).__node__.signed == False

def test_sub_signed():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    assert (a - b).__node__.signed == True
    d = Wire(5).as_signed()
    assert (a - b + d).__node__.signed == True

    assert (a - 12).__node__.signed == True
    assert (-12 - b).__node__.signed == True

def test_mul_unsigned():
    a = Wire(2)
    b = Wire(2)
    assert (a * b).__node__.signed == False
    assert (a * 12).__node__.signed == False

    e = Wire(3).as_signed()
    f = Wire(5)
    assert (e * f).__node__.signed == False
    assert (12 * f).__node__.signed == False
    assert (-9 * f).__node__.signed == False

    h = Wire(3).as_signed()
    i = Wire(5).as_signed()
    assert (h * i + f).__node__.signed == False

def test_mul_signed():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    assert (a * b).__node__.signed == True
    d = Wire(5).as_signed()
    assert (a * b - d).__node__.signed == True
    assert (a * b * 12).__node__.signed == True

def test_div_unsigned():
    a = Wire(2)
    b = Wire(2)
    assert (a / b).__node__.signed == False

    e = Wire(3).as_signed()
    f = Wire(5)
    assert (e / f).__node__.signed == False

    h = Wire(3).as_signed()
    i = Wire(5).as_signed()
    assert (h / i + f).__node__.signed == False

def test_div_signed():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    assert (a / b).__node__.signed == True
    d = Wire(5).as_signed()
    assert (a / b + d).__node__.signed == True

def test_mod_unsigned():
    a = Wire(2)
    b = Wire(2)
    assert (a % b).__node__.signed == False

    e = Wire(3).as_signed()
    f = Wire(5)
    assert (e % f).__node__.signed == False

    h = Wire(3).as_signed()
    i = Wire(5).as_signed()
    assert (h % i + f).__node__.signed == False

def test_mod_signed():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    assert (a % b).__node__.signed == True
    d = Wire(5).as_signed()
    assert (a % b + d).__node__.signed == True

def test_logical_and_sign():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    assert AND(a,b).__node__.signed == False
    d = Wire(5)
    e = Wire(5)
    assert AND(d,e).__node__.signed == False

def test_logical_or_sign():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    c = OR(a,b)
    assert c.__node__.signed == False
    d = Wire(5)
    e = Wire(5)
    f = OR(d,e)
    assert f.__node__.signed == False

def test_compare_sign():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    assert (a > b).__node__.signed == False
    assert (a >= b).__node__.signed == False
    assert (a == b).__node__.signed == False
    assert (a != b).__node__.signed == False
    assert (a < b ).__node__.signed == False
    assert (a <= b).__node__.signed == False

    i = Wire(5)
    j = Wire(5)
    assert (i >  j).__node__.signed == False
    assert (i >= j).__node__.signed == False
    assert (i == j).__node__.signed == False
    assert (i != j).__node__.signed == False
    assert (i <  j).__node__.signed == False
    assert (i <= j).__node__.signed == False

def test_bit_wise_sign():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    assert (a & b).__node__.signed == True
    assert (a | b).__node__.signed == True
    assert (a ^ b).__node__.signed == True

    f = Wire(5)
    g = Wire(100)
    assert (f & g).__node__.signed == False
    assert (f | g).__node__.signed == False
    assert (f ^ g).__node__.signed == False

def test_shift_sign():
    a = Wire(2).as_signed()
    b = Wire(5).as_signed()
    c = Reg(4)
    assert (a >> b).__node__.signed == True
    assert (a << b).__node__.signed == True
    assert (a >> 5).__node__.signed == True
    assert (a << 8).__node__.signed == True
    assert (a.arith_rshift(b)).__node__.signed == True
    assert (a.arith_rshift(10)).__node__.signed == True

    assert (c >> b).__node__.signed == False
    assert (c << b).__node__.signed == False
    assert (c << 6).__node__.signed == False
    assert (c << 11).__node__.signed == False
    assert (c.arith_rshift(b)).__node__.signed == False
    assert (c.arith_rshift(20)).__node__.signed == False

def test_shift_error():
    with pytest.raises(PyChipValueError):
        a = Wire(2)
        a >> -12

    with pytest.raises(PyChipValueError):
        a = Reg(12)
        a << -2

    with pytest.raises(PyChipValueError):
        a = RegInit(12)
        a.arith_rshift(-10)


def test_mismatch_sign_add(caplog):
    class MisMatchAddM(Module):
        def __init__(self):
            self.i_a = Input(2).as_signed()
            self.i_b = Input(2)
            self.o_a = Output(2)


            self.o_a @= self.i_a + self.i_b

    with caplog.at_level(logging.WARNING):
        get_verilog(MisMatchAddM())
        assert "WARNING" in caplog.text
        assert "PyChip" in caplog.text
        assert "009" in caplog.text
        assert "(i_a + i_b)" in caplog.text

    caplog.clear()