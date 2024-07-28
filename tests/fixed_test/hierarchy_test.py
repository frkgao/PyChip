
from ..utils.rtl2str import rtl_files2str

from pychip import *

class HierA(Module):
    def __init__(self):
        self.a = Input(1)
        self.b = Output(1)
        self.b @= self.a


class HierB(Module):
    def __init__(self):
        self.a = Input(1)
        self.b = Output(1)

        self.u_a = HierA()
        self.u_a.a @= self.a
        self.b @= self.u_a.b

class HierC(Module):
    def __init__(self):
        self.a = Input(1)
        self.b = Output(1)

        self.u_b = HierB()
        self.u_b.a @= self.a
        self.b @= self.u_b.b

class HierD(Module):
    def __init__(self):
        self.a = Output(1)
        self.b = Input(1)
        self.a @= self.b

class HierTop(Module):
    def __init__(self):
        self.a = Input(1)
        self.b = Output(1)

        self.b @= Bin(1)


        self.u_c = HierC()

        self.u_d = HierD()

        self.u_c.a @= self.u_d.a
        self.u_d.b @= self.u_c.b

def test_hierarchy(get_top):
    top = get_top(obj:=HierTop(),"sv")
    rtl_str = rtl_files2str(top.file_list) # 删除生成的RTL
    assert obj.u_c.u_b.u_a.__obj__.get_full_path_str() == "HierTop.u_c.u_b.u_a"
    assert obj.u_c.u_b.__obj__.get_full_path_str() == "HierTop.u_c.u_b"
    assert obj.u_c.__obj__.get_full_path_str() == "HierTop.u_c"
    assert obj.u_d.__obj__.get_full_path_str() == "HierTop.u_d"
    assert obj.__obj__.get_full_path_str() == "HierTop"

    assert top.get_module_hierarchy() == {
        'HierTop':{
            '__type': 'HierTop',
            'u_c': {
                '__type': 'HierC',
                'u_b': {
                    '__type': 'HierB',
                    'u_a':{
                        '__type': 'HierA'
                    }
                }
             },
             'u_d':{
                     '__type': 'HierD'
             }
            }
    }




