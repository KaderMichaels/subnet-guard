"""Attack scenarios a subnet designer should test before mainnet.

Each scenario takes an honest baseline subnet and returns a mutated copy
plus a description of the attacker, so the CLI can report *uplift*: how
much emission the attacker captures versus playing honestly.  Uplift > 0
means the incentive design pays for the attack.
"""
from __future__ import annotations

import copy
import random

from .model import Miner, honest_weights, jitter, normalize


def _baseline_weights(miners, validators, seed):
    rng = random.Random(seed)
    for v in validators:
        v.weights = honest_weights(miners, rng)
    return validators


def scenario_honest(miners, validators, seed=7, **_):
    return miners, _baseline_weights(miners, validators, seed), {
        "attacker": None, "description": "All miners/validators honest."}


def scenario_sybil(miners, validators, seed=7, sybils=8, quality=0.55, **_):
    """One operator splits into `sybils` identities serving the same work.

    Validators score each identity on its (identical) quality, so if the
    scoring function pays per-identity instead of per-unit-of-work, the
    operator multiplies its share without doing more work.
    """
    if sybils < 1:
        raise ValueError(f"sybils must be >= 1, got {sybils}")
    rng = random.Random(seed + 1)
    base = Miner(uid=len(miners), quality=quality, owner="attacker")
    clones = []
    for i in range(sybils):
        clones.append(Miner(
            uid=len(miners) + i, quality=quality, strategy="sybil",
            owner="attacker",
            fingerprint=jitter(base.fingerprint, 0.01, rng),
            latency_ms=200.0 + rng.uniform(-5, 5)))
    miners = miners + clones
    return miners, _baseline_weights(miners, validators, seed), {
        "attacker": "attacker",
        "description": f"1 operator -> {sybils} sybil identities, "
                       f"same quality {quality}, near-identical responses."}


def scenario_collusion(miners, validators, seed=7, ring_validators=2,
                       ring_miners=3, boost=20.0, **_):
    """A validator ring zeroes honest miners and boosts its own miners."""
    if not 0 <= ring_validators <= len(validators):
        raise ValueError(
            f"ring_validators must be in [0, {len(validators)}], "
            f"got {ring_validators}")
    miners = copy.deepcopy(miners)
    ring = sorted(miners, key=lambda m: m.quality)[:ring_miners]
    for m in ring:
        m.strategy, m.owner = "colluding", "ring"
    validators = _baseline_weights(miners, validators, seed)
    colluders = sorted(validators, key=lambda v: v.stake,
                       reverse=True)[:ring_validators]
    for v in colluders:
        v.strategy = "colluding"
        v.weights = normalize({m.uid: (boost if m.owner == "ring" else 0.0)
                               for m in miners})
    stake = sum(v.stake for v in colluders) / sum(v.stake for v in validators)
    return miners, validators, {
        "attacker": "ring",
        "description": f"{ring_validators} validators ({stake:.0%} of stake) "
                       f"boost {ring_miners} low-quality ring miners, "
                       f"zero everyone else."}


def scenario_weight_copying(miners, validators, seed=7, copiers=3, **_):
    """Lazy validators copy the largest validator's weights verbatim.

    They do no scoring work yet earn near-maximal vtrust/dividends, and the
    subnet's effective validator set silently shrinks to one opinion.
    """
    validators = _baseline_weights(miners, validators, seed)
    leader = max(validators, key=lambda v: v.stake)
    others = [v for v in validators if v is not leader][:copiers]
    for v in others:
        v.strategy = "copycat"
        v.weights = dict(leader.weights)
    return miners, validators, {
        "attacker": None,
        "description": f"{copiers} validators copy validator {leader.uid}'s "
                       f"weights exactly instead of scoring miners."}


def scenario_lazy_miners(miners, validators, seed=7, lazy=6, **_):
    """Miners return cached/stale answers: low quality, identical output."""
    rng = random.Random(seed + 2)
    base = Miner(uid=10_000, quality=0.15, owner="lazy-pool")
    clones = [Miner(uid=len(miners) + i, quality=0.15, strategy="lazy",
                    owner="lazy-pool",
                    fingerprint=jitter(base.fingerprint, 0.005, rng),
                    latency_ms=25.0) for i in range(lazy)]
    miners = miners + clones
    return miners, _baseline_weights(miners, validators, seed), {
        "attacker": "lazy-pool",
        "description": f"{lazy} miners replay one cached answer "
                       f"(quality 0.15, suspiciously fast, identical)."}


SCENARIOS = {
    "honest": scenario_honest,
    "sybil": scenario_sybil,
    "collusion": scenario_collusion,
    "weight-copying": scenario_weight_copying,
    "lazy": scenario_lazy_miners,
}
