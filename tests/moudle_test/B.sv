module B(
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
A u_a(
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
//================= End Module [B] =================//
