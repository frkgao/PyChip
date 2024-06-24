
from pychip import *

import logging
import pytest



def test_default_branch(caplog):
    class AssignErrorM(Module):
        def __init__(self):
            self.sel = Input(1)
            self.i_a = Input(1)
            self.o_a = Output(1)

            self.data = RegInit()

            self.o_a @= self.i_a

            self.data @= If(self.sel)(
                            self.i_a
                        ).Else(
                            Bin(0)
                        )

            self.data @= self.o_a

    with caplog.at_level(logging.ERROR):
        get_verilog(AssignErrorM())
        assert "ERROR" in caplog.text
        assert "PyChip" in caplog.text
        assert "007" in caplog.text
        assert "data" in caplog.text
        assert "AssignErrorM" in caplog.text

    caplog.clear()