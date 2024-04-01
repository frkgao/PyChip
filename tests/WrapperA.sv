module WrapperA(
    input  logic                    a_cr_clk,
    input  logic                    a_cr_rst_n
);

logic                        _AUTO_CONNECT_A_B_a;
logic                        _AUTO_CONNECT_A_B_b;
logic        [1:0]           _AUTO_CONNECT_A_B_c;

ModuleA u_a(
    .clock                    (a_cr_clk),
    .reset_n                  (a_cr_rst_n),
    .a_b_a                    (_AUTO_CONNECT_A_B_a),
    .a_b_b                    (_AUTO_CONNECT_A_B_b),
    .a_b_c                    (_AUTO_CONNECT_A_B_c)
);

ModuleB u_b(
    .a_b_a                    (_AUTO_CONNECT_A_B_a),
    .a_b_b                    (_AUTO_CONNECT_A_B_b),
    .a_b_c                    (_AUTO_CONNECT_A_B_c)
);



endmodule
//End WrapperA
