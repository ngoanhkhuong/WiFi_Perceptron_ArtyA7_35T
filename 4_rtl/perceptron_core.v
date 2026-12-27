`timescale 1ns/1ps
// Perceptron inference: 2 signed Q8.8 inputs, weights and bias.
// 3 pipeline stages: capture -> multiply -> accumulate/classify.
// Fixed-point score is signed Q18.16 in a 34-bit two's-complement word.
// A sample accepted at edge N appears at output after edge N+2.
// One new sample may be accepted on every rising edge (start=1).
module perceptron_core (
    input  wire                    clk,
    input  wire                    rst,       // synchronous active-high reset
    input  wire                    start,
    input  wire signed [15:0]      x1,
    input  wire signed [15:0]      x2,
    input  wire signed [15:0]      w1,
    input  wire signed [15:0]      w2,
    input  wire signed [15:0]      bias,
    output reg                     valid,
    output reg                     pred,
    output reg signed [33:0]       score
);
    reg signed [15:0] x1_r, x2_r, w1_r, w2_r, bias_r0;
    reg signed [31:0] prod1_r, prod2_r;
    reg signed [15:0] bias_r1;
    reg v0, v1;

    // Q8.8 * Q8.8 -> Q16.16 (32-bit signed)
    // Sign-extend products to 34 bits before accumulating.
    wire signed [33:0] p1_ext = {{2{prod1_r[31]}}, prod1_r};
    wire signed [33:0] p2_ext = {{2{prod2_r[31]}}, prod2_r};
    // 16-bit Q8.8 bias is shifted to 34-bit Q18.16.
    wire signed [33:0] bias_ext = {{10{bias_r1[15]}}, bias_r1, 8'b0};
    wire signed [33:0] score_next = p1_ext + p2_ext + bias_ext;

    always @(posedge clk) begin
        if (rst) begin
            x1_r <= 16'sd0;
            x2_r <= 16'sd0;
            w1_r <= 16'sd0;
            w2_r <= 16'sd0;
            bias_r0 <= 16'sd0;
            bias_r1 <= 16'sd0;
            prod1_r <= 32'sd0;
            prod2_r <= 32'sd0;
            v0 <= 1'b0;
            v1 <= 1'b0;
            score <= 34'sd0;
            pred <= 1'b0;
            valid <= 1'b0;
        end else begin
            // Stage 0: latch the current sample and corresponding weights.
            x1_r <= x1;
            x2_r <= x2;
            w1_r <= w1;
            w2_r <= w2;
            bias_r0 <= bias;
            v0 <= start;

            // Stage 1: two independent signed multiplies.
            prod1_r <= x1_r * w1_r;
            prod2_r <= x2_r * w2_r;
            bias_r1 <= bias_r0;
            v1 <= v0;

            // Stage 2: sum and threshold (strictly > 0).
            if (v1) begin
                // Hold the last completed answer while no fresh sample is valid.
                score <= score_next;
                pred <= (score_next > 34'sd0);
            end
            valid <= v1;
        end
    end
endmodule
