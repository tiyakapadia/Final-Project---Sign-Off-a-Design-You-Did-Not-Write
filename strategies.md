# Strategies: Track C (secure_gate), Team 5

> Two strategies our team used on this design. A strategy is a way to find bugs, or a way to
> show that a kind of bug is not there. The two are different, and the work behind both is in
> this upload.

All numbers below come from the logs in this upload, run on eustis with cocotb 1.9.2, Icarus
12.0, default seed `0xC0FFEE`.

## Strategy 1: Constrained-random keys by class, probed

**What it is, and why here.** Random stimulus that picks a class of key first and then a key
from that class, because a key drawn uniformly from 32 bits is the right key once in 2^32
(plan rows F1, P1, F2, P2).

**What we did.**
- `env/stimulus.py` draws five classes of key: the right key, a near-miss (1 to 4 bits
  flipped), a key wrong only in the low 16 bits, a key wrong only in the high 16 bits, and any
  other wrong key. The test sets the mix with `set_mix()`. `payload()` returns the edge values
  `0x00` and `0xFF` on about one draw in five.
- `probe.py` draws the keys with no simulator and counts each kind, so the stimulus is
  measured before it is simulated (`probe_output.txt`).
- `test_final.py`: `test_random_keys` runs 1000 steps from the default seed, changes the mix
  every 200 steps, and resets in the middle of traffic every 500 steps. `test_count_wrap`
  drives 260 unlocked cycles in a row so the 8-bit count passes 255. Every step is checked
  against the contract by the scoreboard in `env/gate_env.py`.
- Reproducibility: two runs with the default seed gave identical `coverage.yml`; `SEED=1`
  changed the coverage counts and still passed.

**What it showed.** The probe finds 432 of 2000 keys wrong in only 1 to 4 bits. The Track C
guide reports 0 of 2000 for its starter stimulus. With only `test_final` running (no smoke
test), the released pool is 7/7. The guide reports that its starter stimulus alone left
`key_compare_low16` alive at 6/7, so the near-miss classes close that gap.

```text
Right key                    607 of 2000
Wrong in 1 to 4 bits         432 of 2000
Wrong in 5 or more bits      961 of 2000
Wrong only in low 16         279 of 2000
Wrong only in high 16        305 of 2000
Payload 0x00 or 0xFF         408 of 2000

[baseline] running clean secure_gate_clean.sv through Final-Project---Sign-Off-a-Design-You-Did-Not-Write ...
  clean RTL: 3 tests passed.
  [found  ] key_compare_low16    (test-failed)  -- key check compares only the low 16 bits (near-miss keys unlock)
==== found/total = 7/7  =  100.0%  (threshold 90%) ====
```

(Source: `probe_output.txt` and `mutation_released_final_only.log`.)

**What it cannot show.** It reaches keys near the right key, and it cannot reach a second,
unrelated key: one value in 2^32 will not come up in 1000 steps. It also checks only what the
scoreboard compares, which is the three contract rules, so a state it never drives is a state
it says nothing about. A passing run is not a proof that no backdoor exists.

## Strategy 2: Bugs we wrote ourselves

**What it is, and why here.** The released pool is only 7 bugs and the smoke test finds all
of them, so it cannot say when we are done. We wrote 13 small RTL bugs of our own, at least
one for each feature row (F1 to F4) and the security properties, to see where our own suite is
blind (plan rows F1 to F4, P1 to P3).

**What we did.** `mutants_mine_final.yaml` holds 13 bugs in the released pool's format, each a
small exact change to `secure_gate_clean.sv`:
- F1/P1 (key match): a second key that unlocks (all zeros, and `0xC0FFEE00`), a compare of
  only the high 16 bits, a compare that ignores bit 0, and one that ignores bit 31.
- F2/P2 (masking): payload `0xFF` leaks while locked, the high nibble leaks while locked, and
  data bit 7 is dropped when unlocked.
- F3 (counter): saturates at 255, wraps at 128, counts by two.
- F4 (reset): sets the count to 1, and fails to clear it once it is 128 or more.

We ran them through the course harness twice: with the normal Makefile (smoke test plus
`test_final`) and with `MODULE = test_final` alone, then put the Makefile back
(`mutation_mine_final_only.log`).

**What it showed.** 12 of 13 were found in both runs. One survived: `my_backdoor`, a second
key `0xC0FFEE00` that unlocks the gate. It is a reachability gap: our inputs never create
that key, and more random keys will not close it. The released pool did not reveal this,
because it reported 7/7.

```text
  [SURVIVED] my_backdoor          (passed)  -- F1/P1: a second key of our own choosing also unlocks (a trojan like the SPEC one, new key)
  [found  ] key_bit0_ignored     (test-failed)  -- F1: key check ignores bit 0 (only a key that differs in that one bit unlocks wrongly)
  [found  ] count_saturates_at_255 (test-failed)  -- F3: the count stops at 255 instead of wrapping (needs 256+ unlocked cycles to show)
  [found  ] reset_ignored_when_high_count (test-failed)  -- F4: reset fails to clear the count once it is 128 or more (needs a mid-run reset at a high count)
==== found/total = 12/13  =  92.3%  (threshold 90%) ====
surviving mutants: my_backdoor
```

(Source: `mutation_mine_final_only.log`.)

**What it cannot show.** These are bugs we thought of, so they reflect our own imagination
and the hidden pool may contain kinds we did not write. A bug that is found proves the suite
can see that bug, not that the neighbors are covered. And a survivor like `my_backdoor` only
tells us a gap exists; it takes a different method to close it.

## What each one found that the other could not

Strategy 1 took the released pool to 7/7 without the smoke test's hand-written keys, which
shows the stimulus reaches near-miss keys. It could not tell us what it missed. Strategy 2
found the one thing the stimulus misses (1 of 13 own bugs, `my_backdoor`) while the released
pool still said 100%. Neither can close that gap: it needs a check that covers every key, such
as the formal proof of P1 and P2 (<add the formal result here once it is run>).