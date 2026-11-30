import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


@cocotb.test()
async def test_seq_det_10_mealy(dut):
    """Verify overlapping '10' detection in a Mealy FSM."""
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    # Synchronous reset
    dut.rst.value = 1
    dut.din.value = 0
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    dut.rst.value = 0

    # Stream: 1, 1, 0, 1, 0 -> matches '10' on index 2 and index 4
    stream = [1, 1, 0, 1, 0, 0]
    expected_det = [0, 0, 1, 0, 1, 0]

    for idx, (bit, exp) in enumerate(zip(stream, expected_det)):
        # Drive input just after a rising edge so combinational Mealy logic settles before next edge
        await Timer(2, unit="ns")
        dut.din.value = bit
        await Timer(2, unit="ns")

        actual = int(dut.det.value)
        dut._log.info(f"Step {idx}: din={bit} -> det={actual} (expected {exp})")
        assert actual == exp, f"Mismatch at step {idx}: got {actual}, expected {exp}"

        await RisingEdge(dut.clk)
