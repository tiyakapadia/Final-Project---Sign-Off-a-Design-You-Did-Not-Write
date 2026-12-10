# Contributions — <team name> · <track>

**Members:** Tiya Kapadia ti506075 · Paul Rich pa630816· Jason Ralph ja979835
**Repo:** [(https://github.com/tiyakapadia/Project-1)]
**Track:** C — Hardware Security and Trust Verification
**Last updated:** 12/09/26 · **through milestone:** M4

---

## How to read this file

Each milestone section lists what each member owned, with the commits, files, or
tags that show it. "Helped with the testbench" is not a contribution record.
"Wrote the constrained-random sequence and its coverage bins — `tb/seq_rw.py`,
commits `a1b2c3d`..`e4f5g6h`" is.

Work that is genuinely shared gets its own row and says how it was shared
(pairing, review, a split you can describe). Do not inflate, and do not
flatten real differences into a polite fiction — an honest record of an uneven
milestone reads far better than a uniform one nobody believes.

---

## M1 — Plan & Baseline Environment

| Member | What they owned | Evidence (commits / files / PRs) | Approx. share |
|--------|-----------------|----------------------------------|--------------:|
| Tiya Kapadia | Driver, monitor, and cycle-by-cycle contract scoreboard (`GateEnv`), plus `Makefile` setup | `env/gate_env.py`, `test_final.py`, `Makefile` | 34% |
| Paul Rich | Verification plan authorship and `SPEC.md` feature/property traceability (`F1`–`F4`, `P1`–`P3`) | `vplan.md` | 33% |
| Jason Ralph | Initial `pyvsc` transaction structuring and baseline smoke/mutation verification | `env/stimulus.py`, `mutants_released.yaml` | 33% |

**Shared or paired work:**
For the most part, we all worked individually on our own setup pieces.

**What slipped, and who picked it up:**
Some initial environment and path confusion (`PYTHONPATH` and `MODULE` spacing in `Makefile`), fixed during baseline setup.

---

## M2 — Constrained-Random Stimulus & Reset Handling

| Member | What they owned | Evidence (commits / files / PRs) | Approx. share |
|--------|-----------------|----------------------------------|--------------:|
| Tiya Kapadia | Mid-traffic reset handling (`reset_mid_run`) and `SEED` override reproducibility | `env/gate_env.py`, `test_final.py` | 33% |
| Paul Rich | Reset and coverage hook integration into the simulation loop | `env/gate_env.py`, `test_final.py` | 33% |
| Jason Ralph | 5-class constrained-random key constraints (`RIGHT`, `NEAR`, `LOW16`, `HIGH16`, `OTHER`) and offline probe | `env/stimulus.py`, `probe.py`, `probe_output.txt` | 34% |

**Shared or paired work:**
Integrating `KeyTxn` into `test_random_keys` and verifying `SEED=0xC0FFEE` vs. `SEED=0x1234` behavior.

**What slipped, and who picked it up:**
Uniform 32-bit random keys missed near-miss comparator bugs (`key_compare_low16`); Jason fixed this by adding targeted near-miss bit-flip classes and verifying them with `probe.py`.

**Changes to the division of labor since M1, and why:**
The initial split of labor was kept the same, with each member expanding their respective layer.

---

## M3 — Coverage Closure & Custom Mutation Suite

| Member | What they owned | Evidence (commits / files / PRs) | Approx. share |
|--------|-----------------|----------------------------------|--------------:|
| Tiya Kapadia | Verilator lint verification, waiver configuration, and `README.md` reproducibility docs | `lint_waivers.vlt`, `lint.log`, `README.md` | 33% |
| Paul Rich | 36-bin functional coverage model (9 coverpoints, 4 crosses) and coverage closure analysis | `env/coverage.py`, `coverage.yml`, `curve.csv`, `closure.md` | 34% |
| Jason Ralph | 13-mutant custom fault suite and 8-bit counter rollover test (`test_count_wrap`) | `mutants_mine_final.yaml`, `test_final.py` | 33% |

**Shared or paired work:**
Wiring `env.watch` and `env.watch_reset` across `test_random_keys` and `test_count_wrap` to close all 36 coverage bins.

**What slipped, and who picked it up:**
We didn't have any slips during this stage.

**Changes to the division of labor since M2, and why:**
None; each member stayed on their assigned verification component.

---

## M4 — Survivor Analysis, Strategies & Final Sign-Off

| Member | What they owned | Evidence (commits / files / PRs) | Approx. share |
|--------|-----------------|----------------------------------|--------------:|
| Tiya Kapadia | Report section compilation, GitHub repo integration, and Gradescope zip packaging | `REPORT.pdf`, `CONTRIBUTIONS.md` | 33% |
| Paul Rich | Survivor classification (reachability vs. observability) and residual-risk documentation | `FINDINGS.md`, `REPORT.pdf` | 33% |
| Jason Ralph | Verification strategy write-up and custom mutation log analysis | `strategies.md`, `REPORT.pdf` | 34% |

**Shared or paired work:**
Writing the final sign-off report, running full regression and mutation checks (`7/7` released, `12/13` custom), and reviewing deliverables.

**What slipped, and who picked it up:**
We didn't have any slips during final sign-off.

---

## Whole-project summary

| Member | Principal contributions (all four milestones) | Overall share |
|--------|-----------------------------------------------|--------------:|
| Tiya Kapadia | Self-checking environment (`env/gate_env.py`), `SEED` override, Verilator lint/waivers, `README.md`, repo integration, and report compilation | 33% |
| Paul Rich | `vplan.md`, 36-bin functional coverage model (`env/coverage.py`, `coverage.yml`), `closure.md`, and `FINDINGS.md` | 34% |
| Jason Ralph | 5-class PyVSC constraints (`env/stimulus.py`), `probe.py`, 13-mutant custom suite (`mutants_mine_final.yaml`), and `strategies.md` | 33% |

**The three things this team did that we would each defend in an interview:**

1. Implementing a cycle-by-cycle contract scoreboard (`GateEnv`) verifying key matching, data masking, and 8-bit counter rollover every clock cycle.
2. Designing targeted PyVSC key classes (`NEAR`, `LOW16`, `HIGH16`) and validating them offline with `probe.py` to catch single- and multi-bit comparator bugs.
3. Achieving a 100% kill rate (`7/7`) on the released pool and `12/13` (`92.3%`) on our custom fault suite while isolating the remaining backdoor (`my_backdoor`) as a reachability gap.

---

## Non-code contributions

| Member | Contribution | Where it shows |
|--------|--------------|----------------|
| Tiya Kapadia | Repo management, lint waiver justification, and reproducibility documentation | `README.md`, `lint_waivers.vlt`, `CONTRIBUTIONS.md`, `REPORT.pdf` |
| Paul Rich | Spec archaeology, bin justification, and survivor/residual-risk analysis | `vplan.md`, `closure.md`, `FINDINGS.md` |
| Jason Ralph | Stimulus distribution analysis and verification strategy comparison | `probe_output.txt`, `strategies.md` |

---

## AI assistance

| Where | Used for | Verified by | Where the verification shows |
|-------|----------|-------------|------------------------------|
| Gemini / Claude | Initial `GateEnv` boilerplate, hex literal (`0xC0FFEE`) and lint (`EOFNEWLINE`) debugging, and Markdown formatting | Tiya Kapadia, Paul Rich, Jason Ralph | Clean Icarus/Verilator runs (`5/5` tests pass, `lint.log` clean) and `craft_mutate` scores (`7/7` released, `12/13` custom) |

---

## Attestation

- [X] Every claim above can be traced to the repo history.
- [X] This file was updated at each milestone, not reconstructed at the end.
- [X] Every member has read this file and agrees it is accurate.
- [X] Each member has separately submitted their **confidential individual peer
      eval** — teammates' main contributions, an equity judgment, one sentence
      of evidence each — outside this repo, by the M4 deadline.