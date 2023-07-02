from pychip import *
from smoke_test import Adder

class ModuleTest(Module):
    def __init__(self):
        self.a = vector(4,wire(8)).as_input()
        self.b = vector(4,wire(8)).as_input()
        self.c = vector(4,wire()).as_input()
        self.o = vector(4,wire(8)).as_output()
        self.u_addr_vec = m_replicate(Adder(8),4)
        
        for i in range(4):
            self.u_addr_vec[i].i_a @= self.a[i]
            self.u_addr_vec[i].i_b @= self.b[i]
            self.u_addr_vec[i].i_c @= self.c[i]
            self.o[i] @= self.u_addr_vec[i].o_sum


if __name__ == "__main__":
    top = Top().module_gen(ModuleTest())
    top.print_all_module_hierarchy()
    flist = top.file_list