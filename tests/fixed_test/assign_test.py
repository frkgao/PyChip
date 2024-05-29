from copy import deepcopy

import pytest
from pychip import *

from ..utils.test_top_cmp import top_cmp_fixt,get_top

verilog_string = r"""// target_file::AssignModule.v
module AssignModule(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire                    sel                     , //Wire     * sel
    input  wire                    sel2                    , //Wire     * sel2
    input  wire         [7:0]      data1_i                 , //Wire     * data1_i
    input  wire         [7:0]      data2_i                 , //Wire     * data2_i
    input  wire         [7:0]      data3_i                 , //Wire     * data3_i
    input  wire         [7:0]      my_data_i_i             , //Wire     * my_data_i.i
    input  wire         [7:0]      my_data_i_q             , //Wire     * my_data_i.q
    input  wire                    my_data_bd1_i_vld       , //Wire     * my_data_bd1_i.vld
    input  wire         [7:0]      my_data_bd1_i_data_i    , //Wire     * my_data_bd1_i.data.i
    input  wire         [7:0]      my_data_bd1_i_data_q    , //Wire     * my_data_bd1_i.data.q
    input  wire                    my_data_bd2_i_vld       , //Wire     * my_data_bd2_i.vld
    input  wire         [7:0]      my_data_bd2_i_data_i    , //Wire     * my_data_bd2_i.data.i
    input  wire         [7:0]      my_data_bd2_i_data_q      //Wire     * my_data_bd2_i.data.q
);

reg         [7:0]           wire_data               ; // Wire     * wire_data
reg         [7:0]           reg_data                ; // Reg      * reg_data
reg         [7:0]           reg_init_data           ; // RegInit  * reg_init_data
reg                         wire_bundle1_vld        ; // Wire     * wire_bundle1.vld
wire        [7:0]           wire_bundle1_data_i     ; // Wire     * wire_bundle1.data.i
wire        [7:0]           wire_bundle1_data_q     ; // Wire     * wire_bundle1.data.q
reg                         wire_bundle2_vld        ; // Wire     * wire_bundle2.vld
reg         [7:0]           wire_bundle2_data_i     ; // Wire     * wire_bundle2.data.i
reg         [7:0]           wire_bundle2_data_q     ; // Wire     * wire_bundle2.data.q
reg                         wire_bundle3_vld        ; // Wire     * wire_bundle3.vld
reg         [7:0]           wire_bundle3_data_i     ; // Wire     * wire_bundle3.data.i
reg         [7:0]           wire_bundle3_data_q     ; // Wire     * wire_bundle3.data.q
reg                         reg_bundle1_vld         ; // Reg      * reg_bundle1.vld
reg         [7:0]           reg_bundle1_data_i      ; // Reg      * reg_bundle1.data.i
reg         [7:0]           reg_bundle1_data_q      ; // Reg      * reg_bundle1.data.q
reg                         reg_init_bundle1_vld    ; // RegInit  * reg_init_bundle1.vld
reg         [7:0]           reg_init_bundle1_data_i ; // RegInit  * reg_init_bundle1.data.i
reg         [7:0]           reg_init_bundle1_data_q ; // RegInit  * reg_init_bundle1.data.q

always @(*) begin
    wire_data = data1_i;
    if (sel) begin
        wire_data = data2_i;
    end
    else begin
        wire_data = data3_i;
    end
end
always @(posedge clock ) begin
    if (sel) begin
        reg_data <= data2_i;
    end
    else if (sel2) begin
        reg_data <= data3_i;
    end
    else begin
        reg_data <= data1_i;
    end
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_data <= 8'b0;
    end
    else if (sel) begin
        reg_init_data <= data2_i;
    end
    else begin
        reg_init_data <= data3_i;
    end
end
always @(*) begin
    wire_bundle1_vld = 1'b0;
    if (sel) begin
        wire_bundle1_vld = my_data_bd1_i_vld;
    end
    else if (sel2) begin
        wire_bundle1_vld = my_data_bd2_i_vld;
    end
end
assign wire_bundle1_data_i = my_data_i_i;
assign wire_bundle1_data_q = my_data_i_q;
always @(*) begin
    wire_bundle2_vld = 1'b0;
    wire_bundle2_data_i = 8'b0;
    wire_bundle2_data_q = 8'b0;
    if (sel) begin
        wire_bundle2_vld = my_data_bd1_i_vld;
        wire_bundle2_data_i = my_data_bd1_i_data_i;
        wire_bundle2_data_q = my_data_bd1_i_data_q;
    end
    else if (sel2) begin
        wire_bundle2_vld = my_data_bd2_i_vld;
        wire_bundle2_data_i = my_data_bd2_i_data_i;
        wire_bundle2_data_q = my_data_bd2_i_data_q;
    end
end
always @(*) begin
    if (sel) begin
        wire_bundle3_vld = my_data_bd1_i_vld;
        wire_bundle3_data_i = my_data_bd1_i_data_i;
        wire_bundle3_data_q = my_data_bd1_i_data_q;
    end
    else if (sel2) begin
        wire_bundle3_vld = my_data_bd2_i_vld;
        wire_bundle3_data_i = my_data_bd2_i_data_i;
        wire_bundle3_data_q = my_data_bd2_i_data_q;
    end
end
always @(posedge clock ) begin
    if (sel) begin
        reg_bundle1_vld <= my_data_bd1_i_vld;
    end
    else if (sel2) begin
        reg_bundle1_vld <= my_data_bd2_i_vld;
    end
    else begin
        reg_bundle1_vld <= 1'b0;
    end
end
always @(posedge clock ) begin
    reg_bundle1_data_i <= my_data_i_i;
    reg_bundle1_data_q <= my_data_i_q;
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_bundle1_vld <= 1'b0;
    end
    else if (sel) begin
        reg_init_bundle1_vld <= my_data_bd1_i_vld;
    end
    else if (sel2) begin
        reg_init_bundle1_vld <= my_data_bd2_i_vld;
    end
    else begin
        reg_init_bundle1_vld <= 1'b0;
    end
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_bundle1_data_i <= 8'b0;
        reg_init_bundle1_data_q <= 8'b0;
    end
    else begin
        reg_init_bundle1_data_i <= my_data_i_i;
        reg_init_bundle1_data_q <= my_data_i_q;
    end
end


endmodule
// -- Module [AssignModule] End -- //
"""

sverilog_string = r"""// target_file::AssignModule.sv
module AssignModule(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic                    sel                     , //Wire     * sel
    input  logic                    sel2                    , //Wire     * sel2
    input  logic         [7:0]      data1_i                 , //Wire     * data1_i
    input  logic         [7:0]      data2_i                 , //Wire     * data2_i
    input  logic         [7:0]      data3_i                 , //Wire     * data3_i
    input  logic         [7:0]      my_data_i_i             , //Wire     * my_data_i.i
    input  logic         [7:0]      my_data_i_q             , //Wire     * my_data_i.q
    input  logic                    my_data_bd1_i_vld       , //Wire     * my_data_bd1_i.vld
    input  logic         [7:0]      my_data_bd1_i_data_i    , //Wire     * my_data_bd1_i.data.i
    input  logic         [7:0]      my_data_bd1_i_data_q    , //Wire     * my_data_bd1_i.data.q
    input  logic                    my_data_bd2_i_vld       , //Wire     * my_data_bd2_i.vld
    input  logic         [7:0]      my_data_bd2_i_data_i    , //Wire     * my_data_bd2_i.data.i
    input  logic         [7:0]      my_data_bd2_i_data_q      //Wire     * my_data_bd2_i.data.q
);

logic        [7:0]           wire_data               ; // Wire     * wire_data
logic        [7:0]           reg_data                ; // Reg      * reg_data
logic        [7:0]           reg_init_data           ; // RegInit  * reg_init_data
logic                        wire_bundle1_vld        ; // Wire     * wire_bundle1.vld
logic        [7:0]           wire_bundle1_data_i     ; // Wire     * wire_bundle1.data.i
logic        [7:0]           wire_bundle1_data_q     ; // Wire     * wire_bundle1.data.q
logic                        wire_bundle2_vld        ; // Wire     * wire_bundle2.vld
logic        [7:0]           wire_bundle2_data_i     ; // Wire     * wire_bundle2.data.i
logic        [7:0]           wire_bundle2_data_q     ; // Wire     * wire_bundle2.data.q
logic                        wire_bundle3_vld        ; // Wire     * wire_bundle3.vld
logic        [7:0]           wire_bundle3_data_i     ; // Wire     * wire_bundle3.data.i
logic        [7:0]           wire_bundle3_data_q     ; // Wire     * wire_bundle3.data.q
logic                        reg_bundle1_vld         ; // Reg      * reg_bundle1.vld
logic        [7:0]           reg_bundle1_data_i      ; // Reg      * reg_bundle1.data.i
logic        [7:0]           reg_bundle1_data_q      ; // Reg      * reg_bundle1.data.q
logic                        reg_init_bundle1_vld    ; // RegInit  * reg_init_bundle1.vld
logic        [7:0]           reg_init_bundle1_data_i ; // RegInit  * reg_init_bundle1.data.i
logic        [7:0]           reg_init_bundle1_data_q ; // RegInit  * reg_init_bundle1.data.q

always_comb begin
    wire_data = data1_i;
    if (sel) begin
        wire_data = data2_i;
    end
    else begin
        wire_data = data3_i;
    end
end
always_ff @(posedge clock ) begin
    if (sel) begin
        reg_data <= data2_i;
    end
    else if (sel2) begin
        reg_data <= data3_i;
    end
    else begin
        reg_data <= data1_i;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_data <= '0;
    end
    else if (sel) begin
        reg_init_data <= data2_i;
    end
    else begin
        reg_init_data <= data3_i;
    end
end
always_comb begin
    wire_bundle1_vld = '0;
    if (sel) begin
        wire_bundle1_vld = my_data_bd1_i_vld;
    end
    else if (sel2) begin
        wire_bundle1_vld = my_data_bd2_i_vld;
    end
end
assign wire_bundle1_data_i = my_data_i_i;
assign wire_bundle1_data_q = my_data_i_q;
always_comb begin
    wire_bundle2_vld = '0;
    wire_bundle2_data_i = '0;
    wire_bundle2_data_q = '0;
    if (sel) begin
        wire_bundle2_vld = my_data_bd1_i_vld;
        wire_bundle2_data_i = my_data_bd1_i_data_i;
        wire_bundle2_data_q = my_data_bd1_i_data_q;
    end
    else if (sel2) begin
        wire_bundle2_vld = my_data_bd2_i_vld;
        wire_bundle2_data_i = my_data_bd2_i_data_i;
        wire_bundle2_data_q = my_data_bd2_i_data_q;
    end
end
always_comb begin
    if (sel) begin
        wire_bundle3_vld = my_data_bd1_i_vld;
        wire_bundle3_data_i = my_data_bd1_i_data_i;
        wire_bundle3_data_q = my_data_bd1_i_data_q;
    end
    else if (sel2) begin
        wire_bundle3_vld = my_data_bd2_i_vld;
        wire_bundle3_data_i = my_data_bd2_i_data_i;
        wire_bundle3_data_q = my_data_bd2_i_data_q;
    end
end
always_ff @(posedge clock ) begin
    if (sel) begin
        reg_bundle1_vld <= my_data_bd1_i_vld;
    end
    else if (sel2) begin
        reg_bundle1_vld <= my_data_bd2_i_vld;
    end
    else begin
        reg_bundle1_vld <= '0;
    end
end
always_ff @(posedge clock ) begin
    reg_bundle1_data_i <= my_data_i_i;
    reg_bundle1_data_q <= my_data_i_q;
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_bundle1_vld <= '0;
    end
    else if (sel) begin
        reg_init_bundle1_vld <= my_data_bd1_i_vld;
    end
    else if (sel2) begin
        reg_init_bundle1_vld <= my_data_bd2_i_vld;
    end
    else begin
        reg_init_bundle1_vld <= '0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_bundle1_data_i <= '0;
        reg_init_bundle1_data_q <= '0;
    end
    else begin
        reg_init_bundle1_data_i <= my_data_i_i;
        reg_init_bundle1_data_q <= my_data_i_q;
    end
end


endmodule
// -- Module [AssignModule] End -- //
"""

class AssignData(Container):
    def __init__(self):
        self.i = logic(8)
        self.q = logic(8)


class AssignContainer(Container):
    def __init__(self):
        self.vld = logic(1)
        self.data = AssignData()


class AssignModule(Module):
    def __init__(self):
        self.sel = Input(1)
        self.sel2 = Input(1)
        self.data1_i = Input(8)
        self.data2_i = Input(8)
        self.data3_i = Input(8)
        self.my_data_i = AssignData().as_input()
        self.my_data_bd1_i = AssignContainer().as_input()
        self.my_data_bd2_i = AssignContainer().as_input()

        self.wire_data = Wire(8)
        self.reg_data = Reg(8)
        self.reg_init_data = RegInit(8)
        self.wire_bundle1 = AssignContainer()
        self.wire_bundle2 = AssignContainer()
        self.wire_bundle3 = AssignContainer()
        self.reg_bundle1 = AssignContainer().as_reg()
        self.reg_init_bundle1 = AssignContainer().as_reg_init()

        self.wire_data @= If(self.sel)(self.data2_i).Else(self.data3_i)
        self.wire_data @= self.data1_i

        self.reg_data @= If(self.sel)(self.data2_i).Elif(self.sel2)(
            self.data3_i
        )
        self.reg_data @= self.data1_i

        self.reg_init_data @= If(self.sel)(self.data2_i).Else(  # error
            self.data3_i
        )
        self.reg_init_data @= self.data1_i

        # 容器成员单独赋值
        self.wire_bundle1 @= ZERO
        self.wire_bundle1 @= If(self.sel)(self.my_data_bd1_i).Elif(self.sel2)(
            self.my_data_bd2_i
        )

        self.wire_bundle1.data @= self.my_data_i

        # 容器成员单独赋值后，容器整体赋值
        self.wire_bundle2.data @= self.my_data_i
        self.wire_bundle2 @= ZERO
        self.wire_bundle2 @= If(self.sel)(self.my_data_bd1_i).Elif(self.sel2)(
            self.my_data_bd2_i
        )

        # 容器成员单独赋值后，容器整体赋值
        self.wire_bundle3.data @= self.my_data_i
        self.wire_bundle3 @= If(self.sel)(self.my_data_bd1_i).Elif(self.sel2)(
            self.my_data_bd2_i
        )

        self.reg_bundle1 @= ZERO
        self.reg_bundle1 @= If(self.sel)(self.my_data_bd1_i).Elif(self.sel2)(
            self.my_data_bd2_i
        )
        self.reg_bundle1.data @= self.my_data_i

        self.reg_init_bundle1 @= ZERO
        self.reg_init_bundle1 @= If(self.sel)(self.my_data_bd1_i).Elif(
            self.sel2
        )(self.my_data_bd2_i)
        self.reg_init_bundle1.data @= self.my_data_i

dut = AssignModule()

data = [
    (deepcopy(dut),"sv",verilog_string,sverilog_string),
    (deepcopy(dut),"v",verilog_string,sverilog_string),
]

@pytest.mark.parametrize("top_cmp_fixt", data, indirect=True)
def test_assignment(top_cmp_fixt):
    cmp_result = top_cmp_fixt
    assert cmp_result == True


def test_sverilog():
    assert get_sverilog(deepcopy(dut)) == sverilog_string

def test_verilog():
    assert get_verilog(deepcopy(dut)) == verilog_string

if __name__ == "__main__":
    # top = Top().rtl_gen(AssignModule(), rtl_type="v")
    print(get_verilog(AssignModule()))
    print(get_sverilog(AssignModule()))
