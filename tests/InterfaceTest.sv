module InterfaceTest(
    input  logic                    clock,
    input  logic                    reset_n,
    input  logic         [31:0]     i_a,
    input  logic         [31:0]     i_b,
    input  logic         [31:0]     i_c
);

logic        [15:0]          a;
logic        [31:0]          b;
logic        [31:0]          c;
logic                        m_a_clock;
logic                        m_a_reset_n;
logic        [3:0]           m_a_io_i_a;
logic        [3:0]           m_a_io_i_b;
logic        [3:0]           m_a_io_o_a;
logic                        m_a_io_i_c_a;
logic                        m_a_io_i_c_b;
logic                        m_b_clock;
logic                        m_b_reset_n;
logic        [3:0]           m_b_io_a_if_i_a;
logic        [3:0]           m_b_io_a_if_i_b;
logic        [3:0]           m_b_io_a_if_o_a;
logic                        m_b_io_a_if_i_c_a;
logic                        m_b_io_a_if_i_c_b;
logic                        m_b_io_enable;
logic        [3:0]           m_b_io_data_out;

assign a = i_a + i_b;
assign b = (((a + i_b) + m_a_io_o_a) + i_c) + i_b;
assign c = b;
assign m_a_clock = clock;
assign m_a_reset_n = reset_n;
assign m_a_io_i_a = m_b_io_a_if_i_a;
assign m_a_io_i_b = m_b_io_a_if_i_b;
assign m_a_io_i_c_a = m_b_io_a_if_i_c_a;
assign m_a_io_i_c_b = m_b_io_a_if_i_c_b;
A m_a(
    .clock                    (m_a_clock),
    .reset_n                  (m_a_reset_n),
    .io_i_a                   (m_a_io_i_a),
    .io_i_b                   (m_a_io_i_b),
    .io_o_a                   (m_a_io_o_a),
    .io_i_c_a                 (m_a_io_i_c_a),
    .io_i_c_b                 (m_a_io_i_c_b)
);

assign m_b_clock = clock;
assign m_b_reset_n = reset_n;
assign m_b_io_a_if_o_a = m_a_io_o_a;
assign m_b_io_enable = !i_a;
B m_b(
    .clock                    (m_b_clock),
    .reset_n                  (m_b_reset_n),
    .io_a_if_i_a              (m_b_io_a_if_i_a),
    .io_a_if_i_b              (m_b_io_a_if_i_b),
    .io_a_if_o_a              (m_b_io_a_if_o_a),
    .io_a_if_i_c_a            (m_b_io_a_if_i_c_a),
    .io_a_if_i_c_b            (m_b_io_a_if_i_c_b),
    .io_enable                (m_b_io_enable),
    .io_data_out              (m_b_io_data_out)
);



endmodule
//End InterfaceTest
