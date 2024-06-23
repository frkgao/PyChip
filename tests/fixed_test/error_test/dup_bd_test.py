from pychip import *

import pytest

from pychip.comm.exception import PyChipDefError

@pytest.fixture
def init_dup_module():
    class DupBd(Interface):
        def __init__(self):
            self.a = Input(1)
            self.b = Output(2)

    class DupTM1(Module):
        def __init__(self):
            self.intf_bd = DupBd()
    return DupTM1()

def test_dup_mod(init_dup_module):
    a = init_dup_module
    with pytest.raises(PyChipDefError):
        class DupBd(Bundle):
            def __init__(self):
                self.c = logic(3)
                self.d = logic(4)

