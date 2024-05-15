module ModuleB(
    output logic                    a_b_a                   , //Wire     * a_b.a
    output logic                    a_b_b                   , //Wire     * a_b.b
    input  logic         [1:0]      a_b_c                     //Wire     * a_b.c
);


assign a_b_a = 1'b1;
assign a_b_b = 2'b10;


endmodule
//================= End Module [ModuleB] =================//
