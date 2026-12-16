"""Core data model: miners, validators, and one epoch of a subnet.

Everything here is offline and deterministic given a seed.  The model is a
deliberately small, readable approximation of a Bittensor-style subnet:
miners produce work of some quality, validators score miners by setting
weights, and a Yuma-like consensus turns stake-weighted weights into miner
incentive and validator dividends.  It is a *design-time* simulator for
subnet owners, not a chain client: no network, no TAO, no keys.
"""
from __future__ import annotations

import hashlib
import math
import random
from dataclasses import dataclass, field

STRATEGIES = ("honest", "lazy", "sybil", "colluding", "copycat")


@dataclass
class Miner:
    uid: int
    quality: float            # true work quality in [0, 1]
    strategy: str = "honest"
    owner: str = ""           # controlling entity; sybils share an owner
    fingerprint: tuple = ()   # response fingerprint (for duplicate detection)
    latency_ms: float = 200.0

    def __post_init__(self):
        if not 0.0 <= self.quality <= 1.0:
            raise ValueError(f"quality out of range: {self.quality}")
        if self.strategy not in STRATEGIES:
            raise ValueError(f"unknown strategy: {self.strategy}")
        if not self.owner:
            self.owner = f"miner-{self.uid}"
        if not self.fingerprint:
            self.fingerprint = _fingerprint(self.owner, self.quality)


@dataclass
class Validator:
    uid: int
    stake: float
    strategy: str = "honest"  # honest | colluding | copycat
    weights: dict = field(default_factory=dict)  # miner_uid -> weight

    def __post_init__(self):
        if self.stake < 0:
            raise ValueError("stake must be >= 0")


def _fingerprint(owner: str, quality: float, dims: int = 8) -> tuple:
    """Deterministic pseudo response-vector for an owner.

    Sybil identities controlled by one operator tend to serve near-identical
    responses, so they share (almost) the same fingerprint; independent
    miners do not.  Detectors exploit exactly that signal.
    """
    seed = int(hashlib.sha256(owner.encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)
    vec = [rng.gauss(0, 1) for _ in range(dims)]
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return tuple(v / norm for v in vec)


def jitter(vec: tuple, amount: float, rng: random.Random) -> tuple:
    out = [v + rng.gauss(0, amount) for v in vec]
    norm = math.sqrt(sum(v * v for v in out)) or 1.0
    return tuple(v / norm for v in out)


def make_honest_subnet(n_miners=32, n_validators=8, seed=7,
                       stake_skew=1.0):
    """A baseline subnet: log-normal miner quality, skewed validator stake."""
    rng = random.Random(seed)
    miners = []
    for uid in range(n_miners):
        q = min(0.99, max(0.02, rng.betavariate(2.2, 2.2)))
        miners.append(Miner(uid=uid, quality=round(q, 4),
                            latency_ms=round(rng.uniform(80, 600), 1)))
    validators = []
    for uid in range(n_validators):
        stake = round(1000.0 * (stake_skew ** (n_validators - uid))
                      * rng.uniform(0.7, 1.3), 2)
        validators.append(Validator(uid=uid, stake=stake))
    return miners, validators


def honest_weights(miners, rng: random.Random, noise=0.08,
                   power=2.0) -> dict:
    """Weights proportional to observed quality (with scoring noise)."""
    w = {}
    for m in miners:
        observed = max(0.0, m.quality + rng.gauss(0, noise))
        w[m.uid] = observed ** power
    return normalize(w)


def normalize(weights: dict) -> dict:
    total = sum(max(0.0, v) for v in weights.values())
    if total <= 0:
        return {k: 0.0 for k in weights}
    return {k: max(0.0, v) / total for k, v in weights.items()}
