from pychip import *

class DupBd(Interface):
    def __init__(self):
        self.a = Input(1)
        self.b = Output(2)

class DupTM1(Module):
    def __init__(self):
        self.intf_bd = DupBd()

