`timescale 1ns/1ps
// Kiểm tra wrapper top_vio với đúng năm phép thử sẽ nhập trên board (qua mô hình vio_0 giả lập):
// START giữ mức cao chỉ tạo một giao dịch, DONE giữ đến START kế tiếp, RST xóa DONE/score.
module tb_top_vio;
    reg clk = 0;
    always #5 clk = ~clk;
    top_vio dut (.clk(clk));

    integer so_valid = 0;
    always @(posedge clk) #1 if (dut.valid) so_valid = so_valid + 1;

    task thu(input signed [15:0] x1, input signed [15:0] x2,
             input signed [33:0] s, input p);
        integer truoc;
        begin
            truoc = so_valid;
            @(negedge clk);
            dut.u_vio.probe_out0 = x1;
            dut.u_vio.probe_out1 = x2;
            dut.u_vio.probe_out5 = 1;               // START 0 -> 1
            @(posedge clk) #1;
            if (dut.done !== 1'b0) $fatal(1, "FAIL: DONE khong xoa khi START moi");
            repeat (6) @(negedge clk);              // START vẫn giữ mức 1
            if (dut.done !== 1'b1 || dut.valid !== 1'b0) $fatal(1, "FAIL: DONE/VALID");
            if (so_valid != truoc + 1) $fatal(1, "FAIL: START giu cao tao %0d giao dich", so_valid - truoc);
            if (dut.score !== s || dut.pred !== p)
                $fatal(1, "FAIL: score=%0d mong doi=%0d, pred=%b mong doi=%b", dut.score, s, dut.pred, p);
            $display("  X1=%5d X2=%5d -> score=%7d pred=%b done=%b", x1, x2, dut.score, dut.pred, dut.done);
            dut.u_vio.probe_out5 = 0;
            repeat (2) @(negedge clk);
            if (dut.done !== 1'b1) $fatal(1, "FAIL: DONE khong duoc giu");
        end
    endtask

    // vio_vectors.mem do test.py sinh ra, cùng định dạng 124 bit với golden_vectors.mem:
    // Phòng khác, Phòng 1 (hai mẫu Test), sát biên âm, đúng biên, sát biên dương.
    reg [123:0] mem [0:4];
    integer k;
    initial begin
        $readmemh("vio_vectors.mem", mem);
        dut.u_vio.probe_out2 = mem[0][91:76];       // W1
        dut.u_vio.probe_out3 = mem[0][75:60];       // W2
        dut.u_vio.probe_out4 = mem[0][59:44];       // B
        dut.u_vio.probe_out6 = 1;                   // RST 1 -> 0
        repeat (3) @(negedge clk);
        dut.u_vio.probe_out6 = 0;
        for (k = 0; k < 5; k = k + 1)
            thu(mem[k][123:108], mem[k][107:92], mem[k][41:8], mem[k][4]);
        @(negedge clk) dut.u_vio.probe_out6 = 1;
        repeat (2) @(negedge clk);
        if (dut.done !== 1'b0 || dut.score !== 34'sd0 || dut.pred !== 1'b0) $fatal(1, "FAIL: RST");
        $display("PASS WiFi wrapper VIO: 5 phep thu, START/DONE va RST");
        $finish;
    end

    initial begin
        #10000;
        $fatal(1, "FAIL: qua thoi gian");
    end
endmodule
