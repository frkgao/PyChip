module WrapperA(
    input  logic                    a_cr_clk,
    input  logic                    a_cr_rst_n
);

logic                        _AUTO_CONNECT_u_a_a_b_WITH_u_b_a_b_a;
logic                        _AUTO_CONNECT_u_a_a_b_WITH_u_b_a_b_b;
logic        [1:0]           _AUTO_CONNECT_u_a_a_b_WITH_u_b_a_b_c;

ModuleA u_a(
    .a_b_a                    (_AUTO_CONNECT_u_a_a_b_WITH_u_b_a_b_a),
    .a_b_b                    (_AUTO_CONNECT_u_a_a_b_WITH_u_b_a_b_b),
    .a_b_c                    (_AUTO_CONNECT_u_a_a_b_WITH_u_b_a_b_c)
);

ModuleB u_b(
    .a_b_a                    (_AUTO_CONNECT_u_a_a_b_WITH_u_b_a_b_a),
    .a_b_b                    (_AUTO_CONNECT_u_a_a_b_WITH_u_b_a_b_b),
    .a_b_c                    (_AUTO_CONNECT_u_a_a_b_WITH_u_b_a_b_c)
);



endmodule
//End WrapperA
