`timescale 1ns/1ps
// Separate self-checking SYSTEMVERILOG protocol/stress testbench.
// Tests back-to-back samples, moving weights, bubbles, reset during flight,
// extreme signed values and randomly changing inputs.
module tb_perceptron_protocol;
    reg clk = 0;
    always #5 clk = ~clk;
    reg rst = 1, start = 0;
    reg signed [15:0] x1 = 0, x2 = 0, w1 = 0, w2 = 0, bias = 0;
    wire valid, pred;
    wire signed [33:0] score;

    perceptron_core dut (
        .clk(clk), .rst(rst), .start(start),
        .x1(x1), .x2(x2), .w1(w1), .w2(w2), .bias(bias),
        .valid(valid), .pred(pred), .score(score)
    );

    reg v0 = 0, v1 = 0;
    reg signed [33:0] sc0 = 0, sc1 = 0;
    reg signed [33:0] last_score = 0;
    reg last_pred = 0;
    integer checked_cycles = 0;
    integer checked_predictions = 0;

    function signed [33:0] golden;
        input signed [15:0] a, b, wa, wb, bi;
        reg signed [63:0] s;
        begin
            s = ($signed(a) * $signed(wa)) +
                ($signed(b) * $signed(wb)) +
                ($signed(bi) * 64'sd256);
            golden = s[33:0];
        end
    endfunction

    // Observe after NBA updates, and then advance the reference pipeline.
    always @(posedge clk) begin
        #1;
        if (rst) begin
            if (valid !== 1'b0 || pred !== 1'b0 || score !== 34'sd0)
                $fatal(1, "FAIL protocol: reset outputs not cleared");
            v0 = 0;
            v1 = 0;
            sc0 = 0;
            sc1 = 0;
            last_pred = 0;
            last_score = 0;
        end else begin
            if (v1) begin
                last_score = sc1;
                last_pred = (sc1 > 34'sd0);
                checked_predictions = checked_predictions + 1;
            end
            if (valid !== v1 || pred !== last_pred || score !== last_score)
                $fatal(1, "FAIL protocol cycle=%0d valid got=%b expected=%b pred=%b expected=%b score=%0d expected=%0d",
                       checked_cycles, valid, v1, pred, last_pred, score, last_score);
            v1 = v0;
            sc1 = sc0;
            v0 = start;
            sc0 = golden(x1, x2, w1, w2, bias);
        end
        checked_cycles = checked_cycles + 1;
    end

    integer idx;
    integer seed = 32'h0000005d;
    initial begin
        repeat (4) @(negedge clk);
        rst = 0;
        // Stream many different samples without any gaps. Change weights every cycle.
        for (idx = 0; idx < 30; idx = idx + 1) begin
            @(negedge clk);
            start = 1;
            x1 = idx * 101 - 1515;
            x2 = idx * 37 - 777;
            w1 = idx * 211 - 3200;
            w2 = 2270 - idx * 99;
            bias = 1200 - idx * 101;
        end
        // Reset in flight: all previously accepted work must be cancelled.
        @(negedge clk);
        rst = 1;
        start = 1;
        @(negedge clk);
        rst = 0;
        start = 0;
        repeat (5) @(negedge clk);

        // Stress both signs and full input range, including -32768.
        for (idx = 0; idx < 350; idx = idx + 1) begin
            @(negedge clk);
            start = ((idx % 4) != 0);
            x1 = $random(seed);
            x2 = $random(seed);
            w1 = $random(seed);
            w2 = $random(seed);
            bias = $random(seed);
        end
        // Directed extremes: random testing alone does NOT guarantee these hit.
        @(negedge clk);
        start = 1;
        x1 = 16'sh8000; x2 = 16'sh8000;
        w1 = 16'sh8000; w2 = 16'sh8000; bias = 16'sh7fff;
        @(negedge clk);
        start = 1;
        x1 = 16'sh7fff; x2 = 16'sh8000;
        w1 = 16'sh8000; w2 = 16'sh7fff; bias = 16'sh8000;
        // Exact score=0: 424*16 + (-232)*(-112) + (-128)*256 = 0.
        @(negedge clk);
        start = 1;
        x1 = 16'sd16; x2 = -16'sd112;
        w1 = 16'sd424; w2 = -16'sd232; bias = -16'sd128;
        // Adjacent negative/positive scores check strict threshold > 0.
        @(negedge clk);
        start = 1; x1 = 16'sd15;
        @(negedge clk);
        start = 1; x1 = 16'sd17;
        repeat (6) @(negedge clk);
        start = 0;
        repeat (5) @(negedge clk);
        if (checked_predictions < 200)
            $fatal(1, "FAIL protocol: too few verified outputs");
        $display("PASS protocol: %0d checked cycles, %0d verified outputs", checked_cycles, checked_predictions);
        $finish;
    end

    initial begin
        #100000;
        $fatal(1, "FAIL protocol: timeout");
    end
endmodule
