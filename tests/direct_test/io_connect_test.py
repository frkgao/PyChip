"""测试模块连接是否正常，部分符合条件的信号可以不在顶层声明
"""

from copy import deepcopy

import pytest
from pychip import *
from ..utils.test_top_cmp import top_cmp_fixt,get_top

class Complex(Container):
    def __init__(self,width:int):
        self.real = logic(width)
        self.imag = logic(width)


class SubModule(Module):
    def __init__(self):
        self.data_vld_i = Input(1)
        self.data_a_i   = Input(2)
        self.data_b_i   = Input(3)
        self.data_c_i   = Input(4)
        self.data_d_i   = Input(2)
        self.data_a_o   = Output(2)
        self.data_b_o   = Output(2).as_reg_init()
        self.data_c_o   = Output(3).as_reg()
        self.data_d_o   = Output(3)
        self.data_e_o   = Output(3)
        self.data_f_o   = Output(3).as_reg_init()
        self.data_g_o   = Output(3)
        self.data_h_o   = Output(3)
        self.data_i_o   = Output(3).as_reg_init()
        self.data_j_o   = Output(3)
        self.complex_a_i = Complex(8).as_input()
        self.complex_b_i = Complex(8).as_input()
        self.complex_c_i = Complex(8).as_input()
        self.complex_a_o = Complex(8).as_output().as_reg()
        self.complex_b_o = Complex(8).as_output().as_reg_init()
        self.complex_c_o = Complex(8).as_output()
        self.complex_d_o = Complex(8).as_output().as_reg()
        self.complex_e_o = Complex(8).as_output()
        self.complex_f_o = Complex(8).as_output()
        # self.complex_g_o = Complex(8).as_output()

        self.data_a_o     @= UNKNOWN
        self.data_b_o     @= ZERO
        self.data_c_o     @= If(self.data_vld_i)(self.data_a_i)
        self.data_d_o     @= ZERO
        self.data_e_o     @= ZERO
        self.data_f_o     @= ZERO
        self.data_g_o     @= ZERO
        self.data_h_o     @= ZERO
        self.data_i_o     @= ZERO
        self.data_j_o     @= ZERO
        self.complex_a_o  @= ZERO
        self.complex_b_o  @= ZERO
        self.complex_c_o  @= ZERO
        self.complex_d_o  @= ZERO
        self.complex_e_o  @= ZERO
        self.complex_f_o  @= ZERO
        # self.complex_g_o @= ZERO

class IOAssignModule(Module):

    def __init__(self):
        self.data_vld_i = Input(1)
        self.sel_i = Input(1)
        self.data_a_i = Input(2)
        self.data_b_i = Input(2)
        self.complex_i = Complex(8).as_input()
        self.complex_a_o = Complex(8).as_output().as_reg_init()
        self.complex_b_o = Complex(8).as_output()
        self.complex_c_o = Complex(8).as_output()
        self.complex_d_o = Complex(8).as_output()

        self.complex_a = Complex(8)
        self.complex_b = Complex(8)
        self.data_a_o = Output(2).as_reg()
        self.data_b_o = Output(2)

        self.data_a = Reg(2)
        self.data_b = RegInit()


        self.u_a = SubModule()
        # 输入测试
        # 直接连接某个信号
        self.u_a.data_vld_i @= self.data_vld_i
        # 直接连接数字
        self.u_a.data_a_i @= Bin(1)
        # 连接运算结果
        self.u_a.data_b_i @= self.data_a_i + self.data_b_i
        # 控制语句
        self.u_a.data_c_i @= If(self.sel_i)(
                                self.data_a
                            ).Else(
                                self.data_b
                            )
        # 连接运算结果和控制语句
        self.u_a.data_d_i @= self.data_a_i
        self.u_a.data_d_i @= If(self.sel_i)(
                                self.data_a
                            ).Else(
                                self.complex_i.real[1:0]
                            )
        # 输出测试
        # 子模块输出直接连接一个寄存器信号，且该信号只有一个驱动
        self.data_a @= self.u_a.data_a_o
        # 子模块输出直接连接一个寄存器信号，该信号有branch和直接赋值
        self.data_b @= self.u_a.data_b_o
        self.data_b @= If(self.sel_i)(
                        self.data_a
                    )
        # 子模块输出直接连接某个信号，该信号只有branch
        self.data_c =Wire(3)
        self.data_c @= If(self.sel_i)(
                            self.data_b
                        ).Else(
                            self.u_a.data_c_o
                        )
        # 子模块输出驱动多个信号
        self.data_d = Wire()
        self.data_e = RegInit()
        self.data_d @= self.u_a.data_d_o
        self.data_e @= self.u_a.data_d_o

        # 子模块输出驱动一个线网信号
        self.data_f = Wire()
        self.data_f @= self.u_a.data_e_o # ERROR

        # 子模块输出驱动多个信号，其中有直接赋值，也有branch
        self.data_g = Reg()
        self.data_h = Wire()
        self.data_g @= self.u_a.data_f_o
        self.data_g @= If(self.sel_i)(
                            self.data_c
                        )
        self.data_h @= self.u_a.data_f_o

        # 子模块的输出连接到本模块的输出，且本模块的输出为寄存器
        self.data_a_o @= self.u_a.data_g_o
        # 子模块的输出连接到本模块的线网输出
        self.data_b_o @= self.u_a.data_h_o
        # 子模块的输出连接到本模块的输出，且本模块代输出驱动有branch
        self.data_c_o = Output()
        self.data_c_o @= If(self.sel_i)(
                            self.u_a.data_i_o
                        )
        # 子模块的输出连接到本模块的输出，且本模块代输出驱动有branch和assign
        self.data_d_o = Output()
        self.data_d_o @= self.u_a.data_j_o
        self.data_d_o @= If(self.sel_i)(
                            self.data_a
                        ).Else(self.data_b)

        # 容器测试
        # 子模块的输入容器直接连接模块的输入
        self.u_a.complex_a_i @= self.complex_i
        # 子模块的输入容器只存在branch
        self.u_a.complex_b_i @= If(self.sel_i)(
                                    self.complex_i
                                ).Else(
                                    self.complex_a
                                )

        # 子模块的输入容器存在branch和赋值
        self.u_a.complex_c_i @= self.complex_i
        self.u_a.complex_c_i @= If(self.sel_i)(
                                    self.complex_a
                                ).Else(
                                    self.complex_b
                                )

        # 容器输出测试
        # 子模块的容器输出连接到本模块的信号 # ERROR
        self.complex_a @= self.u_a.complex_a_o
        # 子模块的容器输出连接到本模块的信号的Branch
        self.complex_b @= If(self.sel_i)(
                                self.complex_i
                            ).Else(
                                self.u_a.complex_b_o
                            )

        # 子模块的容器输出连接到本模块的信号上，且本模块存在赋值
        self.complex_c = Complex(8)
        self.complex_c @= self.u_a.complex_c_o
        self.complex_c @= If(self.sel_i)(
                            self.complex_a
                        ).Else(
                            self.complex_b
                        )

        # 子模块的容器输出连接到本模块的输出信号上
        # 且本模块的输出为寄存器类型
        self.complex_a_o @= self.u_a.complex_d_o
        # 子模块的容器输出连接到本模块的输出信号上
        # 且本模块的输出信号存在branch
        self.complex_b_o @= self.u_a.complex_e_o
        self.complex_b_o @= If(self.sel_i)(
                                self.complex_i
                            ).Else(
                                self.complex_a
                            )

        # 子模块的容器输出连接到本模块的输出信号上
        self.complex_c_o @= self.u_a.complex_f_o # Error

        # 子模块的容器输出连接到本模块的输出信号上
        # 其中一部分被branch覆盖
        self.complex_d_o @= self.u_a.complex_f_o
        self.complex_d_o.imag @= If(self.sel_i)(
                                    self.u_a.complex_c_o.imag
                                ).Else(UNKNOWN)


verilog_string = r"""// target_file::SubModule.v
module SubModule(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire                    data_vld_i              , //Wire     * data_vld_i
    input  wire         [1:0]      data_a_i                , //Wire     * data_a_i
    input  wire         [2:0]      data_b_i                , //Wire     * data_b_i
    input  reg          [3:0]      data_c_i                , //Wire     * data_c_i
    input  reg          [1:0]      data_d_i                , //Wire     * data_d_i
    output wire         [1:0]      data_a_o                , //Wire     * data_a_o
    output reg          [1:0]      data_b_o                , //RegInit  * data_b_o
    output reg          [2:0]      data_c_o                , //Reg      * data_c_o
    output wire         [2:0]      data_d_o                , //Wire     * data_d_o
    output wire         [2:0]      data_e_o                , //Wire     * data_e_o
    output reg          [2:0]      data_f_o                , //RegInit  * data_f_o
    output wire         [2:0]      data_g_o                , //Wire     * data_g_o
    output wire         [2:0]      data_h_o                , //Wire     * data_h_o
    output reg          [2:0]      data_i_o                , //RegInit  * data_i_o
    output wire         [2:0]      data_j_o                , //Wire     * data_j_o
    input  wire         [7:0]      complex_a_i_real        , //Wire     * complex_a_i.real
    input  wire         [7:0]      complex_a_i_imag        , //Wire     * complex_a_i.imag
    input  reg          [7:0]      complex_b_i_real        , //Wire     * complex_b_i.real
    input  reg          [7:0]      complex_b_i_imag        , //Wire     * complex_b_i.imag
    input  reg          [7:0]      complex_c_i_real        , //Wire     * complex_c_i.real
    input  reg          [7:0]      complex_c_i_imag        , //Wire     * complex_c_i.imag
    output reg          [7:0]      complex_a_o_real        , //Reg      * complex_a_o.real
    output reg          [7:0]      complex_a_o_imag        , //Reg      * complex_a_o.imag
    output reg          [7:0]      complex_b_o_real        , //RegInit  * complex_b_o.real
    output reg          [7:0]      complex_b_o_imag        , //RegInit  * complex_b_o.imag
    output wire         [7:0]      complex_c_o_real        , //Wire     * complex_c_o.real
    output wire         [7:0]      complex_c_o_imag        , //Wire     * complex_c_o.imag
    output reg          [7:0]      complex_d_o_real        , //Reg      * complex_d_o.real
    output reg          [7:0]      complex_d_o_imag        , //Reg      * complex_d_o.imag
    output wire         [7:0]      complex_e_o_real        , //Wire     * complex_e_o.real
    output wire         [7:0]      complex_e_o_imag        , //Wire     * complex_e_o.imag
    output wire         [7:0]      complex_f_o_real        , //Wire     * complex_f_o.real
    output wire         [7:0]      complex_f_o_imag          //Wire     * complex_f_o.imag
);


assign data_a_o = 2'bx;
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_b_o <= 2'b0;
    end
    else begin
        data_b_o <= 2'b0;
    end
end
always @(posedge clock ) begin
    if (data_vld_i) begin
        data_c_o <= data_a_i;
    end
end
assign data_d_o = 3'b0;
assign data_e_o = 3'b0;
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_f_o <= 3'b0;
    end
    else begin
        data_f_o <= 3'b0;
    end
end
assign data_g_o = 3'b0;
assign data_h_o = 3'b0;
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_i_o <= 3'b0;
    end
    else begin
        data_i_o <= 3'b0;
    end
end
assign data_j_o = 3'b0;
always @(posedge clock ) begin
    complex_a_o_real <= 8'b0;
    complex_a_o_imag <= 8'b0;
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        complex_b_o_real <= 8'b0;
        complex_b_o_imag <= 8'b0;
    end
    else begin
        complex_b_o_real <= 8'b0;
        complex_b_o_imag <= 8'b0;
    end
end
assign complex_c_o_real = 8'b0;
assign complex_c_o_imag = 8'b0;
always @(posedge clock ) begin
    complex_d_o_real <= 8'b0;
    complex_d_o_imag <= 8'b0;
end
assign complex_e_o_real = 8'b0;
assign complex_e_o_imag = 8'b0;
assign complex_f_o_real = 8'b0;
assign complex_f_o_imag = 8'b0;


endmodule
// -- Module [SubModule] End -- //
// target_file::IOAssignModule.v
module IOAssignModule(
    input  wire                    clock                   , //Wire     * clock
    input  wire                    reset_n                 , //Wire     * reset_n
    input  wire                    data_vld_i              , //Wire     * data_vld_i
    input  wire                    sel_i                   , //Wire     * sel_i
    input  wire         [1:0]      data_a_i                , //Wire     * data_a_i
    input  wire         [1:0]      data_b_i                , //Wire     * data_b_i
    input  wire         [7:0]      complex_i_real          , //Wire     * complex_i.real
    input  wire         [7:0]      complex_i_imag          , //Wire     * complex_i.imag
    output reg          [7:0]      complex_a_o_real        , //RegInit  * complex_a_o.real
    output reg          [7:0]      complex_a_o_imag        , //RegInit  * complex_a_o.imag
    output reg          [7:0]      complex_b_o_real        , //Wire     * complex_b_o.real
    output reg          [7:0]      complex_b_o_imag        , //Wire     * complex_b_o.imag
    output wire         [7:0]      complex_c_o_real        , //Wire     * complex_c_o.real
    output wire         [7:0]      complex_c_o_imag        , //Wire     * complex_c_o.imag
    output wire         [7:0]      complex_d_o_real        , //Wire     * complex_d_o.real
    output reg          [7:0]      complex_d_o_imag        , //Wire     * complex_d_o.imag
    output reg          [1:0]      data_a_o                , //Reg      * data_a_o
    output wire         [1:0]      data_b_o                , //Wire     * data_b_o
    output reg          [2:0]      data_c_o                , //Wire     * data_c_o
    output reg          [2:0]      data_d_o                  //Wire     * data_d_o
);

wire        [7:0]           complex_a_real          ; // Wire     * complex_a.real
wire        [7:0]           complex_a_imag          ; // Wire     * complex_a.imag
reg         [7:0]           complex_b_real          ; // Wire     * complex_b.real
reg         [7:0]           complex_b_imag          ; // Wire     * complex_b.imag
reg         [1:0]           data_a                  ; // Reg      * data_a
reg         [1:0]           data_b                  ; // RegInit  * data_b
reg         [2:0]           data_c                  ; // Wire     * data_c
wire        [2:0]           data_d                  ; // Wire     * data_d
reg         [2:0]           data_e                  ; // RegInit  * data_e
wire        [2:0]           data_f                  ; // Wire     * data_f
reg         [2:0]           data_g                  ; // Reg      * data_g
wire        [2:0]           data_h                  ; // Wire     * data_h
reg         [7:0]           complex_c_real          ; // Wire     * complex_c.real
reg         [7:0]           complex_c_imag          ; // Wire     * complex_c.imag
wire        [2:0]           u_a_data_b_i            ; // Wire     * data_b_i
reg         [3:0]           u_a_data_c_i            ; // Wire     * data_c_i
reg         [1:0]           u_a_data_d_i            ; // Wire     * data_d_i
wire        [1:0]           u_a_data_a_o            ; // Wire     * data_a_o
reg         [1:0]           u_a_data_b_o            ; // RegInit  * data_b_o
reg         [2:0]           u_a_data_c_o            ; // Reg      * data_c_o
wire        [2:0]           u_a_data_d_o            ; // Wire     * data_d_o
wire        [2:0]           u_a_data_e_o            ; // Wire     * data_e_o
reg         [2:0]           u_a_data_f_o            ; // RegInit  * data_f_o
wire        [2:0]           u_a_data_g_o            ; // Wire     * data_g_o
wire        [2:0]           u_a_data_h_o            ; // Wire     * data_h_o
reg         [2:0]           u_a_data_i_o            ; // RegInit  * data_i_o
wire        [2:0]           u_a_data_j_o            ; // Wire     * data_j_o
reg         [7:0]           u_a_complex_b_i_real    ; // Wire     * complex_b_i.real
reg         [7:0]           u_a_complex_b_i_imag    ; // Wire     * complex_b_i.imag
reg         [7:0]           u_a_complex_c_i_real    ; // Wire     * complex_c_i.real
reg         [7:0]           u_a_complex_c_i_imag    ; // Wire     * complex_c_i.imag
reg         [7:0]           u_a_complex_a_o_real    ; // Reg      * complex_a_o.real
reg         [7:0]           u_a_complex_a_o_imag    ; // Reg      * complex_a_o.imag
reg         [7:0]           u_a_complex_b_o_real    ; // RegInit  * complex_b_o.real
reg         [7:0]           u_a_complex_b_o_imag    ; // RegInit  * complex_b_o.imag
wire        [7:0]           u_a_complex_c_o_real    ; // Wire     * complex_c_o.real
wire        [7:0]           u_a_complex_c_o_imag    ; // Wire     * complex_c_o.imag
reg         [7:0]           u_a_complex_d_o_real    ; // Reg      * complex_d_o.real
reg         [7:0]           u_a_complex_d_o_imag    ; // Reg      * complex_d_o.imag
wire        [7:0]           u_a_complex_e_o_real    ; // Wire     * complex_e_o.real
wire        [7:0]           u_a_complex_e_o_imag    ; // Wire     * complex_e_o.imag
wire        [7:0]           u_a_complex_f_o_real    ; // Wire     * complex_f_o.real
wire        [7:0]           u_a_complex_f_o_imag    ; // Wire     * complex_f_o.imag

assign complex_a_real = u_a_complex_a_o_real;
assign complex_a_imag = u_a_complex_a_o_imag;
always @(*) begin
    if (sel_i) begin
        complex_b_real = complex_i_real;
        complex_b_imag = complex_i_imag;
    end
    else begin
        complex_b_real = u_a_complex_b_o_real;
        complex_b_imag = u_a_complex_b_o_imag;
    end
end
always @(posedge clock ) begin
    data_a <= u_a_data_a_o;
end
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_b <= 2'b0;
    end
    else if (sel_i) begin
        data_b <= data_a;
    end
    else begin
        data_b <= u_a_data_b_o;
    end
end
always @(*) begin
    if (sel_i) begin
        data_c = data_b;
    end
    else begin
        data_c = u_a_data_c_o;
    end
end
assign data_d = u_a_data_d_o;
always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_e <= 3'b0;
    end
    else begin
        data_e <= u_a_data_d_o;
    end
end
assign data_f = u_a_data_e_o;
always @(posedge clock ) begin
    if (sel_i) begin
        data_g <= data_c;
    end
    else begin
        data_g <= u_a_data_f_o;
    end
end
assign data_h = u_a_data_f_o;
always @(*) begin
    complex_c_real = u_a_complex_c_o_real;
    complex_c_imag = u_a_complex_c_o_imag;
    if (sel_i) begin
        complex_c_real = complex_a_real;
        complex_c_imag = complex_a_imag;
    end
    else begin
        complex_c_real = complex_b_real;
        complex_c_imag = complex_b_imag;
    end
end
assign u_a_data_b_i = data_a_i + data_b_i;
always @(*) begin
    if (sel_i) begin
        u_a_data_c_i = data_a;
    end
    else begin
        u_a_data_c_i = data_b;
    end
end
always @(*) begin
    u_a_data_d_i = data_a_i;
    if (sel_i) begin
        u_a_data_d_i = data_a;
    end
    else begin
        u_a_data_d_i = complex_i_real[1:0];
    end
end
always @(*) begin
    if (sel_i) begin
        u_a_complex_b_i_real = complex_i_real;
        u_a_complex_b_i_imag = complex_i_imag;
    end
    else begin
        u_a_complex_b_i_real = complex_a_real;
        u_a_complex_b_i_imag = complex_a_imag;
    end
end
always @(*) begin
    u_a_complex_c_i_real = complex_i_real;
    u_a_complex_c_i_imag = complex_i_imag;
    if (sel_i) begin
        u_a_complex_c_i_real = complex_a_real;
        u_a_complex_c_i_imag = complex_a_imag;
    end
    else begin
        u_a_complex_c_i_real = complex_b_real;
        u_a_complex_c_i_imag = complex_b_imag;
    end
end
SubModule u_a(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .data_vld_i               (data_vld_i),
    .data_a_i                 (2'b1),
    .data_b_i                 (u_a_data_b_i),
    .data_c_i                 (u_a_data_c_i),
    .data_d_i                 (u_a_data_d_i),
    .data_a_o                 (u_a_data_a_o),
    .data_b_o                 (u_a_data_b_o),
    .data_c_o                 (u_a_data_c_o),
    .data_d_o                 (u_a_data_d_o),
    .data_e_o                 (u_a_data_e_o),
    .data_f_o                 (u_a_data_f_o),
    .data_g_o                 (u_a_data_g_o),
    .data_h_o                 (u_a_data_h_o),
    .data_i_o                 (u_a_data_i_o),
    .data_j_o                 (u_a_data_j_o),
    .complex_a_i_real         (complex_i_real),
    .complex_a_i_imag         (complex_i_imag),
    .complex_b_i_real         (u_a_complex_b_i_real),
    .complex_b_i_imag         (u_a_complex_b_i_imag),
    .complex_c_i_real         (u_a_complex_c_i_real),
    .complex_c_i_imag         (u_a_complex_c_i_imag),
    .complex_a_o_real         (u_a_complex_a_o_real),
    .complex_a_o_imag         (u_a_complex_a_o_imag),
    .complex_b_o_real         (u_a_complex_b_o_real),
    .complex_b_o_imag         (u_a_complex_b_o_imag),
    .complex_c_o_real         (u_a_complex_c_o_real),
    .complex_c_o_imag         (u_a_complex_c_o_imag),
    .complex_d_o_real         (u_a_complex_d_o_real),
    .complex_d_o_imag         (u_a_complex_d_o_imag),
    .complex_e_o_real         (u_a_complex_e_o_real),
    .complex_e_o_imag         (u_a_complex_e_o_imag),
    .complex_f_o_real         (u_a_complex_f_o_real),
    .complex_f_o_imag         (u_a_complex_f_o_imag)
);

always @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        complex_a_o_real <= 8'b0;
        complex_a_o_imag <= 8'b0;
    end
    else begin
        complex_a_o_real <= u_a_complex_d_o_real;
        complex_a_o_imag <= u_a_complex_d_o_imag;
    end
end
always @(*) begin
    complex_b_o_real = u_a_complex_e_o_real;
    complex_b_o_imag = u_a_complex_e_o_imag;
    if (sel_i) begin
        complex_b_o_real = complex_i_real;
        complex_b_o_imag = complex_i_imag;
    end
    else begin
        complex_b_o_real = complex_a_real;
        complex_b_o_imag = complex_a_imag;
    end
end
assign complex_c_o_real = u_a_complex_f_o_real;
assign complex_c_o_imag = u_a_complex_f_o_imag;
assign complex_d_o_real = u_a_complex_f_o_real;
always @(*) begin
    if (sel_i) begin
        complex_d_o_imag = u_a_complex_c_o_imag;
    end
    else begin
        complex_d_o_imag = 8'bx;
    end
end
always @(posedge clock ) begin
    data_a_o <= u_a_data_g_o;
end
assign data_b_o = u_a_data_h_o;
always @(*) begin
    if (sel_i) begin
        data_c_o = u_a_data_i_o;
    end
end
always @(*) begin
    data_d_o = u_a_data_j_o;
    if (sel_i) begin
        data_d_o = data_a;
    end
    else begin
        data_d_o = data_b;
    end
end


endmodule
// -- Module [IOAssignModule] End -- //
"""

sverilog_string = r"""// target_file::SubModule.sv
module SubModule(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic                    data_vld_i              , //Wire     * data_vld_i
    input  logic         [1:0]      data_a_i                , //Wire     * data_a_i
    input  logic         [2:0]      data_b_i                , //Wire     * data_b_i
    input  logic         [3:0]      data_c_i                , //Wire     * data_c_i
    input  logic         [1:0]      data_d_i                , //Wire     * data_d_i
    output logic         [1:0]      data_a_o                , //Wire     * data_a_o
    output logic         [1:0]      data_b_o                , //RegInit  * data_b_o
    output logic         [2:0]      data_c_o                , //Reg      * data_c_o
    output logic         [2:0]      data_d_o                , //Wire     * data_d_o
    output logic         [2:0]      data_e_o                , //Wire     * data_e_o
    output logic         [2:0]      data_f_o                , //RegInit  * data_f_o
    output logic         [2:0]      data_g_o                , //Wire     * data_g_o
    output logic         [2:0]      data_h_o                , //Wire     * data_h_o
    output logic         [2:0]      data_i_o                , //RegInit  * data_i_o
    output logic         [2:0]      data_j_o                , //Wire     * data_j_o
    input  logic         [7:0]      complex_a_i_real        , //Wire     * complex_a_i.real
    input  logic         [7:0]      complex_a_i_imag        , //Wire     * complex_a_i.imag
    input  logic         [7:0]      complex_b_i_real        , //Wire     * complex_b_i.real
    input  logic         [7:0]      complex_b_i_imag        , //Wire     * complex_b_i.imag
    input  logic         [7:0]      complex_c_i_real        , //Wire     * complex_c_i.real
    input  logic         [7:0]      complex_c_i_imag        , //Wire     * complex_c_i.imag
    output logic         [7:0]      complex_a_o_real        , //Reg      * complex_a_o.real
    output logic         [7:0]      complex_a_o_imag        , //Reg      * complex_a_o.imag
    output logic         [7:0]      complex_b_o_real        , //RegInit  * complex_b_o.real
    output logic         [7:0]      complex_b_o_imag        , //RegInit  * complex_b_o.imag
    output logic         [7:0]      complex_c_o_real        , //Wire     * complex_c_o.real
    output logic         [7:0]      complex_c_o_imag        , //Wire     * complex_c_o.imag
    output logic         [7:0]      complex_d_o_real        , //Reg      * complex_d_o.real
    output logic         [7:0]      complex_d_o_imag        , //Reg      * complex_d_o.imag
    output logic         [7:0]      complex_e_o_real        , //Wire     * complex_e_o.real
    output logic         [7:0]      complex_e_o_imag        , //Wire     * complex_e_o.imag
    output logic         [7:0]      complex_f_o_real        , //Wire     * complex_f_o.real
    output logic         [7:0]      complex_f_o_imag          //Wire     * complex_f_o.imag
);


assign data_a_o = 'x;
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_b_o <= '0;
    end
    else begin
        data_b_o <= '0;
    end
end
always_ff @(posedge clock ) begin
    if (data_vld_i) begin
        data_c_o <= data_a_i;
    end
end
assign data_d_o = '0;
assign data_e_o = '0;
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_f_o <= '0;
    end
    else begin
        data_f_o <= '0;
    end
end
assign data_g_o = '0;
assign data_h_o = '0;
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_i_o <= '0;
    end
    else begin
        data_i_o <= '0;
    end
end
assign data_j_o = '0;
always_ff @(posedge clock ) begin
    complex_a_o_real <= '0;
    complex_a_o_imag <= '0;
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        complex_b_o_real <= '0;
        complex_b_o_imag <= '0;
    end
    else begin
        complex_b_o_real <= '0;
        complex_b_o_imag <= '0;
    end
end
assign complex_c_o_real = '0;
assign complex_c_o_imag = '0;
always_ff @(posedge clock ) begin
    complex_d_o_real <= '0;
    complex_d_o_imag <= '0;
end
assign complex_e_o_real = '0;
assign complex_e_o_imag = '0;
assign complex_f_o_real = '0;
assign complex_f_o_imag = '0;


endmodule
// -- Module [SubModule] End -- //
// target_file::IOAssignModule.sv
module IOAssignModule(
    input  logic                    clock                   , //Wire     * clock
    input  logic                    reset_n                 , //Wire     * reset_n
    input  logic                    data_vld_i              , //Wire     * data_vld_i
    input  logic                    sel_i                   , //Wire     * sel_i
    input  logic         [1:0]      data_a_i                , //Wire     * data_a_i
    input  logic         [1:0]      data_b_i                , //Wire     * data_b_i
    input  logic         [7:0]      complex_i_real          , //Wire     * complex_i.real
    input  logic         [7:0]      complex_i_imag          , //Wire     * complex_i.imag
    output logic         [7:0]      complex_a_o_real        , //RegInit  * complex_a_o.real
    output logic         [7:0]      complex_a_o_imag        , //RegInit  * complex_a_o.imag
    output logic         [7:0]      complex_b_o_real        , //Wire     * complex_b_o.real
    output logic         [7:0]      complex_b_o_imag        , //Wire     * complex_b_o.imag
    output logic         [7:0]      complex_c_o_real        , //Wire     * complex_c_o.real
    output logic         [7:0]      complex_c_o_imag        , //Wire     * complex_c_o.imag
    output logic         [7:0]      complex_d_o_real        , //Wire     * complex_d_o.real
    output logic         [7:0]      complex_d_o_imag        , //Wire     * complex_d_o.imag
    output logic         [1:0]      data_a_o                , //Reg      * data_a_o
    output logic         [1:0]      data_b_o                , //Wire     * data_b_o
    output logic         [2:0]      data_c_o                , //Wire     * data_c_o
    output logic         [2:0]      data_d_o                  //Wire     * data_d_o
);

logic        [7:0]           complex_a_real          ; // Wire     * complex_a.real
logic        [7:0]           complex_a_imag          ; // Wire     * complex_a.imag
logic        [7:0]           complex_b_real          ; // Wire     * complex_b.real
logic        [7:0]           complex_b_imag          ; // Wire     * complex_b.imag
logic        [1:0]           data_a                  ; // Reg      * data_a
logic        [1:0]           data_b                  ; // RegInit  * data_b
logic        [2:0]           data_c                  ; // Wire     * data_c
logic        [2:0]           data_d                  ; // Wire     * data_d
logic        [2:0]           data_e                  ; // RegInit  * data_e
logic        [2:0]           data_f                  ; // Wire     * data_f
logic        [2:0]           data_g                  ; // Reg      * data_g
logic        [2:0]           data_h                  ; // Wire     * data_h
logic        [7:0]           complex_c_real          ; // Wire     * complex_c.real
logic        [7:0]           complex_c_imag          ; // Wire     * complex_c.imag
logic        [2:0]           u_a_data_b_i            ; // Wire     * data_b_i
logic        [3:0]           u_a_data_c_i            ; // Wire     * data_c_i
logic        [1:0]           u_a_data_d_i            ; // Wire     * data_d_i
logic        [1:0]           u_a_data_a_o            ; // Wire     * data_a_o
logic        [1:0]           u_a_data_b_o            ; // RegInit  * data_b_o
logic        [2:0]           u_a_data_c_o            ; // Reg      * data_c_o
logic        [2:0]           u_a_data_d_o            ; // Wire     * data_d_o
logic        [2:0]           u_a_data_e_o            ; // Wire     * data_e_o
logic        [2:0]           u_a_data_f_o            ; // RegInit  * data_f_o
logic        [2:0]           u_a_data_g_o            ; // Wire     * data_g_o
logic        [2:0]           u_a_data_h_o            ; // Wire     * data_h_o
logic        [2:0]           u_a_data_i_o            ; // RegInit  * data_i_o
logic        [2:0]           u_a_data_j_o            ; // Wire     * data_j_o
logic        [7:0]           u_a_complex_b_i_real    ; // Wire     * complex_b_i.real
logic        [7:0]           u_a_complex_b_i_imag    ; // Wire     * complex_b_i.imag
logic        [7:0]           u_a_complex_c_i_real    ; // Wire     * complex_c_i.real
logic        [7:0]           u_a_complex_c_i_imag    ; // Wire     * complex_c_i.imag
logic        [7:0]           u_a_complex_a_o_real    ; // Reg      * complex_a_o.real
logic        [7:0]           u_a_complex_a_o_imag    ; // Reg      * complex_a_o.imag
logic        [7:0]           u_a_complex_b_o_real    ; // RegInit  * complex_b_o.real
logic        [7:0]           u_a_complex_b_o_imag    ; // RegInit  * complex_b_o.imag
logic        [7:0]           u_a_complex_c_o_real    ; // Wire     * complex_c_o.real
logic        [7:0]           u_a_complex_c_o_imag    ; // Wire     * complex_c_o.imag
logic        [7:0]           u_a_complex_d_o_real    ; // Reg      * complex_d_o.real
logic        [7:0]           u_a_complex_d_o_imag    ; // Reg      * complex_d_o.imag
logic        [7:0]           u_a_complex_e_o_real    ; // Wire     * complex_e_o.real
logic        [7:0]           u_a_complex_e_o_imag    ; // Wire     * complex_e_o.imag
logic        [7:0]           u_a_complex_f_o_real    ; // Wire     * complex_f_o.real
logic        [7:0]           u_a_complex_f_o_imag    ; // Wire     * complex_f_o.imag

assign complex_a_real = u_a_complex_a_o_real;
assign complex_a_imag = u_a_complex_a_o_imag;
always_comb begin
    if (sel_i) begin
        complex_b_real = complex_i_real;
        complex_b_imag = complex_i_imag;
    end
    else begin
        complex_b_real = u_a_complex_b_o_real;
        complex_b_imag = u_a_complex_b_o_imag;
    end
end
always_ff @(posedge clock ) begin
    data_a <= u_a_data_a_o;
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_b <= '0;
    end
    else if (sel_i) begin
        data_b <= data_a;
    end
    else begin
        data_b <= u_a_data_b_o;
    end
end
always_comb begin
    if (sel_i) begin
        data_c = data_b;
    end
    else begin
        data_c = u_a_data_c_o;
    end
end
assign data_d = u_a_data_d_o;
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        data_e <= '0;
    end
    else begin
        data_e <= u_a_data_d_o;
    end
end
assign data_f = u_a_data_e_o;
always_ff @(posedge clock ) begin
    if (sel_i) begin
        data_g <= data_c;
    end
    else begin
        data_g <= u_a_data_f_o;
    end
end
assign data_h = u_a_data_f_o;
always_comb begin
    complex_c_real = u_a_complex_c_o_real;
    complex_c_imag = u_a_complex_c_o_imag;
    if (sel_i) begin
        complex_c_real = complex_a_real;
        complex_c_imag = complex_a_imag;
    end
    else begin
        complex_c_real = complex_b_real;
        complex_c_imag = complex_b_imag;
    end
end
assign u_a_data_b_i = data_a_i + data_b_i;
always_comb begin
    if (sel_i) begin
        u_a_data_c_i = data_a;
    end
    else begin
        u_a_data_c_i = data_b;
    end
end
always_comb begin
    u_a_data_d_i = data_a_i;
    if (sel_i) begin
        u_a_data_d_i = data_a;
    end
    else begin
        u_a_data_d_i = complex_i_real[1:0];
    end
end
always_comb begin
    if (sel_i) begin
        u_a_complex_b_i_real = complex_i_real;
        u_a_complex_b_i_imag = complex_i_imag;
    end
    else begin
        u_a_complex_b_i_real = complex_a_real;
        u_a_complex_b_i_imag = complex_a_imag;
    end
end
always_comb begin
    u_a_complex_c_i_real = complex_i_real;
    u_a_complex_c_i_imag = complex_i_imag;
    if (sel_i) begin
        u_a_complex_c_i_real = complex_a_real;
        u_a_complex_c_i_imag = complex_a_imag;
    end
    else begin
        u_a_complex_c_i_real = complex_b_real;
        u_a_complex_c_i_imag = complex_b_imag;
    end
end
SubModule u_a(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .data_vld_i               (data_vld_i),
    .data_a_i                 (2'b1),
    .data_b_i                 (u_a_data_b_i),
    .data_c_i                 (u_a_data_c_i),
    .data_d_i                 (u_a_data_d_i),
    .data_a_o                 (u_a_data_a_o),
    .data_b_o                 (u_a_data_b_o),
    .data_c_o                 (u_a_data_c_o),
    .data_d_o                 (u_a_data_d_o),
    .data_e_o                 (u_a_data_e_o),
    .data_f_o                 (u_a_data_f_o),
    .data_g_o                 (u_a_data_g_o),
    .data_h_o                 (u_a_data_h_o),
    .data_i_o                 (u_a_data_i_o),
    .data_j_o                 (u_a_data_j_o),
    .complex_a_i_real         (complex_i_real),
    .complex_a_i_imag         (complex_i_imag),
    .complex_b_i_real         (u_a_complex_b_i_real),
    .complex_b_i_imag         (u_a_complex_b_i_imag),
    .complex_c_i_real         (u_a_complex_c_i_real),
    .complex_c_i_imag         (u_a_complex_c_i_imag),
    .complex_a_o_real         (u_a_complex_a_o_real),
    .complex_a_o_imag         (u_a_complex_a_o_imag),
    .complex_b_o_real         (u_a_complex_b_o_real),
    .complex_b_o_imag         (u_a_complex_b_o_imag),
    .complex_c_o_real         (u_a_complex_c_o_real),
    .complex_c_o_imag         (u_a_complex_c_o_imag),
    .complex_d_o_real         (u_a_complex_d_o_real),
    .complex_d_o_imag         (u_a_complex_d_o_imag),
    .complex_e_o_real         (u_a_complex_e_o_real),
    .complex_e_o_imag         (u_a_complex_e_o_imag),
    .complex_f_o_real         (u_a_complex_f_o_real),
    .complex_f_o_imag         (u_a_complex_f_o_imag)
);

always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        complex_a_o_real <= '0;
        complex_a_o_imag <= '0;
    end
    else begin
        complex_a_o_real <= u_a_complex_d_o_real;
        complex_a_o_imag <= u_a_complex_d_o_imag;
    end
end
always_comb begin
    complex_b_o_real = u_a_complex_e_o_real;
    complex_b_o_imag = u_a_complex_e_o_imag;
    if (sel_i) begin
        complex_b_o_real = complex_i_real;
        complex_b_o_imag = complex_i_imag;
    end
    else begin
        complex_b_o_real = complex_a_real;
        complex_b_o_imag = complex_a_imag;
    end
end
assign complex_c_o_real = u_a_complex_f_o_real;
assign complex_c_o_imag = u_a_complex_f_o_imag;
assign complex_d_o_real = u_a_complex_f_o_real;
always_comb begin
    if (sel_i) begin
        complex_d_o_imag = u_a_complex_c_o_imag;
    end
    else begin
        complex_d_o_imag = 'x;
    end
end
always_ff @(posedge clock ) begin
    data_a_o <= u_a_data_g_o;
end
assign data_b_o = u_a_data_h_o;
always_comb begin
    if (sel_i) begin
        data_c_o = u_a_data_i_o;
    end
end
always_comb begin
    data_d_o = u_a_data_j_o;
    if (sel_i) begin
        data_d_o = data_a;
    end
    else begin
        data_d_o = data_b;
    end
end


endmodule
// -- Module [IOAssignModule] End -- //
"""


dut = IOAssignModule()

data = [
    (deepcopy(dut),"sv",verilog_string,sverilog_string),
    (deepcopy(dut),"v",verilog_string,sverilog_string),
]

@pytest.mark.parametrize("top_cmp_fixt", data, indirect=True)
def test_smoke(top_cmp_fixt):
    # 无法通过pytest的传参机制，将不同的ALU实例传到fixture中，可能涉及到某种cache的操作
    # 后续可以尝试通过某种机制解掉这些cache
    cmp_result = top_cmp_fixt
    assert cmp_result == True


def test_sverilog():
    assert get_sverilog(deepcopy(dut)) == sverilog_string

def test_verilog():
    assert get_verilog(deepcopy(dut)) == verilog_string

if __name__ == "__main__":
    top = Top().rtl_gen(dut)
    # print(get_verilog(dut))
    # print(get_sverilog(dut))