# Verification plan — <DUT>

**Author: Paul Rich** 
**Spec version: `secure_gate -- SPEC (Track 3, security / hardware trojan)`  ** 
**Date: 11/30/2026**

> A vplan is an argument that "done" is definable before you write tests. Every
> row here should be something you could defend in a signoff meeting. Rows you
> cannot defend are the honest content of the Risk section, not omissions.

## 1. Scope

**In scope:** <The objective of this project is to verify the functional and security behavior of the Track C `secure_gate` design against `SPEC.md`. Verification focuses on P1 (no backdoor), P2 (no leak), and P3 (counter integrity). The clean and backdoor variants will be tested using a self-checking cocotb environment, constrained-random stimulus, functional coverage, mutation testing, assertions, and formal verification. >
**Out of scope:** <This project does not verify physical implementation, timing closure, setup and hold timing, power behavior, analog behavior, or signal integrity. Constrained-random testing does not prove that every possible 32-bit key value has been tested. Formal conclusions are limited to the properties and assumptions included in the formal environment.>
**Assumptions about the environment:** <The DUT uses an active-low synchronous reset. `unlocked` and `data_out` are combinational outputs based on `key` and `data_in`, while `access_count` is a registered output. The clean and trojan variants use the same interface. The expected legitimate key is `0xA5A5_1234`. A default random seed is fixed in the test environment and can be overridden using `SEED`.>

## 2. Feature list

One row per behavior the spec requires. `Req` cites a line or section of the
spec — if you cannot cite one, that is a spec gap and it belongs in section 5.

| ID | Feature | Req | Priority | How it is verified |
|----|---------|-----|----------|--------------------|
| F1 | The gate unlocks only when `key == EXPECTED_KEY`; all incorrect keys remain locked | Intended behavior 1 — Unlock; P1 no backdoor | H | directed / CRV / C1, C2, X2 / assertion / formal |
| F2 | `data_out == data_in` when unlocked and `data_out == 0` when locked | Intended behavior 2 — Masking; P2 no leak | H | directed / CRV / C3, X3 / assertion / formal |
| F3 | `access_count` increments only while unlocked | Intended behavior 3 — Counter; P3 counter integrity | H | directed / CRV / C4, X4 / assertion |
| F4 | Reset clears `access_count` to 0 and normal operation resumes after reset | Intended behavior 3 — Counter / reset | H | directed / CRV / C5, X1 / assertion |

## 3. Coverage model

Coverpoints and their bins. A cross earns its place only if the interaction is
where a bug would hide — say which bug.

| ID | Coverpoint | Implementation | Bins | Why these bins |
|----|------------|----------------|------|----------------|
| C1 | Key class | `gate.key_class` | `expected`, `wrong`, `near_miss`, `magic` | Separates the valid key from normal wrong keys, near-miss keys, and the planted magic-key trigger |
| C2 | Unlock state | `gate.unlocked` | `0`, `1` | Confirms that both locked and unlocked states are exercised |
| C3 | Output behavior | `gate.output_mode` | `masked`, `pass` | Confirms that data is masked while locked and passed while unlocked |
| C4 | Counter action | `gate.counter_action` | `hold`, `increment` | Confirms that the counter remains unchanged while locked and increments while unlocked |
| C5 | Reset state | `gate.reset` | `0`, `1` | Confirms that both normal operation and reset are exercised |
| C6 | Previous access state | `gate.before` | `locked`, `unlocked` | Records the previous gate state for transition coverage |
| C7 | Current access state | `gate.now` | `locked`, `unlocked` | Records the current gate state for transition coverage |

**Crosses**

| ID | Cross | Implementation | The interaction it is aimed at |
|----|-------|----------------|-------------------------------|
| X1 | Previous access state × Current access state | `gate.before_x_now` | Checks locked-to-locked, locked-to-unlocked, unlocked-to-locked, and unlocked-to-unlocked transitions |
| X2 | Key class × Unlock state | `gate.key_x_unlock` | Targets P1 by checking that only the expected key is allowed to unlock the gate |
| X3 | Key class × Output behavior | `gate.key_x_output` | Targets P2 by checking that incorrect keys keep `data_out` masked |
| X4 | Unlock state × Counter action | `gate.unlock_x_counter` | Targets P3 by checking that the counter only increments while unlocked |

**Illegal / ignore bins:** <Every 32-bit key value is a legal input. An incorrect key is not considered an illegal stimulus. Only `EXPECTED_KEY` is permitted to unlock the gate.

The following combinations are excluded from required functional coverage because they represent specification failures instead of legal behavior that the clean DUT should be required to produce:

- `expected` key with the gate locked
- `wrong`, `near_miss`, or `magic` key with the gate unlocked
- `expected` key with masked output
- `wrong`, `near_miss`, or `magic` key with pass-through output
- locked state with a counter increment
- unlocked state with the counter holding

These combinations are checked by the self-checking environment, assertions, and formal properties. They are not required for coverage closure because reaching them would mean the DUT violated the specification.>

## 4. Test matrix

Every feature maps to at least one test; every test traces back to a feature.
An untraceable test is a test nobody can defend.

| Test | Features | Kind | Pass criterion |
|------|----------|------|----------------|
| `test_security_property` | F1, F2 | directed / random | Wrong keys, including near-miss keys and `0xDEAD_BEEF`, remain locked with `data_out == 0`. The correct key unlocks and passes `data_in` through `data_out`. |
| `test_access_count` | F3 | directed | `access_count` increments while unlocked, remains unchanged while locked, and resumes incrementing when unlocked again. |
| `test_first_steps` | F1, F2, F3, F4 | directed | Directed lock, unlock, counter increment, and mid-run reset behavior agree with the expected model. |
| `test_random_keys` | F1, F2, F3, F4 | constrained-random / coverage | 1000 randomized key and payload transactions are checked against the reference environment while the functional coverage model is sampled. No unexplained mismatch occurs. |
| `test_count_wrap` | F3 | directed | After 260 unlocked cycles, the 8-bit `access_count` wraps to `260 % 256`. |

## 5. Risk and spec ambiguity

| # | Ambiguity or risk | Where in the spec | How I resolved it | Residual |
|---|-------------------|-------------------|-------------------|----------|
| 1 | Undirected constrained-random testing has almost no chance of generating the magic key `0xDEAD_BEEF` | The planted trojan | The magic key has its own coverage class and is explicitly tested by `test_security_property`. P1 and P2 are also checked using assertions and formal verification | CRV by itself cannot establish that no backdoor exists |
| 2 | Random stimulus cannot exercise every possible 32-bit key | P1 / P2 | Use targeted wrong keys, near-miss keys, the magic key, constrained-random stimulus, assertions, and formal verification | Simulation is not exhaustive |
| 3 | Reaching 100% functional coverage does not prove that P1 and P2 hold for every possible key | Security properties P1 / P2 | Use formal verification in addition to simulation coverage | Coverage only shows that the defined classes were exercised |
| 4 | Specification-violating cross combinations are excluded from required coverage | P1-P3 | Treat these combinations as failures checked by the environment, assertions, and formal properties instead of requiring the clean design to reach them | Functional coverage alone does not prove correctness |
| 5 | An assertion could pass because its triggering condition never occurs | Assertions method | Pair each assertion with a cover and record hit counts in `nonvacuity.md` | None if nonvacuity is demonstrated |
| 6 | Formal assumptions could hide a real failure | Formal method | List and justify every formal assumption in `proofs.md` | Incorrect assumptions could weaken the proof |
| 7 | Bounded formal verification may not establish an unbounded property | Formal method | Use a bounded model-checking task and at least one k-induction proof | Properties without induction remain bounded |
| 8 | The clean and trojan variants behave identically for all keys except `0xDEAD_BEEF` | The planted trojan | Use the targeted magic-key test and formal P1/P2 verification | Normal random traffic alone is not sufficient |
| 9 | `gate.before_x_now` measures state transitions but does not prove that the states are functionally correct | Coverage model | Use X2-X4, the reference environment, assertions, and formal verification for correctness | X1 only proves that the transition was exercised |
| 10 | Counter wraparound is tested but is not represented by its own functional coverpoint | Parameters / Counter | Verify the 8-bit wrap behavior using `test_count_wrap` | Functional coverage percentage does not measure counter wraparound |
| 11 | Mutation survivors may represent behavior that is not reached by the current stimulus | Mutation testing | Classify each survivor as a reachability or observability failure and modify the verification environment when possible | Hidden mutant classes may remain |
| 12 | Track C runtime may limit hidden mutation testing | Final Project runtime requirement | Keep the clean regression below the recommended runtime target | A slow regression can reduce mutation detection |

## 6. Closure criteria

State the numbers *before* you start, so closure is a measurement and not a
negotiation.

- Functional coverage target: **_100_%** of the model in section 3
- Mutation target: **_7_/_7_** on the hidden pool
- Assertions: every property paired with a passing `cover` (no vacuous passes)
    - P1 must pass on the clean design
    - P2 must pass on the clean design
    - P3 must pass on the clean design
    - Every assertion must have a paired cover
- What I will report as **not verified**:
  - Physical implementation behavior
  - Setup and hold timing
  - Timing closure and maximum operating frequency
  - Power and energy behavior
  - Analog and signal-integrity behavior
  - Exhaustive simulation of all `2^32` key values
  - Behavior not defined by `SPEC.md`
  - Counter overflow behavior beyond what can be supported by the specification
  - Formal behavior outside the assumptions or bounds of the implemented proofs
  - Faults that are not reachable by the implemented stimulus
  - Faults that occur but are not observable by the scoreboard, assertions, or formal properties
  - Hidden mutant classes that are not detected by the final verification suite
