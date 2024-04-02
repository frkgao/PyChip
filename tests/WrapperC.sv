module WrapperC(
    input  logic                    a_cr_clk,
    input  logic                    a_cr_rst_n
);

logic                        _AUTO_CONNECT_A_B_0_a;
logic                        _AUTO_CONNECT_A_B_0_b;
logic        [1:0]           _AUTO_CONNECT_A_B_0_c;

ModuleA u_a(
    .clock                    (a_cr_clk),
    .reset_n                  (a_cr_rst_n),
    .a_b_a                    (_AUTO_CONNECT_A_B_0_a),
    .a_b_b                    (_AUTO_CONNECT_A_B_0_b),
    .a_b_c                    (_AUTO_CONNECT_A_B_0_c)
);

WrapperB w_b(
    .A_B_0_a                  (_AUTO_CONNECT_A_B_0_a),
    .A_B_0_b                  (_AUTO_CONNECT_A_B_0_b),
    .A_B_0_c                  (_AUTO_CONNECT_A_B_0_c)
);



endmodule
//End WrapperC
