`timescale 1ns/1ps
// Mô hình giả lập IP vio_0, CHỈ dùng để mô phỏng. Không đưa vào project nạp board.
module vio_0 (
    input  wire        clk,
    input  wire        probe_in0,
    input  wire        probe_in1,
    input  wire [33:0] probe_in2,
    input  wire        probe_in3,
    output reg  [15:0] probe_out0 = 0,
    output reg  [15:0] probe_out1 = 0,
    output reg  [15:0] probe_out2 = 0,
    output reg  [15:0] probe_out3 = 0,
    output reg  [15:0] probe_out4 = 0,
    output reg         probe_out5 = 0,
    output reg         probe_out6 = 0
);
endmodule
