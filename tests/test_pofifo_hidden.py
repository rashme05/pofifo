from __future__ import annotations

import os
import random
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ReadOnly, ReadWrite
from cocotb_tools.runner import get_runner


@cocotb.test()
async def fifo_random_test(dut):
    """Randomized FIFO test with rare edge-case triggering"""

    clock = Clock(dut.clk, 10, unit="ns")
    cocotb.start_soon(clock.start(start_high=False))

    # Reset
    dut.rst.value = 1
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    dut.din.value = 0

    for _ in range(3):
        await RisingEdge(dut.clk)

    dut.rst.value = 0
    await RisingEdge(dut.clk)

    assert dut.empty.value == 1
    assert dut.full.value == 0

    model = []
    read_active_last_cycle = False
    expected_val = None

    for cycle in range(200):

        await RisingEdge(dut.clk)
        await ReadWrite()

        wr = random.choice([0, 1, 1, 1])
        rd = random.choice([0, 0, 1])

        if random.randint(0, 9) == 0:
            wr = 1
            rd = 1

        val_to_write = random.randint(0, 255)

        full_before = int(dut.full.value)
        empty_before = int(dut.empty.value)

        dut.wr_en.value = wr
        dut.rd_en.value = rd
        dut.din.value = val_to_write

        await ReadOnly()

        if read_active_last_cycle:
            actual = int(dut.dout.value)
            assert expected_val == actual, (
                f"Cycle {cycle}: Expected {expected_val}, got {actual}"
            )

        if wr and (not full_before or rd):
            model.append(val_to_write)

        if rd and (not empty_before):
            if len(model) == 0:
                raise Exception(f"Cycle {cycle}: Model underflow!")

            expected_val = model.pop(0)
            read_active_last_cycle = True
        else:
            read_active_last_cycle = False


def test_fifo_runner():
    sim = os.getenv("SIM", "icarus")

    proj_path = Path(__file__).resolve().parent.parent
    sources = [proj_path / "sources/pofifo.sv"]

    runner = get_runner(sim)
    runner.build(
        sources=sources,
        hdl_toplevel="fifo",
        always=True,
        build_args=["-g2012"]
    )

    runner.test(
        hdl_toplevel="fifo",
        test_module="test_pofifo_hidden"
        )
