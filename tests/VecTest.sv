module VecTest(
    input  logic                    clock,
    input  logic                    reset_n,
    input  logic         [3:0]      i_0,
    input  logic         [3:0]      i_1,
    input  logic         [3:0]      i_2,
    input  logic         [7:0]      i_3,
    output logic         [3:0]      o_1
);

logic        [1:0]           v_0_0;
logic        [1:0]           v_0_1;
logic        [1:0]           v_0_2;
logic        [1:0]           v_0_3;
logic        [1:0]           v_1_0;
logic        [1:0]           v_1_1;
logic        [1:0]           v_2_0;
logic        [1:0]           v_2_1;
logic        [1:0]           v_2_2;
logic        [1:0]           v_2_3;
logic        [2:0]           v_3_0;
logic        [2:0]           v_3_1;
logic        [2:0]           v_3_2;
logic        [3:0]           vv_1_0_0;
logic        [3:0]           vv_1_0_1;
logic        [3:0]           vv_1_0_2;
logic        [3:0]           vv_1_0_3;
logic        [3:0]           vv_1_1_0;
logic        [3:0]           vv_1_1_1;
logic        [3:0]           vv_1_1_2;
logic        [3:0]           vv_1_1_3;
logic        [1:0]           m_vec_0_0;
logic        [1:0]           m_vec_1_0;
logic        [1:0]           m_vec_1_1;
logic        [1:0]           m_vec_2_0;
logic        [1:0]           m_vec_2_1;
logic        [1:0]           m_vec_2_2;
logic                        v_c_0_0_a;
logic        [1:0]           v_c_0_0_b;
logic        [2:0]           v_c_0_0_c;
logic                        v_c_0_1_a;
logic        [1:0]           v_c_0_1_b;
logic        [2:0]           v_c_0_1_c;
logic        [2:0]           v_err_0_0;
logic        [2:0]           v_err_0_1;
logic        [2:0]           v_err_1_0;
logic        [2:0]           v_err_1_1;
logic        [2:0]           v_err_2_0;
logic        [2:0]           v_err_2_1;
logic        [2:0]           v_err_3_0;
logic        [2:0]           v_err_3_1;
logic        [2:0]           v_err_4_0;
logic        [2:0]           v_err_4_1;
logic        [2:0]           v_err_5_0;
logic        [2:0]           v_err_5_1;
logic        [2:0]           v_err_6_0;
logic        [2:0]           v_err_6_1;
logic        [2:0]           v_err_7_0;
logic        [2:0]           v_err_7_1;
logic        [2:0]           v0_err_0;
logic        [2:0]           v0_err_1;
logic        [2:0]           v1_err_0_0;
logic        [2:0]           v1_err_0_1;
logic        [2:0]           v1_err_1_0;
logic        [2:0]           v1_err_1_1;
logic        [2:0]           v3_err_0;
logic        [2:0]           v3_err_1;
logic        [2:0]           w0_err;

assign v_0_2 = i_2;
assign v_0_3 = i_3;
always_ff @(posedge clock ) begin
    v_0_0 <= i_0;
end
always_ff @(posedge clock ) begin
    v_0_1 <= i_1;
end
always_ff @(posedge clock ) begin
    v_1_0 <= v_0_3;
    v_1_1 <= v_0_2;
end
always_ff @(posedge clock ) begin
    v_2_0 <= i_2;
    v_2_3 <= i_3;
end
always_ff @(posedge clock ) begin
    v_2_1 <= v_1_0;
end
always_ff @(posedge clock ) begin
    v_2_2 <= v_1_1;
end
always_ff @(posedge clock ) begin
    v_3_0 <= v_0_1;
    v_3_1 <= v_0_2;
    v_3_2 <= v_0_3;
end
assign vv_1_0_0 = v_0_0;
assign vv_1_0_1 = v_0_1;
assign vv_1_0_2 = v_0_2;
assign vv_1_0_3 = v_0_3;
assign vv_1_1_0 = v_2_0;
assign vv_1_1_1 = v_2_1;
assign vv_1_1_2 = v_2_2;
assign vv_1_1_3 = v_2_3;
always_ff @(posedge clock ) begin
    m_vec_0_0 <= v_0_0;
end
always_ff @(posedge clock ) begin
    m_vec_1_0 <= v_1_0;
    m_vec_1_1 <= v_1_1;
end
always_ff @(posedge clock ) begin
    m_vec_2_0 <= v_3_0;
    m_vec_2_1 <= v_3_1;
    m_vec_2_2 <= v_3_2;
end
assign v_c_0_0_a = i_0;
always_comb begin
    case(i_0)
        4'd0: begin
            v_c_0_0_b = v_0_0;
        end
        4'd1: begin
            v_c_0_0_b = v_0_1;
        end
        4'd2: begin
            v_c_0_0_b = v_0_2;
        end
        4'd3: begin
            v_c_0_0_b = v_0_3;
        end
        default : begin
            v_c_0_0_b = 'x;
        end
    endcase
end
always_comb begin
    case(i_1)
        4'd0: begin
            v_c_0_0_c = v_2_0;
        end
        4'd1: begin
            v_c_0_0_c = v_2_1;
        end
        4'd2: begin
            v_c_0_0_c = v_2_2;
        end
        4'd3: begin
            v_c_0_0_c = v_2_3;
        end
        default : begin
            v_c_0_0_c = 'x;
        end
    endcase
end
always_comb begin
    case(i_2)
        4'd0: begin
            v_c_0_1_a = v_1_0;
        end
        4'd1: begin
            v_c_0_1_a = v_1_1;
        end
        default : begin
            v_c_0_1_a = 'x;
        end
    endcase
end
always_comb begin
    case(i_3)
        8'd0: begin
            v_c_0_1_b = vv_1_0_0;
        end
        8'd1: begin
            v_c_0_1_b = vv_1_0_1;
        end
        8'd2: begin
            v_c_0_1_b = vv_1_0_2;
        end
        8'd3: begin
            v_c_0_1_b = vv_1_0_3;
        end
        default : begin
            v_c_0_1_b = 'x;
        end
    endcase
end
always_comb begin
    case(i_3)
        8'd0: begin
            v_c_0_1_c = m_vec_2_0;
        end
        8'd1: begin
            v_c_0_1_c = m_vec_2_1;
        end
        8'd2: begin
            v_c_0_1_c = m_vec_2_2;
        end
        default : begin
            v_c_0_1_c = 'x;
        end
    endcase
end
always_ff @(posedge clock ) begin
    v_err_0_0 <= '0;
    v_err_0_1 <= '0;
    v_err_1_0 <= '0;
    v_err_1_1 <= '0;
    v_err_2_0 <= '0;
    v_err_2_1 <= '0;
    v_err_3_0 <= '0;
    v_err_3_1 <= '0;
    v_err_4_0 <= '0;
    v_err_4_1 <= '0;
    v_err_5_0 <= '0;
    v_err_5_1 <= '0;
    v_err_6_0 <= '0;
    v_err_6_1 <= '0;
    v_err_7_0 <= '0;
    v_err_7_1 <= '0;
end
always_ff @(posedge clock ) begin
    v0_err_0 <= v_err_2_0;
    v0_err_1 <= v_err_2_1;
end
always_ff @(posedge clock ) begin
    v1_err_0_0 <= v_err_3_0;
    v1_err_0_1 <= v_err_3_1;
    v1_err_1_0 <= v_err_4_0;
    v1_err_1_1 <= v_err_4_1;
end
always_ff @(posedge clock ) begin
    case(i_0)
        4'd0: begin
            v3_err_0 <= v_err_0_0;
            v3_err_1 <= v_err_0_1;
        end
        4'd1: begin
            v3_err_0 <= v_err_1_0;
            v3_err_1 <= v_err_1_1;
        end
        4'd2: begin
            v3_err_0 <= v_err_2_0;
            v3_err_1 <= v_err_2_1;
        end
        4'd3: begin
            v3_err_0 <= v_err_3_0;
            v3_err_1 <= v_err_3_1;
        end
        4'd4: begin
            v3_err_0 <= v_err_4_0;
            v3_err_1 <= v_err_4_1;
        end
        4'd5: begin
            v3_err_0 <= v_err_5_0;
            v3_err_1 <= v_err_5_1;
        end
        4'd6: begin
            v3_err_0 <= v_err_6_0;
            v3_err_1 <= v_err_6_1;
        end
        4'd7: begin
            v3_err_0 <= v_err_7_0;
            v3_err_1 <= v_err_7_1;
        end
        default : begin
            v3_err_0 <= 'x;
            v3_err_1 <= 'x;
        end
    endcase
end
assign o_1 = (v_0_0 + v_1_1) + vv_1_0_1;


endmodule
//================= End Module [VecTest] =================//
