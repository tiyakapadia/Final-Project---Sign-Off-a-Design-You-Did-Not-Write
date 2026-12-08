import random
import vsc
from env.gate_env import EXPECTED_KEY
from env.coverage import MAGIC_KEY

RIGHT, NEAR, LOW16, HIGH16, OTHER = range(5)

LOW_MASK = 0x0000FFFF
HIGH_MASK = 0xFFFF0000


@vsc.randobj
class KeyTxn:
    def __init__(self):
        self.kind = vsc.rand_uint8_t()
        self.other = vsc.rand_bit_t(32)
        self.data = vsc.rand_bit_t(8)
        self.roll = vsc.rand_uint8_t()

        self.right_end = vsc.uint8_t(30)
        self.near_end = vsc.uint8_t(50)
        self.low_end = vsc.uint8_t(60)
        self.high_end = vsc.uint8_t(70)

    def set_mix(self, right, near, low, high):
        assert right + near + low + high <= 100
        self.right_end = right
        self.near_end = right + near
        self.low_end = right + near + low
        self.high_end = right + near + low + high

    @vsc.constraint
    def legal_c(self):
        self.kind <= OTHER
        self.other != EXPECTED_KEY

    @vsc.constraint
    def shape_c(self):
        self.roll < 100
        vsc.solve_order(self.roll, self.kind)
        with vsc.if_then(self.roll < self.right_end):
            self.kind == RIGHT
        with vsc.else_if(self.roll < self.near_end):
            self.kind == NEAR
        with vsc.else_if(self.roll < self.low_end):
            self.kind == LOW16
        with vsc.else_if(self.roll < self.high_end):
            self.kind == HIGH16
        with vsc.else_then():
            self.kind == OTHER

    def key(self):
        kind = int(self.kind)
        if kind == RIGHT:
            return EXPECTED_KEY
        if kind == NEAR:
            mask = 0
            for bit in random.sample(range(32), random.randint(1, 4)):
                mask |= 1 << bit
            return EXPECTED_KEY ^ mask
        if kind == LOW16:
            low = random.randrange(1 << 16)
            while low == EXPECTED_KEY & LOW_MASK:
                low = random.randrange(1 << 16)
            return (EXPECTED_KEY & HIGH_MASK) | low
        if kind == HIGH16:
            high = random.randrange(1 << 16)
            while high == EXPECTED_KEY >> 16:
                high = random.randrange(1 << 16)
            return (high << 16) | (EXPECTED_KEY & LOW_MASK)
        # Occasionally send the MAGIC_KEY so the "magic" key_class bin (and its
        # crosses) can be covered; pure random 32-bit values hit it ~2^-32.
        if random.random() < 0.05:
            return MAGIC_KEY
        return int(self.other)

    def payload(self):
        if random.random() < 0.2:
            return random.choice((0x00, 0xFF))
        return int(self.data)