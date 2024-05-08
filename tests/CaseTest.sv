module CaseTest(
    input  logic                    clock                   , //wire       * clock
    input  logic                    reset_n                 , //wire       * reset_n
    input  logic                    i_a                     , //wire       * i_a
    input  logic         [1:0]      i_b                     , //wire       * i_b
    input  logic         [2:0]      i_c                     , //wire       * i_c
    input  logic         [7:0]      i_d                     , //wire       * i_d
    input  logic         [1:0]      addr                    , //wire       * addr
    output logic         [2:0]      o_a                       //wire       * o_a
);

logic        [2:0]           data                    ; // wire       * data
logic        [1:0]           tc_1_1                  ; // wire       * tc_1_1
logic        [3:0]           tc_1_3                  ; // wire       * tc_1_3
logic        [7:0]           tc_1_4                  ; // reg_init   * tc_1_4
logic        [8:0]           tc_2_1                  ; // reg_init   * tc_2_1
logic        [5:0]           tc_3_1                  ; // reg        * tc_3_1

always_comb begin
    case(addr)
        2'b0: begin
            data = i_a * i_d;
        end
        2'b1: begin
            data = i_b;
        end
        2'b10: begin
            data = i_c;
        end
        default : begin
            data = 3'b0;
        end
    endcase
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tc_1_4 <= '0;
    end
    else begin
        case(addr)
            2'b0: begin
                tc_1_4 <= i_a;
            end
            2'b10: begin
                tc_1_4 <= i_b;
            end
            tc_1_1: begin
                if (tc_1_3 >= 4'd12) begin
                    tc_1_4 <= i_d;
                end
            end
            default : begin
                if (i_a) begin
                    tc_1_4 <= i_d;
                end
            end
        endcase
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        tc_2_1 <= '0;
    end
    else begin
        case(i_b)
            2'b0: begin
                tc_2_1 <= i_a * i_d;
            end
            2'b1: begin
                tc_2_1 <= i_b;
            end
            2'b10: begin
                tc_2_1 <= i_c;
            end
            default : begin
                tc_2_1 <= 1'b0;
            end
        endcase
    end
end
always_ff @(posedge clock ) begin
    case(i_c)
        3'd1: begin
            tc_3_1 <= i_d[0:0];
        end
        3'd2: begin
            tc_3_1 <= i_d[1:0];
        end
        3'd4: begin
            tc_3_1 <= i_d[3:0];
        end
        3'd6: begin
            tc_3_1 <= i_d[5:0];
        end
        default : begin
            tc_3_1 <= '0;
        end
    endcase
end
always_comb begin
    case({i_a , i_b})
        3'b0: begin
            if (i_b >= 2'b10) begin
                o_a = i_c;
            end
        end
        3'b10: begin
            o_a = data;
        end
    endcase
end


endmodule
//================= End Module [CaseTest] =================//
