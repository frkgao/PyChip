module A(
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
//================= End Module [A] =================//
