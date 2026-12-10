# AI Log — Final Project

**Name:** Tiya Kapadia
**Section:** EEE 4701
**Week:** 16 
**Autonomy tier:** self-directed 
**Assistant used:** <generative AI assistant, <12 2026>>

---

## 1. Task

**Prompt (verbatim):**

```text
Help me scaffold env/gate_env.py with a clock generator, reset, mid-run reset, and cycle-by-cycle contract scoreboard for secure_gate, plus test_final.py with SEED override and Verilator lint_waivers.vlt.
Follow up(s):
Why is SEED=0xC0FFEE failing to parse in Python int(os.environ.get(...))?
How do I waive DECLFILENAME in lint_waivers.vlt without triggering EOFNEWLINE?
```

---

## 2. Before

**Prediction 1 —**  Checks access_count before the rising clock edge instead of after RisingEdge(clk), causing off-by-one scoreboard failures on every unlocked cycle.
*Evidence that would show it:* <GateEnv.step() asserting access_count == self.count in the same combinational Timer(1, "ns") block as unlocked and data_out.

**Prediction 2 —** Parses os.environ.get("SEED", "0xC0FFEE") with int(..., 10) or omits base 0, raising a ValueError on hex seeds like 0xC0FFEE and 0x1234.
*Evidence that would show it:* ValueError: invalid literal for int() with base 10: '0xC0FFEE' when running make SIM=icarus.

**Review criteria I am checking against:**

1. GateEnv.step() checks combinational outputs (unlocked, data_out) before RisingEdge(clk) and sequential access_count (with 8-bit % 256 rollover) after RisingEdge(clk).
2. reset() and reset_mid_run() clear access_count to 0 and synchronize self.count = 0.
3. test_final.py defaults to SEED=0xC0FFEE and accepts hex or decimal SEED= environment overrides.
4. Makefile runs both test_smoke and test_final cleanly under Icarus Verilog.
5. lint_waivers.vlt waives only DECLFILENAME on secure_gate_clean.sv and secure_gate_trojan.sv with zero remaining Verilator warnings.
6. All 5 tests pass on clean RTL and catch 7/7 released mutants.

---

## 3. After

**Raw output:**

```text
TESTS=5 PASS=5 FAIL=0 SKIP=0  15002.00 ns  17.08 s
==== found/total = 7/7  =  100.0%  (threshold 90%) ====
verilator --lint-only -Wall --top-module secure_gate lint_waivers.vlt secure_gate_clean.sv secure_gate_trojan.sv -> 0 warnings, 0 errors

```

**The number:** <7/7, 100%>

**Against each prediction:**

**Against each prediction:**

| # | Predicted | Observed | Verdict |
|---|-----------|----------|---------|
| 1 | Checks `access_count` before `RisingEdge(clk)`, causing off-by-one failures | Two-phase check separated combinational assertions (`+1 ns`) from `RisingEdge(clk)` + `Timer(1, "ns")` counter check, passing all 1,260+ cycles. | refuted |
| 2 | Fails to parse hex `SEED=0xC0FFEE` due to missing base `0` in `int()` | Initial draft used default base 10 and threw `ValueError`; fixed to `int(os.environ.get("SEED", "0xC0FFEE"), 0)` and verified with `SEED=0x1234`. | confirmed |


---

## 4. Takeaway

**The class of failure (or of success):** Separation of combinational vs. sequential sampling phases in a cocotb scoreboard, along with exact tool/environment configuration (hex seed parsing and Verilator EOFNEWLINE formatting). Separating combinational checks (unlocked, data_out) before the clock edge from registered checks (access_count) after the clock edge prevented race conditions, while testing SEED overrides and verilator -Wall immediately caught subtle Python/lint formatting bugs.

**Where it connects:** his connects directly to cycle-accurate verification modeling, simulation timing semantics in cocotb, and static lint sign-off discipline. A self-checking testbench is only reliable when its sampling edges match the RTL's combinational versus sequential boundaries and when waivers are narrowly scoped to documented spec exceptions.d.

**What I would change in how I framed the request:**  would specify up front that SEED must accept base-0 hex strings (0xC0FFEE), that GateEnv needs watch and watch_reset callback hooks for external coverage sampling, and that lint_waivers.vlt must end with a trailing newline for Verilator -Wall.

---

## Disclosure

- [X] Every prompt above is verbatim and complete.
- [X] I have marked every edit I made to the generated output.
- [X] The tool is described by class, not by product name.
- [X] Section 2 was written before the prompt was sent.
