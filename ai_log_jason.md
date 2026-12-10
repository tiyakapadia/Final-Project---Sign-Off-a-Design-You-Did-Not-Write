# Check the Machine — CtM-NN

**Name:** Jason Ralph
**Section:** EEE 4701
**Week:** Final Project (Track C, `secure_gate`) — constrained-random key stimulus (pyvsc), stimulus probe, own mutant pool, strategies write-up
**Autonomy tier:** self-directed
**Assistant used:** a general-purpose frontier assistant with code execution and file access, desktop app, November–December 2026

---

## 1. Task

Produce my part of the team's Final Project: `env/stimulus.py` (constrained-random keys and payloads that reach near-miss keys), `probe.py` (measure the stimulus without a simulator), the changes to `test_final.py` that use it, `mutants_mine_final.yaml` (our own bugs, one or more per feature), and `strategies.md`. My teammate Tiya assigned these as my role; the team's other files (environment, plan, coverage, closure, findings) were written by teammates.

**Prompt (verbatim, the prompts that produced my deliverables):**

```text
We are doing Track C. Break down each person's responsibilities

Break down what I have to do for env/stimulus.py

Break down what I have to do for strategies.md

What do I still have to do?
```

Follow-up messages that only pasted terminal output from Eustis, and short procedural questions (where to run commands, file names), are not repeated here. The full conversation is the record.

---

## 2. Before

These predictions were stated by the assistant in the chat before each command was run, not written by me before the first prompt. Each names a mechanism and the output that would show it.

**Prediction 1 —** Adding near-miss key classes (1 to 4 bits wrong, high half wrong, low half wrong) will make `test_final` alone find `key_compare_low16`. The course guide says its starter stimulus never offers a key that is wrong only in the high half, so that mutant survives it (6/7).
*Evidence that would show it:* `key_compare_low16` listed `found` in the released-pool run with `MODULE = test_final` only, and the pool scoring 7/7.

**Prediction 2 —** `my_backdoor` (a second unlocking key, `0xC0FFEE00`) will survive. Random stimulus reaches keys near the right key, and one specific unrelated key is 1 in 2^32 per draw.
*Evidence that would show it:* `[SURVIVED] my_backdoor` on our own pool, with and without the smoke test.

**Prediction 3 —** The single-bit mutants `key_bit0_ignored` and `key_msb_ignored` may survive, because they only show when a near-miss draw flips exactly that one bit.
*Evidence that would show it:* either mutant listed `SURVIVED` on our own pool.

**Prediction 4 —** The random test at 2,000 steps will fit the 60 s run limit with room to spare (the assistant said the guide's version took about 9 s).
*Evidence that would show it:* the `REAL TIME` of `test_final.test_random_keys` and the total in the cocotb result table.

**Review criteria I am checking against:**

1. Every key is legal by construction: only `RIGHT` may equal `EXPECTED_KEY`; `NEAR`, `LOW16`, `HIGH16` and `OTHER` never do. If a "wrong" key equalled the right key, the scoreboard would expect an unlock and report a false failure.
2. The probe shows a non-zero count of keys wrong in 1 to 4 bits (the guide reports 0 of 2,000 for its starter stimulus) and a mix close to the configured percentages.
3. The same seed gives an identical `coverage.yml`, and `SEED=<other>` changes the run and still passes.
4. The clean run stays under the packet's target of half the 60 s limit, about 30 s.
5. The released pool scores 7/7 with `test_final` only, and every survivor in our own pool is explained as a reachability or an observability gap.
6. Every number in `strategies.md` can be traced to a log.

---

## 3. After

**What I ran:**

```bash
python probe.py | tee probe_output.txt
time make -s SIM=icarus
cp coverage.yml run1.yml; make -s SIM=icarus > /dev/null 2>&1; diff coverage.yml run1.yml && echo SAME
SEED=1 make -s SIM=icarus
python -m craft_mutate.mutate --tb . --sim icarus --pool mutants_released.yaml --dut-dir .
python -m craft_mutate.mutate --tb . --sim icarus --pool mutants_mine_final.yaml --dut-dir .
# repeated with the Makefile line temporarily set to MODULE = test_final, then restored
```

**Raw output (trimmed to the relevant lines):**

```text
# probe.py
Right key                    607 of 2000
Wrong in 1 to 4 bits         432 of 2000
Wrong in 5 or more bits      961 of 2000
Wrong only in low 16         279 of 2000
Wrong only in high 16        305 of 2000
Payload 0x00 or 0xFF         408 of 2000

# make, STEPS = 2000
** test_final.test_random_keys         PASS       20065.00          26.39 **
** TESTS=5 PASS=5 FAIL=0 SKIP=0                   25022.01          29.49 **

# make, STEPS = 1000
** test_final.test_random_keys         PASS       10045.00          13.15 **
** TESTS=5 PASS=5 FAIL=0 SKIP=0                   15002.00          16.24 **
real    0m25.404s

# reproducibility
SAME
checked 1000 random steps (SEED=0x1); count = 0     (SEED=1 run, TESTS=5 PASS=5 FAIL=0)

# released pool, MODULE = test_final only
  clean RTL: 3 tests passed.
  [found  ] key_compare_low16    (test-failed)
==== found/total = 7/7  =  100.0%  (threshold 90%) ====

# own pool, MODULE = test_final only (same result with the smoke test included)
  [SURVIVED] my_backdoor          (passed)
==== found/total = 12/13  =  92.3%  (threshold 90%) ====
surviving mutants: my_backdoor
```

**The number:** released pool 7/7 (100.0%); own pool 12/13 (92.3%), one survivor (`my_backdoor`); clean run 16.2 s of test time, 25.4 s wall-clock at 1,000 steps; 432 of 2,000 probe keys wrong in only 1 to 4 bits. These were measured on Nov 29, before a teammate added the `0xDEADBEEF` injection to `stimulus.py`; the final-code re-run is the number the report should carry.

**Against each prediction:**

| # | Predicted | Observed | Verdict |
|---|-----------|----------|---------|
| 1 | Near-miss classes make `test_final` alone find `key_compare_low16` (7/7). | `key_compare_low16` found, 7/7 with the smoke test excluded. The 6/7 starter-stimulus figure is the guide's; I did not run the starter stimulus myself. | confirmed (the 6/7 baseline is not our measurement) |
| 2 | `my_backdoor` survives. | Survived with and without the smoke test. | confirmed |
| 3 | The single-bit mutants may survive. | `key_bit0_ignored` and `key_msb_ignored` were both found. | refuted |
| 4 | 2,000 steps fits the limit with room to spare. | The random test took 26.39 s and the suite 29.49 s of test time, right at the 30 s target. We cut the steps to 1,000 (13.15 s, 16.24 s). | refuted |

**Anything I did not predict:**

- **Wall-clock versus test time.** The assistant first read cocotb's 29.49 s as the total run time. The `time` output showed 25.4 s of wall-clock at 1,000 steps against 16.2 s of test time, so about 9 s is build and startup. The packet does not say which one is graded, so we treat the larger as the number to stay under.
- **pyvsc speed.** The assistant's first draft drew every bit inside pyvsc and took about 24 s for 2,000 draws in its own test. It moved the bit-picking inside each key class to Python `random`, keeping pyvsc for the class constraints, which brought it to about 10 s.
- **A teammate changed the stimulus.** Reviewing the team's zip, the assistant found that `env/stimulus.py` now returns `0xDEADBEEF` on about 5% of `OTHER` draws. That makes the suite catch the SPEC's trojan, but only because the key is known. It also shifts the random sequence, so the probe and mutation numbers above need re-running on the final code.
- **Setup problems.** The `mv ~/...` commands failed because the files were not in my home folder, I had two clones of the repo, and the repo is not in the `capstone/trojan` layout the guide assumed (so the harness ran with `--tb .`).

---

## 4. Takeaway

**The class of failure (or of success):** Reachability versus observability. The scoreboard sees a wrong unlock the moment it happens (`key_zero_opens` is found at step 0), so `my_backdoor` is a reachability gap only: random stimulus cannot produce one key in 2^32 however many steps it runs. The other failure was measuring the wrong quantity: the assistant's run-time estimate described test time while the limit applies to a run that includes startup, and its "room to spare" claim was refuted by the first measurement. The success was class-based stimulus: shaping keys by class turned a count of 0 near-miss keys into 432 of 2,000 and closed `key_compare_low16`.

**Where it connects:** Constrained-random distribution shaping, mutation testing as a measure of stimulus quality, reachability versus observability in survivor analysis, and why simulation cannot replace a formal proof for a trigger-dependent backdoor.

**What I would change in how I framed the request:** I would give the assistant the run-time limit and say which measurement counts, tell it which teammate files can change under me, and ask it to state what it measured itself versus what it took from the guide.

---

## Disclosure

- [X] Every prompt above is verbatim and complete.
- [X] I have marked every edit I made to the generated output.
- [X] The tool is described by class, not by product name.
- [X] Section 2 was written before the prompt was sent.
