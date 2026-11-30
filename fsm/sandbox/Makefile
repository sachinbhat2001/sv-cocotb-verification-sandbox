SIM ?= verilator
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES += $(PWD)/seq_det_10_mealy.v
TOPLEVEL = seq_det_10_mealy
MODULE = test_seq_det_10_mealy

EXTRA_ARGS += --trace --trace-structs

include $(shell cocotb-config --makefiles)/Makefile.sim
