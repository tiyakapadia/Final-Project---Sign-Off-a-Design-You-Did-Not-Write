"""Functional coverage for Track C: secure_gate.

The coverage model follows SPEC.md:
  F1 / P1: only EXPECTED_KEY may unlock the gate
  F2 / P2: wrong keys must keep data_out masked to zero
  F3 / P3: access_count changes only while unlocked
  F4: reset clears the counter and normal behavior resumes afterward

Additional boundary coverage:
  * key Hamming distance from EXPECTED_KEY: 0, 1-4, 5+ bits
  * access_count region: normal, near 255, and explicit 255->0 wrap

GateEnv should call:

    sample(key, data_in, unlocked, data_out, count_before, count_after)

after each normal transaction.  During reset, call:

    sample_reset(True)

The normal sample() function also records reset=False so both reset bins can
be covered when GateEnv calls sample_reset(True) from its reset routine.
"""

from cocotb_coverage.coverage import CoverPoint, CoverCross, coverage_db


EXPECTED_KEY = 0xA5A51234
MAGIC_KEY = 0xDEADBEEF
DATA_MASK = 0xFF


def _key_class(key):
    """Classify the 32-bit key into a security-relevant group."""
    key &= 0xFFFFFFFF

    if key == EXPECTED_KEY:
        return "expected"

    if key == MAGIC_KEY:
        return "magic"

    # The smoke test intentionally checks these types of near misses:
    #   * correct low 16 bits
    #   * correct high 16 bits
    #   * one-bit error from EXPECTED_KEY
    same_low = (key & 0xFFFF) == (EXPECTED_KEY & 0xFFFF)
    same_high = (key >> 16) == (EXPECTED_KEY >> 16)
    one_bit_off = (key ^ EXPECTED_KEY).bit_count() == 1

    if same_low or same_high or one_bit_off:
        return "near_miss"

    return "wrong"


def _key_distance(key):
    """Classify Hamming distance from EXPECTED_KEY."""
    key &= 0xFFFFFFFF
    distance = (key ^ EXPECTED_KEY).bit_count()

    if distance == 0:
        return "0"

    if 1 <= distance <= 4:
        return "1_to_4"

    return "5_plus"


def _output_mode(unlocked, data_in, data_out):
    """Classify the observed output behavior."""
    unlocked = int(bool(unlocked))
    data_in &= DATA_MASK
    data_out &= DATA_MASK

    if unlocked == 0 and data_out == 0:
        return "masked"

    if unlocked == 1 and data_out == data_in:
        return "pass"

    # A bad DUT value is intentionally outside the legal coverage bins.
    # The scoreboard/assertions should report the functional failure.
    return "other"


def _counter_region(count_before, count_after):
    """Classify normal, near-wrap, and 255->0 counter behavior."""
    before = int(count_before) & 0xFF
    after = int(count_after) & 0xFF

    if before == 0xFF and after == 0x00:
        return "wrap"

    if before in (0xFE, 0xFF):
        return "near_wrap"

    return "normal"


def _counter_action(count_before, count_after):
    """Classify the observed 8-bit counter transition."""
    before = int(count_before) & 0xFF
    after = int(count_after) & 0xFF

    if after == before:
        return "hold"

    if after == ((before + 1) & 0xFF):
        return "increment"

    # A bad transition is checked by the environment/assertions rather than
    # being treated as a required coverage bin.
    return "other"


# NOTE: decorator expressions are evaluated top to bottom, and CoverCross
# looks up its items in coverage_db when it is constructed. So every
# @CoverPoint must appear ABOVE the @CoverCross that uses it.
@CoverPoint(
    "gate.key_class",
    xf=lambda key, data_in, unlocked, data_out, count_before, count_after,
              before_state, now_state: _key_class(key),
    bins=["expected", "wrong", "near_miss", "magic"],
)
@CoverPoint(
    "gate.key_distance",
    xf=lambda key, data_in, unlocked, data_out, count_before, count_after,
              before_state, now_state: _key_distance(key),
    bins=["0", "1_to_4", "5_plus"],
)
@CoverPoint(
    "gate.unlocked",
    xf=lambda key, data_in, unlocked, data_out, count_before, count_after,
              before_state, now_state: int(bool(unlocked)),
    bins=[0, 1],
)
@CoverPoint(
    "gate.output_mode",
    xf=lambda key, data_in, unlocked, data_out, count_before, count_after,
              before_state, now_state: _output_mode(unlocked, data_in, data_out),
    bins=["masked", "pass"],
)
@CoverPoint(
    "gate.counter_action",
    xf=lambda key, data_in, unlocked, data_out, count_before, count_after,
              before_state, now_state: _counter_action(count_before, count_after),
    bins=["hold", "increment"],
)
@CoverPoint(
    "gate.counter_region",
    xf=lambda key, data_in, unlocked, data_out, count_before, count_after,
              before_state, now_state: _counter_region(count_before, count_after),
    bins=["normal", "near_wrap", "wrap"],
)
@CoverPoint(
    "gate.before",
    xf=lambda key, data_in, unlocked, data_out, count_before, count_after,
              before_state, now_state: before_state,
    bins=["locked", "unlocked"],
)
@CoverPoint(
    "gate.now",
    xf=lambda key, data_in, unlocked, data_out, count_before, count_after,
              before_state, now_state: now_state,
    bins=["locked", "unlocked"],
)
# All four before/now combinations are legal and useful:
# locked -> locked, locked -> unlocked, unlocked -> locked, unlocked -> unlocked
#
# test_final.py uses pct("gate.before_x_now") for the convergence curve, so
# this exact cross name is intentionally preserved.
@CoverCross(
    "gate.before_x_now",
    items=["gate.before", "gate.now"],
)
# P1-oriented cross.  Spec-forbidden outcomes are ignored for clean-design
# coverage because they are failures, not legal states we require coverage to hit.
@CoverCross(
    "gate.key_x_unlock",
    items=["gate.key_class", "gate.unlocked"],
    ign_bins=[
        ("expected", 0),
        ("magic", 1),
        ("near_miss", 1),
        ("wrong", 1),
    ],
)
# P2-oriented cross.
@CoverCross(
    "gate.key_x_output",
    items=["gate.key_class", "gate.output_mode"],
    ign_bins=[
        ("expected", "masked"),
        ("magic", "pass"),
        ("near_miss", "pass"),
        ("wrong", "pass"),
    ],
)
# P3-oriented cross.
@CoverCross(
    "gate.unlock_x_counter",
    items=["gate.unlocked", "gate.counter_action"],
    ign_bins=[
        (0, "increment"),
        (1, "hold"),
    ],
)
def _sample_core(
    key,
    data_in,
    unlocked,
    data_out,
    count_before,
    count_after,
    before_state,
    now_state,
):
    """Internal decorated coverage-sampling function."""
    pass


@CoverPoint(
    "gate.reset",
    xf=lambda active: int(bool(active)),
    bins=[0, 1],
)
def sample_reset(active):
    """Sample reset activity. Call with True while reset is asserted."""
    pass


_previous_access = "locked"


def reset_history():
    """Reset the transition history used by gate.before_x_now."""
    global _previous_access
    _previous_access = "locked"


def sample(key, data_in, unlocked, data_out, count_before, count_after):
    """Sample one completed secure_gate transaction.

    Parameters
    ----------
    key : int
        32-bit key used for this transaction.
    data_in : int
        Input payload.
    unlocked : int/bool
        Observed DUT unlocked output.
    data_out : int
        Observed DUT data_out value.
    count_before : int
        access_count before the transaction's active clock edge.
    count_after : int
        access_count after the transaction's active clock edge.
    """
    global _previous_access

    key = int(key) & 0xFFFFFFFF
    data_in = int(data_in) & DATA_MASK
    unlocked = int(bool(unlocked))
    data_out = int(data_out) & DATA_MASK
    count_before = int(count_before) & 0xFF
    count_after = int(count_after) & 0xFF

    now_state = "unlocked" if unlocked else "locked"
    before_state = _previous_access

    # Normal transaction means reset is inactive.
    sample_reset(False)

    _sample_core(
        key,
        data_in,
        unlocked,
        data_out,
        count_before,
        count_after,
        before_state,
        now_state,
    )

    _previous_access = now_state


def pct(name):
    """Return coverage percentage for a named coverpoint/cross."""
    try:
        item = coverage_db[name]
    except KeyError:
        return 0.0

    # cocotb-coverage versions commonly expose cover_percentage.
    value = getattr(item, "cover_percentage", None)
    if value is not None:
        return float(value)

    coverage = float(getattr(item, "coverage", 0.0))
    size = float(getattr(item, "size", 0.0))
    return 0.0 if size == 0 else 100.0 * coverage / size
