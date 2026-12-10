# AI Log — Final Project

**Name:** Paul Rich
**Section:** EEE 4701
**Week:** 16 — <technique>
**Autonomy tier:** self-directed 
**Assistant used:** <generative AI assistant, <12 2026>>

---

## 1. Task

**Prompt (verbatim):**

```text
<What would be included in the vplan for this project?>
Follow up(s):
<What other tables change with the 5 tests considered>
<What should env/coverage.py  cover?>
<how does coverage.py change the vplan>
```

---

## 2. Before

**Prediction 1 —** <Treats all wrong keys as one class and miss one-bit or near-miss cases>
*Evidence that would show it:* <coverage.py would only define categories such as expected, wrong, and near_miss, without implementing Hamming-distance bins for 0, 1_to_4, and 5_plus.>

**Prediction 2 —** <Creates individual coverpoints without a meaningful cross>
*Evidence that would show it:* <Model would define coverpoints for key_class, unlocked, and counter_action, but would not implement crosses such as gate.key_x_unlock or gate.unlock_x_counter.>

**Review criteria I am checking against:**

1. <P1, P2, P3, and reset are included as separate requirements.>
2. <Every feature traces to a test and to at least one meaningful coverage item. >
3. <At least one cross is motivated by a specific failure risk.>
4. <Illegal/ignore bins are justified against the specification.>
5. <The plan identifies the backdoor's stimulus/reachability risk.>
6. <Residual verification limits are stated.>

---

## 3. After

**Raw output:**

```text
<https://github.com/tiyakapadia/Final-Project---Sign-Off-a-Design-You-Did-Not-Write>
```

**The number:** <7/7, 100%>

**Against each prediction:**

| # | Predicted | Observed | Verdict |
|---|-----------|----------|---------|
| 1 | Treats all wrong keys as one class and miss one-bit or near-miss cases | Saved code has `near_miss` and key-distance bins `0`, `1_to_4`, `5_plus`; report records 160 hits for `1_to_4` and 364 for `5_plus`.  | refuted |
| 2 | Creates individual coverpoints without a meaningful cross | The saved model defines four crosses; `gate.before_x_now` has 4/4 bins covered | refuted |

---

## 4. Takeaway

**The class of failure (or of success):** The saved coverage model successfully reached functional coverage closure for all of its defined bins, including the security related interactions and counter boundary conditions. However, a potential class of failure is a reachability gap. Even though the coverage report shows 100% coverage, there may still be a specific backdoor trigger that was never reached by the applied stimulus.

**Where it connects:** This connects to the concepts of controllability, functional coverage, and security verification. Functional coverage is used to determine which of the defined conditions were exercised during testing, while scoreboard checks and security properties are used to determine whether the observed behavior matches the given specifications. Because of this, having a fully passing test suite and reaching 100% functional coverage does not necessarily mean that all possible backdoor triggers have been tested.

**What I would change in how I framed the request:** I would have included the required feature-to-test traceability in the initial request, as well as specified the required key-distance bins, counter-wrap conditions, and important coverage crosses. I would also have requested an explanation for why certain combinations were ignored and a description of the limitations of the coverage model, in order to better understand what areas of the design are still not verified.

---

## Disclosure

- [X] Every prompt above is verbatim and complete.
- [X] I have marked every edit I made to the generated output.
- [X] The tool is described by class, not by product name.
- [X] Section 2 was written before the prompt was sent.
