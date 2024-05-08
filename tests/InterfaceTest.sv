module InterfaceTest(
    input  logic                    clock                   , //Wire       * clock
    input  logic                    reset_n                 , //Wire       * reset_n
    input  logic         [31:0]     i_a                     , //Wire       * i_a
    input  logic         [31:0]     i_b                     , //Wire       * i_b
    input  logic         [31:0]     i_c                     , //Wire       * i_c
    output logic         [3:0]      dout                    , //Wire       * dout
    input  logic         [3:0]      intf_c_a_if_i_a         , //Wire       * intf_c.a_if.i_a
    input  logic         [3:0]      intf_c_a_if_i_b         , //Wire       * intf_c.a_if.i_b
    output logic         [3:0]      intf_c_a_if_o_a         , //Wire       * intf_c.a_if.o_a
    input  logic         [4:0]      intf_c_a_if_i_c_a       , //Wire       * intf_c.a_if.i_c.a
    input  logic         [5:0]      intf_c_a_if_i_c_b       , //Wire       * intf_c.a_if.i_c.b
    input  logic                    intf_c_enable           , //Wire       * intf_c.enable
    output logic         [9:0]      intf_c_data_out           //Wire       * intf_c.data_out
);

logic        [31:0]          a                       ; // Wire       * a
logic        [31:0]          b                       ; // Wire       * b
logic        [31:0]          c                       ; // Wire       * c
logic        [3:0]           m_a_io_To_m_b_a_if_i_a  ; // Wire       * m_a_io_To_m_b_a_if.i_a
logic        [3:0]           m_a_io_To_m_b_a_if_i_b  ; // Wire       * m_a_io_To_m_b_a_if.i_b
logic        [3:0]           m_a_io_To_m_b_a_if_o_a  ; // Wire       * m_a_io_To_m_b_a_if.o_a
logic        [4:0]           m_a_io_To_m_b_a_if_i_c_a; // Wire       * m_a_io_To_m_b_a_if.i_c.a
logic        [5:0]           m_a_io_To_m_b_a_if_i_c_b; // Wire       * m_a_io_To_m_b_a_if.i_c.b
logic                        m_b_io_enable           ; // Wire       * io.enable

assign a = i_a + i_b;
assign b = (((a + i_b) + m_a_io_o_a) + i_c) + i_b;
assign c = b;
assign m_a_intf_c_a_if_i_c_a = intf_c_a_if_i_c_a;
assign m_a_intf_c_a_if_i_c_b = intf_c_a_if_i_c_b;
A m_a(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .io_i_a                   (m_a_io_To_m_b_a_if_i_a),
    .io_i_b                   (m_a_io_To_m_b_a_if_i_b),
    .io_o_a                   (m_a_io_To_m_b_a_if_o_a),
    .io_i_c_a                 (m_a_io_To_m_b_a_if_i_c_a),
    .io_i_c_b                 (m_a_io_To_m_b_a_if_i_c_b),
    .intf_c_a_if_i_a          (intf_c_a_if_i_a),
    .intf_c_a_if_i_b          (intf_c_a_if_i_b),
    .intf_c_a_if_o_a          (intf_c_a_if_o_a),
    .intf_c_a_if_i_c_a        (intf_c_a_if_i_c_a),
    .intf_c_a_if_i_c_b        (intf_c_a_if_i_c_b),
    .intf_c_enable            (intf_c_enable),
    .intf_c_data_out          (intf_c_data_out)
);

assign m_b_io_enable = !i_a;
B m_b(
    .clock                    (clock),
    .reset_n                  (reset_n),
    .io_a_if_i_a              (m_a_io_To_m_b_a_if_i_a),
    .io_a_if_i_b              (m_a_io_To_m_b_a_if_i_b),
    .io_a_if_o_a              (m_a_io_To_m_b_a_if_o_a),
    .io_a_if_i_c_a            (m_a_io_To_m_b_a_if_i_c_a),
    .io_a_if_i_c_b            (m_a_io_To_m_b_a_if_i_c_b),
    .io_enable                (m_b_io_enable),
    .io_data_out              (dout)
);



endmodule
//================= End Module [InterfaceTest] =================//
