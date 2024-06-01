from pychip import *

class DupBd(Bundle):
    def __init__(self):
        self.a = logic(1)
        self.b = logic(2)

class DupTM1(Module):
    def __init__(self):
        self.bd_i = DupBd().as_input()
        self.bd_o = DupBd().as_output()

