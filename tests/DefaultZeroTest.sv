module DefaultZeroTest(
    input  logic                    clock                   , //wire       * clock
    input  logic                    reset_n                 , //wire       * reset_n
    input  logic                    i_1                     , //wire       * i_1
    input  logic         [1:0]      i_2                     , //wire       * i_2
    input  logic         [2:0]      i_3                     , //wire       * i_3
    input  logic         [3:0]      i_4                     , //wire       * i_4
    input  logic         [4:0]      i_5                     , //wire       * i_5
    input  logic         [2:0]      sel                     , //wire       * sel
    output logic                    o1                      , //wire       * o1
    output logic         [1:0]      o2                      , //wire       * o2
    output logic         [2:0]      o3                      , //wire       * o3
    output logic         [3:0]      o4                        //wire       * o4
);

logic                        t_w1                    ; // wire       * t_w1
logic        [1:0]           t_w2                    ; // wire       * t_w2
logic        [2:0]           t_w3                    ; // wire       * t_w3
logic                        t_w_any                 ; // wire       * t_w_any
logic                        t_c1_a                  ; // wire       * t_c1.a
logic        [1:0]           t_c1_b                  ; // wire       * t_c1.b
logic        [2:0]           t_c1_c                  ; // wire       * t_c1.c
logic        [3:0]           t_c1_d                  ; // wire       * t_c1.d
logic                        t_c2_a                  ; // wire       * t_c2.a
logic        [1:0]           t_c2_b                  ; // wire       * t_c2.b
logic        [2:0]           t_c2_c                  ; // wire       * t_c2.c
logic        [3:0]           t_c2_d                  ; // wire       * t_c2.d
logic                        t_c3_a                  ; // wire       * t_c3.a
logic        [1:0]           t_c3_b                  ; // wire       * t_c3.b
logic        [2:0]           t_c3_c                  ; // wire       * t_c3.c
logic        [4:0]           t_c3_d                  ; // wire       * t_c3.d
logic        [2:0]           t_v0_0                  ; // wire       * t_v0[0]
logic        [2:0]           t_v0_1                  ; // wire       * t_v0[1]
logic        [2:0]           t_v1_0                  ; // reg        * t_v1[0]
logic        [2:0]           t_v1_1                  ; // reg        * t_v1[1]
logic        [4:0]           t_v2_0                  ; // reg_init   * t_v2[0]
logic        [4:0]           t_v2_1                  ; // reg_init   * t_v2[1]
logic        [4:0]           t_v2_2                  ; // reg_init   * t_v2[2]
logic        [2:0]           t_v3_0                  ; // wire       * t_v3[0]
logic        [2:0]           t_v3_1                  ; // wire       * t_v3[1]
logic        [2:0]           t_v4_0                  ; // reg        * t_v4[0]
logic        [2:0]           t_v4_1                  ; // reg        * t_v4[1]
logic        [2:0]           t_v4_2                  ; // reg        * t_v4[2]
logic        [2:0]           t_v4_3                  ; // reg        * t_v4[3]
logic        [4:0]           t_v5_0                  ; // reg_init   * t_v5[0]
logic        [4:0]           t_v5_1                  ; // reg_init   * t_v5[1]
logic        [4:0]           t_v5_2                  ; // reg_init   * t_v5[2]
logic                        t_vc1_0_a               ; // wire       * t_vc1[0].a
logic        [1:0]           t_vc1_0_b               ; // wire       * t_vc1[0].b
logic        [2:0]           t_vc1_0_c               ; // wire       * t_vc1[0].c
logic        [3:0]           t_vc1_0_d               ; // wire       * t_vc1[0].d
logic                        t_vc1_1_a               ; // wire       * t_vc1[1].a
logic        [1:0]           t_vc1_1_b               ; // wire       * t_vc1[1].b
logic        [2:0]           t_vc1_1_c               ; // wire       * t_vc1[1].c
logic        [3:0]           t_vc1_1_d               ; // wire       * t_vc1[1].d
logic                        t_vc1_2_a               ; // wire       * t_vc1[2].a
logic        [1:0]           t_vc1_2_b               ; // wire       * t_vc1[2].b
logic        [2:0]           t_vc1_2_c               ; // wire       * t_vc1[2].c
logic        [3:0]           t_vc1_2_d               ; // wire       * t_vc1[2].d
logic                        t_vc2_0_a               ; // wire       * t_vc2[0].a
logic        [1:0]           t_vc2_0_b               ; // wire       * t_vc2[0].b
logic        [2:0]           t_vc2_0_c               ; // wire       * t_vc2[0].c
logic        [3:0]           t_vc2_0_d               ; // wire       * t_vc2[0].d
logic                        t_vc2_1_a               ; // wire       * t_vc2[1].a
logic        [1:0]           t_vc2_1_b               ; // wire       * t_vc2[1].b
logic        [2:0]           t_vc2_1_c               ; // wire       * t_vc2[1].c
logic        [3:0]           t_vc2_1_d               ; // wire       * t_vc2[1].d
logic                        t_vc2_2_a               ; // wire       * t_vc2[2].a
logic        [1:0]           t_vc2_2_b               ; // wire       * t_vc2[2].b
logic        [2:0]           t_vc2_2_c               ; // wire       * t_vc2[2].c
logic        [3:0]           t_vc2_2_d               ; // wire       * t_vc2[2].d
logic                        t_vv1_0_0               ; // wire       * t_vv1[0][0]
logic                        t_vv1_0_1               ; // wire       * t_vv1[0][1]
logic                        t_vv1_0_2               ; // wire       * t_vv1[0][2]
logic                        t_vv1_0_3               ; // wire       * t_vv1[0][3]
logic                        t_vv1_1_0               ; // wire       * t_vv1[1][0]
logic                        t_vv1_1_1               ; // wire       * t_vv1[1][1]
logic                        t_vv1_1_2               ; // wire       * t_vv1[1][2]
logic                        t_vv1_1_3               ; // wire       * t_vv1[1][3]
logic                        t_vv2_0_0               ; // wire       * t_vv2[0][0]
logic                        t_vv2_0_1               ; // wire       * t_vv2[0][1]
logic                        t_vv2_0_2               ; // wire       * t_vv2[0][2]
logic                        t_vv2_0_3               ; // wire       * t_vv2[0][3]
logic                        t_vv2_1_0               ; // wire       * t_vv2[1][0]
logic                        t_vv2_1_1               ; // wire       * t_vv2[1][1]
logic                        t_vv2_1_2               ; // wire       * t_vv2[1][2]
logic                        t_vv2_1_3               ; // wire       * t_vv2[1][3]
logic        [2:0]           t_vs1_0                 ; // reg        * t_vs1[0]
logic        [2:0]           t_vs1_1                 ; // reg        * t_vs1[1]
logic        [2:0]           t_vs1_2                 ; // reg        * t_vs1[2]
logic        [2:0]           t_vs1_3                 ; // reg        * t_vs1[3]
logic        [2:0]           tvs3_0                  ; // reg_init   * tvs3[0]
logic        [2:0]           tvs3_1                  ; // reg_init   * tvs3[1]
logic        [2:0]           tvs3_2                  ; // reg_init   * tvs3[2]
logic        [2:0]           tvs3_3                  ; // reg_init   * tvs3[3]
logic        [2:0]           tvs4_0_0                ; // wire       * tvs4[0][0]
logic        [2:0]           tvs4_0_1                ; // wire       * tvs4[0][1]
logic        [2:0]           tvs4_1_0                ; // wire       * tvs4[1][0]
logic        [2:0]           tvs4_1_1                ; // wire       * tvs4[1][1]

assign t_w1 = '0;
assign t_w2 = '0;
assign t_w3 = '0;
assign t_w_any = '0;
assign t_c1_a = '0;
assign t_c1_b = '0;
assign t_c1_c = '0;
assign t_c1_d = '0;
assign t_c2_a = 'x;
assign t_c2_b = 'x;
assign t_c2_c = 'x;
assign t_c2_d = 'x;
always_comb begin
    if (i_1) begin
        t_c3_a = t_c1_a;
        t_c3_b = t_c1_b;
        t_c3_c = t_c1_c;
        t_c3_d = t_c1_d;
    end
    else if (i_2 < 2'b0) begin
        t_c3_a = t_c2_a;
        t_c3_b = t_c2_b;
        t_c3_c = t_c2_c;
        t_c3_d = t_c2_d;
    end
    else begin
        t_c3_a = '0;
        t_c3_b = '0;
        t_c3_c = '0;
        t_c3_d = '0;
    end
end
assign t_v0_0 = '0;
assign t_v0_1 = '0;
always_ff @(posedge clock ) begin
    t_v1_0 <= '0;
    t_v1_1 <= '0;
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        t_v2_0 <= '0;
        t_v2_1 <= '0;
        t_v2_2 <= '0;
    end
    else begin
        t_v2_0 <= '0;
        t_v2_1 <= '0;
        t_v2_2 <= '0;
    end
end
always_comb begin
    if (i_1) begin
        t_v3_0 = t_v0_0;
        t_v3_1 = t_v0_1;
    end
    else begin
        t_v3_0 = '0;
        t_v3_1 = '0;
    end
end
always_ff @(posedge clock ) begin
    if (i_2 < 2'b0) begin
        t_v4_0 <= t_v1_0;
    end
    else begin
        t_v4_0 <= '0;
    end
end
always_ff @(posedge clock ) begin
    if (i_2 < 2'b0) begin
        t_v4_1 <= t_v1_1;
    end
    else begin
        t_v4_1 <= '0;
    end
end
always_ff @(posedge clock ) begin
    if (i_2 > 2'b0) begin
        t_v4_2 <= t_v3_0;
    end
    else begin
        t_v4_2 <= '0;
    end
end
always_ff @(posedge clock ) begin
    if (i_2 > 2'b0) begin
        t_v4_3 <= t_v3_1;
    end
    else begin
        t_v4_3 <= '0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        t_v5_0 <= '0;
        t_v5_1 <= '0;
        t_v5_2 <= '0;
    end
    else if (i_3 > 3'b0) begin
        t_v5_0 <= t_v2_0;
        t_v5_1 <= t_v2_1;
        t_v5_2 <= t_v2_2;
    end
    else begin
        t_v5_0 <= '0;
        t_v5_1 <= '0;
        t_v5_2 <= '0;
    end
end
assign t_vc1_0_a = '0;
assign t_vc1_0_b = '0;
assign t_vc1_0_c = '0;
assign t_vc1_0_d = '0;
assign t_vc1_1_a = '0;
assign t_vc1_1_b = '0;
assign t_vc1_1_c = '0;
assign t_vc1_1_d = '0;
assign t_vc1_2_a = '0;
assign t_vc1_2_b = '0;
assign t_vc1_2_c = '0;
assign t_vc1_2_d = '0;
always_comb begin
    if (i_3) begin
        t_vc2_0_a = t_vc1_0_a;
        t_vc2_0_b = t_vc1_0_b;
        t_vc2_0_c = t_vc1_0_c;
        t_vc2_0_d = t_vc1_0_d;
        t_vc2_1_a = t_vc1_1_a;
        t_vc2_1_b = t_vc1_1_b;
        t_vc2_1_c = t_vc1_1_c;
        t_vc2_1_d = t_vc1_1_d;
        t_vc2_2_a = t_vc1_2_a;
        t_vc2_2_b = t_vc1_2_b;
        t_vc2_2_c = t_vc1_2_c;
        t_vc2_2_d = t_vc1_2_d;
    end
    else begin
        t_vc2_0_a = '0;
        t_vc2_0_b = '0;
        t_vc2_0_c = '0;
        t_vc2_0_d = '0;
        t_vc2_1_a = '0;
        t_vc2_1_b = '0;
        t_vc2_1_c = '0;
        t_vc2_1_d = '0;
        t_vc2_2_a = '0;
        t_vc2_2_b = '0;
        t_vc2_2_c = '0;
        t_vc2_2_d = '0;
    end
end
assign t_vv1_0_0 = '0;
assign t_vv1_0_1 = '0;
assign t_vv1_0_2 = '0;
assign t_vv1_0_3 = '0;
assign t_vv1_1_0 = '0;
assign t_vv1_1_1 = '0;
assign t_vv1_1_2 = '0;
assign t_vv1_1_3 = '0;
always_comb begin
    if ((i_4 + i_1) > 4'd0) begin
        t_vv2_0_0 = t_vv1_0_0;
        t_vv2_0_1 = t_vv1_0_1;
        t_vv2_0_2 = t_vv1_0_2;
        t_vv2_0_3 = t_vv1_0_3;
        t_vv2_1_0 = t_vv1_1_0;
        t_vv2_1_1 = t_vv1_1_1;
        t_vv2_1_2 = t_vv1_1_2;
        t_vv2_1_3 = t_vv1_1_3;
    end
    else begin
        t_vv2_0_0 = '0;
        t_vv2_0_1 = '0;
        t_vv2_0_2 = '0;
        t_vv2_0_3 = '0;
        t_vv2_1_0 = '0;
        t_vv2_1_1 = '0;
        t_vv2_1_2 = '0;
        t_vv2_1_3 = '0;
    end
end
always_ff @(posedge clock ) begin
    t_vs1_0 <= t_v0_0;
    t_vs1_3 <= '0;
end
always_ff @(posedge clock ) begin
    t_vs1_1 <= t_v1_0;
end
always_ff @(posedge clock ) begin
    t_vs1_2 <= t_v1_1;
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_0 <= '0;
    end
    else if (i_1) begin
        tvs3_0 <= t_v0_0;
    end
    else if (i_2) begin
        tvs3_0 <= t_v1_0;
    end
    else begin
        tvs3_0 <= '0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_1 <= '0;
    end
    else if (i_1) begin
        tvs3_1 <= t_v0_1;
    end
    else if (i_2) begin
        tvs3_1 <= t_v1_1;
    end
    else begin
        tvs3_1 <= '0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_2 <= '0;
    end
    else if (i_3) begin
        tvs3_2 <= t_v3_0;
    end
    else begin
        tvs3_2 <= t_v2_1;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tvs3_3 <= '0;
    end
    else if (i_3) begin
        tvs3_3 <= t_v3_1;
    end
    else begin
        tvs3_3 <= t_v2_2;
    end
end
always_comb begin
    if (i_5) begin
        tvs4_0_0 = tvs3_2;
        tvs4_0_1 = tvs3_3;
    end
    else if (i_4) begin
        tvs4_0_0 = tvs3_0;
        tvs4_0_1 = tvs3_1;
    end
    else begin
        tvs4_0_0 = '0;
        tvs4_0_1 = '0;
    end
end
always_comb begin
    if (i_5) begin
        tvs4_1_0 = tvs3_0;
        tvs4_1_1 = tvs3_1;
    end
    else if (i_4) begin
        tvs4_1_0 = tvs3_2;
        tvs4_1_1 = tvs3_3;
    end
    else begin
        tvs4_1_0 = '0;
        tvs4_1_1 = '0;
    end
end
always_comb begin
    if (i_1) begin
        o1 = t_w1;
    end
    else if (i_2 > 2'd0) begin
        o1 = '0;
    end
    else begin
        o1 = '0;
    end
end
always_comb begin
    if (i_1 < 1'd0) begin
        o2 = t_w2;
    end
    else if (i_2 > 2'd0) begin
        o2 = t_w3;
    end
    else begin
        o2 = '0;
    end
end
always_comb begin
    case(i_3)
        '0: begin
            o3 = t_w3;
        end
        3'b1: begin
            o3 = i_1 + i_3;
        end
        default : begin
            o3 = 'x;
        end
    endcase
end
always_comb begin
    case(i_3)
        '0: begin
            o4 = {t_w1 , t_w3};
        end
        3'b1: begin
            if (i_1 == '0) begin
                o4 = t_w2;
            end
        end
        3'd2: begin
            if (i_2 < 2'd1) begin
                o4 = i_3;
            end
        end
        default : begin
            o4 = '0;
        end
    endcase
end


endmodule
//================= End Module [DefaultZeroTest] =================//
