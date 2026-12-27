`timescale 1ns/1ps
// So sánh RTL với mô hình Q8.8 của Python trên TOÀN BỘ 400 mẫu Test.
// Lượt 1: từng mẫu một (START rồi nghỉ 2 chu kỳ).  Lượt 2: 400 mẫu liên tiếp, 1 mẫu/chu kỳ.
// Mỗi dòng golden_vectors.mem (124 bit): X1 X2 W1 W2 B score pred nhãn.
module tb_wifi_golden;
    localparam integer N = 400;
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

    reg [123:0] mem [0:N-1];
    integer i, luot, checked = 0, dung_nhan = 0, chu_ky = 0, bat_dau = 0, ket_thuc = 0;
    wire [123:0] g = mem[checked % N];          // vector đang chờ kết quả

    task nap(input integer k);
        begin
            {x1, x2, w1, w2, bias} = mem[k][123:44];
            start = 1;
        end
    endtask

    always @(posedge clk) begin
        chu_ky = chu_ky + 1;
        #1;
        if (valid) begin
            if (score !== $signed(g[41:8]) || pred !== g[4])
                $fatal(1, "FAIL vector %0d: score=%0d mong doi=%0d, pred=%b mong doi=%b",
                       checked, score, $signed(g[41:8]), pred, g[4]);
            if (checked < N && pred === g[0]) dung_nhan = dung_nhan + 1;
            checked = checked + 1;
            ket_thuc = chu_ky;
        end
    end

    initial begin
        $readmemh("golden_vectors.mem", mem);
        repeat (4) @(negedge clk);
        rst = 0;
        for (i = 0; i < N; i = i + 1) begin
            @(negedge clk) nap(i);
            @(negedge clk) start = 0;
            @(negedge clk);
        end
        repeat (4) @(negedge clk);
        if (checked != N) $fatal(1, "FAIL luot 1: chi nhan %0d ket qua", checked);
        $display("PASS WiFi golden, tung mau: %0d/%0d vector khop", checked, N);
        $display("     Du doan dung nhan that: %0d/%0d", dung_nhan, N);

        for (i = 0; i < N; i = i + 1) begin
            @(negedge clk) nap(i);
            if (i == 0) bat_dau = chu_ky;
        end
        @(negedge clk) start = 0;
        repeat (4) @(negedge clk);
        if (checked != 2 * N) $fatal(1, "FAIL luot 2: chi nhan %0d ket qua", checked - N);
        $display("PASS WiFi golden, lien tiep: %0d/%0d vector khop trong %0d chu ky",
                 checked - N, N, ket_thuc - bat_dau);
        $finish;
    end

    initial begin
        #100000;
        $fatal(1, "FAIL: qua thoi gian");
    end
endmodule
