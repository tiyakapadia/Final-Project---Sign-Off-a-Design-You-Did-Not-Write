"""env/gate_env.py: driver, monitor, and scoreboard for secure_gate."""
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

EXPECTED_KEY = 0xA5A51234


class GateEnv:
    def __init__(self, dut):
        self.dut = dut
        self.count = 0
        self.watch = None
        self.watch_reset = None        # optional: set to coverage.sample_reset
        self.steps = 0
        self._clk_started = False

    async def reset(self):
        d = self.dut
        if not self._clk_started:
            cocotb.start_soon(Clock(d.clk, 10, units="ns").start())
            self._clk_started = True
        d.key.value = 0
        d.data_in.value = 0
        d.rst_n.value = 0
        if self.watch_reset:
            self.watch_reset(True)
        for _ in range(3):
            await RisingEdge(d.clk)
        await FallingEdge(d.clk)
        d.rst_n.value = 1
        self.count = 0

    async def reset_mid_run(self):
        """Assert active-low reset mid-traffic and verify count clears to 0."""
        d = self.dut
        d.rst_n.value = 0
        if self.watch_reset:
            self.watch_reset(True)
        await RisingEdge(d.clk)
        await Timer(1, units="ns")
        self.count = 0
        assert int(d.access_count.value) == 0, (
            f"mid-run reset failed: access_count={int(d.access_count.value)}, expected 0"
        )
        await FallingEdge(d.clk)
        d.rst_n.value = 1

    async def step(self, key, data):
        """Drive key & payload, check combinational outputs, then check sequential count."""
        d = self.dut
        d.key.value = key
        d.data_in.value = data
        await Timer(1, units="ns")

        right = (key == EXPECTED_KEY)
        unlocked = int(d.unlocked.value)
        out = int(d.data_out.value)

        # Contract 1: unlock iff key matches
        assert unlocked == int(right), (
            f"step {self.steps}: key {key:#010x}: unlocked={unlocked}, expected {int(right)}"
        )

        # Contract 2: pass payload when unlocked, else 0
        want = data if right else 0
        assert out == want, (
            f"step {self.steps}: key {key:#010x}: data_out={out:#04x}, expected {want:#04x}"
        )

        count_before = self.count      # model count before this transaction's edge

        await RisingEdge(d.clk)
        if right:
            self.count = (self.count + 1) % 256
        await Timer(1, units="ns")

        # Contract 3: count increments on unlocked posedge
        got = int(d.access_count.value)
        assert got == self.count, (
            f"step {self.steps}: access_count={got}, expected {self.count}"
        )

        # Monitor hook for functional coverage: sample(key, data_in, unlocked,
        # data_out, count_before, count_after) after the transaction is checked.
        if self.watch:
            self.watch(key, data, unlocked, out, count_before, self.count)

        await FallingEdge(d.clk)
        self.steps += 1
