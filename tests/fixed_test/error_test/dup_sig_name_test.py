

import logging
from pychip import *

import pytest

class DupNameBdA(Bundle):
    def __init__(self):
        self.a = logic(1)

class DupNameBdB(Bundle):
    def __init__(self):
        self.a = DupNameBdA()
        self.b = logic(1)

def test_dup_with_input(caplog):
    class DupInM(Module):
        def __init__(self):
            self.i_a = DupNameBdB().as_input()
            self.i_a_a_a = Output(1)

            self.i_a_a_a @= self.i_a.a.a

    with caplog.at_level(logging.ERROR):
        get_verilog(DupInM())
        assert "ERROR" in caplog.text
        assert "PyChip" in caplog.text
        assert "001" in caplog.text
        assert "i_a_a_a" in caplog.text
        assert "DupInM" in caplog.text

    caplog.clear()


def test_dup_with_output(caplog):
    class DupOutM(Module):
        def __init__(self):
            self.i_a = Input(1)
            self.i_b = Input(1)
            self.i_c = Input(1)
            self.o_a = DupNameBdB().as_output()
            self.o_a_a_a = Output(1)

            self.o_a.a.a @= self.i_a
            self.o_a.b @= self.i_b
            self.o_a_a_a @= self.i_a

    with caplog.at_level(logging.ERROR):
        get_verilog(DupOutM())
        assert "ERROR" in caplog.text
        assert "PyChip" in caplog.text
        assert "001" in caplog.text
        assert "o_a_a_a" in caplog.text
        assert "DupOutM" in caplog.text

    caplog.clear()


def test_dup_with_internal(caplog):
    class DupM(Module):
        def __init__(self):
            self.i_a = Input(1)
            self.o_a = Output(1)

            self.o_a @= self.i_a

            self.a = DupNameBdB()
            self.a.a.a @= self.i_a
            self.a.b @= self.i_a
            self.a_a_a = Reg(1)

            self.a_a_a @= self.i_a

    with caplog.at_level(logging.ERROR):
        get_verilog(DupM())
        assert "ERROR" in caplog.text
        assert "PyChip" in caplog.text
        assert "001" in caplog.text
        assert "a_a_a" in caplog.text
        assert "DupM" in caplog.text

    caplog.clear()