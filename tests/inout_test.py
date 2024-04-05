from pychip import *

class IOCell(BlackBox):
    def __init__(self):
        self.io     = InOut(1)
        self.i      = Output(1)
        self.o      = Input(1)
        self.o_en   = Input(1)

        self.set_bb_file_path('./tests/io_cell.sv')



class SUB(Module):
    def __init__(self):
        self.io = InOut(1)

        self.io_i = Wire(1)
        self.io_o = Wire(1)
        self.io_o_en = Wire(1)

        self.io_cell = IOCell()
        self.io_cell.io @= self.io
        self.io_cell.o  @= self.io_o
        self.io_cell.o_en  @= self.io_o_en
        self.io_i @= self.io_cell.i

class IOTest(Module):
    def __init__(self):
        self.io_a = InOut(1)
        self.io_b = InOut(1)


        self.io_a_i = Wire(1)
        self.io_a_o = Wire(1)
        self.io_a_o_en = Wire(1)

        self.io_cell_1 = IOCell()
        self.io_cell_1.io @= self.io_a
        self.io_cell_1.o  @= self.io_a_o
        self.io_cell_1.o_en  @= self.io_a_o_en
        self.io_a_i @= self.io_cell_1.i

        self.sub_io = SUB()
        self.sub_io.io @= self.io_b

        # self.sub_io.io @= self.io_a_i

if __name__ == "__main__":
    top = Top().module_gen(IOTest())

