import random
from collections import Counter
from env.gate_env import EXPECTED_KEY
from env.stimulus import KeyTxn

random.seed(1)
t, seen, N = KeyTxn(), Counter(), 2000
t.set_mix(30, 20, 10, 10)
for _ in range(N):
    t.randomize()
    key = t.key()
    wb = bin(key ^ EXPECTED_KEY).count("1")
    seen["Right key"] += key == EXPECTED_KEY
    seen["Wrong in 1 to 4 bits"] += 1 <= wb <= 4
    seen["Wrong in 5 or more bits"] += wb >= 5
    seen["Wrong only in low 16"] += key != EXPECTED_KEY and (key ^ EXPECTED_KEY) & 0xFFFF0000 == 0
    seen["Wrong only in high 16"] += key != EXPECTED_KEY and (key ^ EXPECTED_KEY) & 0xFFFF == 0
    seen["Payload 0x00 or 0xFF"] += t.payload() in (0x00, 0xFF)
for n, c in seen.items():
    print(f"{n:26s} {c:5d} of {N}")
