module AssignTest(
    input  logic                    clock                   , //wire       * clock
    input  logic                    reset_n                 , //wire       * reset_n
    input  logic                    sel                     , //wire       * sel
    input  logic                    sel2                    , //wire       * sel2
    input  logic         [7:0]      data1_i                 , //wire       * data1_i
    input  logic         [7:0]      data2_i                 , //wire       * data2_i
    input  logic         [7:0]      data3_i                 , //wire       * data3_i
    input  logic         [7:0]      my_data_i_i             , //wire       * my_data_i.i
    input  logic         [7:0]      my_data_i_q             , //wire       * my_data_i.q
    input  logic                    my_data_bd1_i_vld       , //wire       * my_data_bd1_i.vld
    input  logic         [7:0]      my_data_bd1_i_data_i    , //wire       * my_data_bd1_i.data.i
    input  logic         [7:0]      my_data_bd1_i_data_q    , //wire       * my_data_bd1_i.data.q
    input  logic                    my_data_bd2_i_vld       , //wire       * my_data_bd2_i.vld
    input  logic         [7:0]      my_data_bd2_i_data_i    , //wire       * my_data_bd2_i.data.i
    input  logic         [7:0]      my_data_bd2_i_data_q      //wire       * my_data_bd2_i.data.q
);

logic        [7:0]           wire_data               ; // wire       * wire_data
logic        [7:0]           reg_data                ; // reg        * reg_data
logic        [7:0]           reg_init_data           ; // reg_init   * reg_init_data
logic                        wire_bundle1_vld        ; // wire       * wire_bundle1.vld
logic        [7:0]           wire_bundle1_data_i     ; // wire       * wire_bundle1.data.i
logic        [7:0]           wire_bundle1_data_q     ; // wire       * wire_bundle1.data.q
logic                        wire_bundle2_vld        ; // wire       * wire_bundle2.vld
logic        [7:0]           wire_bundle2_data_i     ; // wire       * wire_bundle2.data.i
logic        [7:0]           wire_bundle2_data_q     ; // wire       * wire_bundle2.data.q
logic                        wire_bundle3_vld        ; // wire       * wire_bundle3.vld
logic        [7:0]           wire_bundle3_data_i     ; // wire       * wire_bundle3.data.i
logic        [7:0]           wire_bundle3_data_q     ; // wire       * wire_bundle3.data.q
logic                        reg_bundle1_vld         ; // reg        * reg_bundle1.vld
logic        [7:0]           reg_bundle1_data_i      ; // reg        * reg_bundle1.data.i
logic        [7:0]           reg_bundle1_data_q      ; // reg        * reg_bundle1.data.q
logic                        reg_init_bundle1_vld    ; // reg_init   * reg_init_bundle1.vld
logic        [7:0]           reg_init_bundle1_data_i ; // reg_init   * reg_init_bundle1.data.i
logic        [7:0]           reg_init_bundle1_data_q ; // reg_init   * reg_init_bundle1.data.q

always_comb begin
    wire_data = data1_i;
    if (sel) begin
        wire_data = data2_i;
    end
    else begin
        wire_data = data3_i;
    end
end
always_ff @(posedge clock ) begin
    if (sel) begin
        reg_data <= data2_i;
    end
    else if (sel2) begin
        reg_data <= data3_i;
    end
    else begin
        reg_data <= data1_i;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_data <= '0;
    end
    else if (sel) begin
        reg_init_data <= data2_i;
    end
    else begin
        reg_init_data <= data3_i;
    end
end
always_comb begin
    wire_bundle1_vld = '0;
    if (sel) begin
        wire_bundle1_vld = my_data_bd1_i_vld;
    end
    else if (sel2) begin
        wire_bundle1_vld = my_data_bd2_i_vld;
    end
end
assign wire_bundle1_data_i = my_data_i_i;
assign wire_bundle1_data_q = my_data_i_q;
always_comb begin
    wire_bundle2_vld = '0;
    wire_bundle2_data_i = '0;
    wire_bundle2_data_q = '0;
    if (sel) begin
        wire_bundle2_vld = my_data_bd1_i_vld;
        wire_bundle2_data_i = my_data_bd1_i_data_i;
        wire_bundle2_data_q = my_data_bd1_i_data_q;
    end
    else if (sel2) begin
        wire_bundle2_vld = my_data_bd2_i_vld;
        wire_bundle2_data_i = my_data_bd2_i_data_i;
        wire_bundle2_data_q = my_data_bd2_i_data_q;
    end
end
always_comb begin
    if (sel) begin
        wire_bundle3_vld = my_data_bd1_i_vld;
        wire_bundle3_data_i = my_data_bd1_i_data_i;
        wire_bundle3_data_q = my_data_bd1_i_data_q;
    end
    else if (sel2) begin
        wire_bundle3_vld = my_data_bd2_i_vld;
        wire_bundle3_data_i = my_data_bd2_i_data_i;
        wire_bundle3_data_q = my_data_bd2_i_data_q;
    end
end
always_ff @(posedge clock ) begin
    if (sel) begin
        reg_bundle1_vld <= my_data_bd1_i_vld;
    end
    else if (sel2) begin
        reg_bundle1_vld <= my_data_bd2_i_vld;
    end
    else begin
        reg_bundle1_vld <= '0;
    end
end
always_ff @(posedge clock ) begin
    reg_bundle1_data_i <= my_data_i_i;
    reg_bundle1_data_q <= my_data_i_q;
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_bundle1_vld <= '0;
    end
    else if (sel) begin
        reg_init_bundle1_vld <= my_data_bd1_i_vld;
    end
    else if (sel2) begin
        reg_init_bundle1_vld <= my_data_bd2_i_vld;
    end
    else begin
        reg_init_bundle1_vld <= '0;
    end
end
always_ff @(posedge clock or negedge reset_n) begin
    if (reset_n == 1'b0) begin
        reg_init_bundle1_data_i <= '0;
        reg_init_bundle1_data_q <= '0;
    end
    else begin
        reg_init_bundle1_data_i <= my_data_i_i;
        reg_init_bundle1_data_q <= my_data_i_q;
    end
end


endmodule
//================= End Module [AssignTest] =================//
