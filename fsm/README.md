# RTL Verification: Overlapping `10` Sequence Detector — Mealy FSM (`seq_det_10_mealy.v`)

An incremental Finite State Machine (FSM) design and verification exercise using **Verilog**, **Verilator** (C++ simulation compilation), **cocotb** (Python testbenches), and **GTKWave** (waveform analysis), automated via a `Makefile`.

## Methodology

* **Verilator:** Compiles Verilog RTL into a C++ simulation model (`sim_build/Vtop`) linked with `cocotb`'s VPI interface.
* **cocotb:** Drives synchronous reset and a serial bit stream while verifying combinational Mealy output behavior (`det = f(state, din)`) across simulation triggers (`Clock`, `RisingEdge`, and `Timer`).
* **GTKWave:** Inspects recorded signal transitions (`dump.vcd`) across `clk`, `rst`, `din`, `state`, `next_state`, and `det` to observe same-cycle detection on overlapping `10` sequences.

## RTL Design (`sandbox/seq_det_10_mealy.v`)

* **Inputs:** `clk` (1-bit positive-edge clock), `rst` (1-bit active-high synchronous reset), and `din` (1-bit serial input data stream)
* **Output:** `det` (1-bit active-high match indicator asserted when an overlapping `10` sequence occurs)
* **States:** `S0` (`1'b0`, idle / no `1` prefix matched) and `S1` (`1'b1`, `1` prefix matched)
* **Behavior:** Synchronous state register (`always @(posedge clk)`) with combinational next-state and Mealy output logic (`always @(*)`) where `det` asserts immediately in `S1` when `din == 1'b0`, transitioning to `S0` (or remaining in `S1` on `din == 1'b1` for overlapping detection)

```verilog
module seq_det_10_mealy (
    input  wire clk,
    input  wire rst,
    input  wire din,
    output reg  det
);
    localparam [0:0] S0 = 1'b0; // Idle (no '1' prefix yet)
    localparam [0:0] S1 = 1'b1; // Seen '1'

    reg state, next_state;

    // 1. State Register (synchronous active-high reset)
    always @(posedge clk) begin
        if (rst) begin
            state <= S0;
        end else begin
            state <= next_state;
        end
    end

    // 2. Next-State & Mealy Output Logic
    always @(*) begin
        next_state = state;
        det        = 1'b0;

        case (state)
            S0: begin
                if (din) begin
                    next_state = S1;
                end else begin
                    next_state = S0;
                end
            end

            S1: begin
                if (din) begin
                    next_state = S1; // Overlapping: still ending in '1'
                    det        = 1'b0;
                end else begin
                    next_state = S0; // Saw '10'
                    det        = 1'b1;
                end
            end

            default: begin
                next_state = S0;
                det        = 1'b0;
            end
        endcase
    end
endmodule
```
## cocotb Testbench (`sandbox/test_seq_det_10_mealy.py`)

* **Clock & Reset Driving:** Starts a periodic clock on `clk` and drives synchronous `rst` assertion and deassertion aligned to rising clock edges.
* **Sequence & Overlap Checks:** Feeds a serial bit stream (`[1, 1, 0, 1, 0, 0]`) to verify `det` assertions on overlapping `10` occurrences without requiring an extra state.
* **Timing & Assertions:** Uses cocotb triggers (`Clock`, `RisingEdge`, `Timer`) to settle combinational Mealy outputs after driving `din` and asserts observed `det` values against expected outputs at each step.

## Build & Simulation (`sandbox/Makefile`)

* **Simulator & DUT Configuration:** Configures `SIM ?= verilator`, `TOPLEVEL_LANG ?= verilog`, `VERILOG_SOURCES += $(PWD)/seq_det_10_mealy.v`, and `TOPLEVEL = seq_det_10_mealy`.
* **Test & Trace Flags:** Sets `MODULE = test_seq_det_10_mealy`, enables `--trace --trace-structs` via `EXTRA_ARGS`, and runs the simulation flow via `make`.
* **Artifact Cleanup:** Uses `make clean` to clear generated simulation build artifacts (`sim_build/`, `dump.vcd`, `results.xml`) between runs.

## Waveform Inspection (`GTKWave`)

* **Opening the Dump:** Launches `gtkwave dump.vcd &` from `sandbox/` after `make` completes to inspect cycle-by-cycle transitions.
* **Signal Setup & Timing Check:** Adds `clk`, `rst`, `din`, `state`, `next_state`, and `det` from `seq_det_10_mealy` to the wave viewer, zooming to fit to verify `det` pulses when `din` transitions from `1` to `0` out of state `S1`.

![GTKWave Mealy Sequence Detector Waveform](docs/fsm_melay.png)