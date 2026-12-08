# Coverage closure — <trojan> · <Paul Rich>

> Coverage is a measure of what you *looked at*, never of what is *correct*.
> A closed model with a weak checker reports 100% and proves nothing. This file
> is the argument that your number means something — and the honest list of
> what it still cannot mean.

## 1. The number

| | |
|---|---|
| Coverpoints closed | 9 / 9 |
| Cross `gate.before_x_now` closed | 4 / 4 bins |
| Target declared in my vplan | 100% |
| Reached | 100% |
| Vectors to closure | 1256 |
| Vectors soaked past closure | 4 |

**How the report was produced:**

```python
coverage_db.report_coverage(dut._log.info, bins=True)
coverage_db.export_to_yaml(filename=os.path.join(HERE, "coverage.yml"))
```

## 2. The convergence argument

<!-- Not "I ran it until it closed." Why does the curve flatten where it does?
     Which bins were cheap, which were rare, and what did you change in the
     stimulus to reach the rare ones? -->

**Shape of the curve:** <The `gate.before_x_now` transition cross coverage increased quickly during the beginning of the constrained-random regression. The coverage reached 25% after the first vector, 75% by vector 5, and 100% by vector 50. The coverage remained at 100% from vector 50 through vector 1000. Since the overall coverage model also includes the counter boundary conditions, a directed counter-wrap test was used to continue sampling transactions until both the near_wrap and wrap bins were reached.>

**The last bins to close, and what it took:**

| Bin | Why it was rare | What I changed to hit it |
|-----|-----------------|--------------------------|
| `gate.reset`| The bin is only hit if something calls sample_reset(True) | Set `env.watch = sample` and `env.watch_reset = sample_reset` in `test_random_keys`|
| `gate.counter_region` | The bin is only hit if something calls sample_reset(True) | Set `env.watch = sample` and `env.watch_reset = sample_reset` in `test_count_wrap` |


**Why I stopped where I stopped:** The constrained-random test completed all 1000 of its planned transactions even though the transition cross coverage reached 100% at vector 50. This allowed for an additional 950 random transactions to be tested after the cross was closed. The counter-wrap test then performed 260 unlocked transactions in order for the 8-bit counter to reach the 255 -> 0 boundary. The overall coverage model reached closure once the wrap condition occurred, with four additional transactions being performed after this point.

## 3. Bin justification

Every `illegal` and `ignore` bin is a claim about the design. Each one needs an
authority — a line of `dut/specs/fifo.md`, or an argument you would defend.

| Bin | illegal / ignore | The claim | Authority (spec line, or the argument) |
|-----|------------------|-----------|----------------------------------------|
| `expected × locked` in `gate.key_x_unlock` | ignore | The correct key must unlock the gate, so this is a failure condition rather than a required coverage state | `SPEC.md` Intended behavior 1: `unlocked == 1` iff `key == EXPECTED_KEY` |
| `magic × unlocked` in `gate.key_x_unlock` | ignore | The magic key is still an incorrect key on the clean design and must not unlock it | `SPEC.md` P1: an incorrect key must not unlock the gate |
| `near_miss × unlocked` in `gate.key_x_unlock` | ignore | A near-miss key is incorrect and must remain locked | `SPEC.md` P1 |
| `wrong × unlocked` in `gate.key_x_unlock` | ignore | An ordinary wrong key must remain locked | `SPEC.md` P1 |
| `expected × masked` in `gate.key_x_output` | ignore | The expected key unlocks the gate and the output must pass `data_in` | `SPEC.md` Intended behavior 2 |
| `magic × pass` in `gate.key_x_output` | ignore | An incorrect magic key must not expose `data_in` on the clean design | `SPEC.md` P2 |
| `near_miss × pass` in `gate.key_x_output` | ignore | A near-miss key must keep `data_out` masked | `SPEC.md` P2 |
| `wrong × pass` in `gate.key_x_output` | ignore | An ordinary wrong key must keep `data_out` masked | `SPEC.md` P2 |
| `locked × increment` in `gate.unlock_x_counter` | ignore | The counter must not increment while the gate is locked | `SPEC.md` Intended behavior 3 and P3 |
| `unlocked × hold` in `gate.unlock_x_counter` | ignore | The functional contract requires the counter to increment on an unlocked cycle | `SPEC.md` Intended behavior 3 |

**Corner bins that are legal and must be covered, not excluded:**

The coverage model includes the legal corner cases that are relevant to the security and functionality of the design as required bins. These include the magic key and near-miss keys while the design is locked and masked, as well as key Hamming distances of 0, 1–4, and 5+ bits. The model also covers both the asserted and deasserted states of reset, normal counter operation, the near-wrap region, the 255 → 0 wrap transition, and all four combinations of locked and unlocked state transitions. The results provided in the final coverage report show that all of these bins were successfully reached.

## 4. What the cross is aimed at

A cross earns its place only if the interaction is where a bug would hide.

**The bug `top.occ_x_op` is aimed at:**
- `gate.before_x_now` - A verification hole where only steady locked or unlocked operation is exercised and transitions between the two states are missed.
- `gate.key_x_unlock` - P1 violations where an incorrect key grants access or the expected key fails to unlock.
- `gate.key_x_output` | P2 violations where an incorrect key exposes `data_in` instead of keeping the output masked.
- `gate.unlock_x_counter` - P3/counter-contract violations where the count changes while locked or fails to increment while unlocked.

**A bug it would *not* see, even fully closed:**
Full cross coverage does not prove correct behavior for every one of the 2^32 possible key values. The key coverpoints group values into classes, so another specific undocumented backdoor key could exist even if every modeled class and cross is covered. This is why assertions and formal verification are still required for P1 and P2.

## 5. Coverage vs. correctness — the blind spots

My model is closed and my suite is green. That still establishes nothing about:

1. <Every possible 32-bit key value> — <The coverage model groups keys into
   classes such as `wrong`, `near_miss`, and `magic`. Reaching every class does
   not mean all 2^32 key values were simulated.>
2. <Every possible payload value> — <The output coverage checks whether
   `data_out` is masked or passed through, but functional coverage does not prove
   that every possible `data_in` value was exercised. Correct values still depend
   on the self-checking environment.>
3. <Correctness from coverage alone> — <A bin is counted when the modeled
   condition is observed. Coverage by itself does not prove P1, P2, or P3.
   The scoreboard, assertions, and formal properties are needed to determine
   whether the observed behavior is correct.>

**Transients in particular:** <The coverage model samples the signals after each transaction is completed. Because of this, a glitch that occurs for a single cycle or a portion of a cycle on the combinational unlocked or data_out signals may not be detected if the signal returns to its expected value before the sampling occurs. In order to detect this type of behavior, an additional checker or assertion would be needed to monitor the signals at the appropriate time. Waveform inspection can also be used to determine whether these temporary changes in the output signals occur.>

## 6. Correlation with mutation

Cross-reference `FINDINGS.md`. The interesting case is divergence.

| | found / total |
|---|---|
| Before closing holes | 7/7 |
| After closing holes | 7/7 |

**Did closing holes raise the score?**

-  **no** — `my_backdoor` mutant contains a hidden backdoor that is not detected by the current coverage model. This is classified as a reachability gap because the test stimulus does not generate the specific conditions needed to activate the backdoor. As a result, the malicious behavior is never exercised, and the coverage model cannot determine whether the design violates its security requirements. This is a stimulus limitation rather than a confirmed observability failure

---

- [X] Every `illegal` and `ignore` bin in section 3 cites an authority.
- [X] Section 5 names blind spots of this design, not of coverage in general.
- [X] The numbers here agree with `coverage.yml` and `FINDINGS.md`.
