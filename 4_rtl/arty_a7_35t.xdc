# Digilent Arty A7-35T: official Digilent A7-35 Master XDC clock assignment.
# FPGA part: xc7a35ticsg324-1L; onboard clock 100 MHz.
# Top-level module must be top_vio with a single input port named clk.
set_property -dict { PACKAGE_PIN E3 IOSTANDARD LVCMOS33 } [get_ports {clk}]
create_clock -name sys_clk_pin -period 10.000 -waveform {0 5} [get_ports {clk}]
