# FINDINGS — <Final Project> · <Paul Rich>

> The number is the start of the argument, not the end of it. This file is
> where you say what the number means and what it does not cover.

## Score

| Pool | found | total | % |
|------|------:|------:|--:|
| released (practice) | 7 | 7 | |
| hidden (reported at grading) | Not yet reported | Not yet reported | N/A |

**Command run:**

```bash
python -m craft_mutate.mutate --tb capstone/trojan --sim icarus \
--pool capstone/trojan/mutants_released.yaml \
--dut-dir capstone/trojan
```

## Survivors

One row per mutant your suite did not find. `Reachable?` is the important
column: a survivor you never reached is a *stimulus* problem, a survivor you
reached but did not notice is a *checking* problem, and they have different
fixes.

No mutants in the 7-mutant released pool survived. All seven were detected by the current test suite.

| Mutant | What it changes | Reachable by my stimulus? | Observable by my checks? | Why it survived |
|--------|-----------------|---------------------------|--------------------------|-----------------|
| `my_backdoor` | Contains a backdoor that requires its activation condition to be exercised | no | no | Available test evidence does not show the trigger condition being reached. This is a stimulus/reachability gap; a checking failure has not been established. |

## What I changed, and what it bought

| Change | Score before | Score after | Which survivors it caught |
|--------|-------------:|------------:|---------------------------|
| Set `env.watch = sample` and `env.watch_reset = sample_reset` in `test_random_keys` and `test_count_wrap` | 7/7/(100%) | 7/7/(100%)  | There were no released-pool survivors |

## Residual risk

What this suite still cannot catch, stated plainly. Name a fault class, not a
mutant id — the pool is a sample, not the population.

1. **Trigger-dependent security faults (reachability):** The released mutations were detected, but this does not demonstrate that the input sequence or internal state needed to activate a planted backdoor such as `my_backdoor` was reached. A backdoor may remain untested even when ordinary key, data-masking, and counter tests pass.
2. **Unsampled or hidden fault classes:** A 100% score on seven released mutations only measures that specific pool. Other faults, including hidden mutations or untested state sequences, may still escape the current stimulus or checks.

**If I had another day:** <I would develop a directed test that specifically exercises the `my_backdoor` activation condition and then checks the secure-gate properties (P1 no backdoor, P2 no data leak, and P3 counter integrity). This would establish reachability before determining whether the checks can observe the resulting violation.>
