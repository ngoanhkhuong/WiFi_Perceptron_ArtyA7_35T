`timescale 1ns/1ps
// Board wrapper. Not the simulation top; requires the Vivado VIO IP vio_0.
// FPGA-to-VIO input probes: [pred, valid, score, done] widths [1,1,34,1]
// VIO-to-FPGA output probes: [x1,x2,w1,w2,bias,start,rst] widths [16,16,16,16,16,1,1]
// START is edge-detected: keep it high as long as needed in the VIO GUI;
// one 0->1 transition accepts exactly one sample.
// DONE stays high after the completed sample until the next START or RESET.
module top_vio (
    input wire clk
);
    wire signed [15:0] x1, x2, w1, w2, bias;
    wire start, rst;
    wire valid, pred;
    wire signed [33:0] score;
    reg start_prev = 1'b0;
    reg done = 1'b0;
    wire start_pulse = start & ~start_prev & ~rst;

    always @(posedge clk) begin
        if (rst) begin
            start_prev <= 1'b0;
            done <= 1'b0;
        end else begin
            start_prev <= start;
            // New transaction takes priority if old valid overlaps START.
            if (start_pulse)
                done <= 1'b0;
            else if (valid)
                done <= 1'b1;
        end
    end

    perceptron_core u_core (
        .clk(clk), .rst(rst), .start(start_pulse),
        .x1(x1), .x2(x2), .w1(w1), .w2(w2), .bias(bias),
        .valid(valid), .pred(pred), .score(score)
    );

    vio_0 u_vio (
        .clk(clk),
        .probe_in0(pred),
        .probe_in1(valid),
        .probe_in2(score),
        .probe_in3(done),
        .probe_out0(x1),
        .probe_out1(x2),
        .probe_out2(w1),
        .probe_out3(w2),
        .probe_out4(bias),
        .probe_out5(start),
        .probe_out6(rst)
    );
endmodule
