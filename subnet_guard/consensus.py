"""Yuma-like consensus: stake-weighted, kappa-clipped miner incentive.

Simplified but faithful in spirit to Bittensor's Yuma Consensus:
  1. Each validator's weights are row-normalised.
  2. For every miner, the stake-weighted *kappa quantile* of validator
     weights caps how much any minority can push that miner up (clipping).
  3. Miner rank/incentive = normalised sum over validators of
     stake_share * clipped_weight.
  4. Validator trust (vtrust) rewards agreement with consensus; dividends
     are stake * trust, normalised.  Copying the consensus therefore pays
     only if you copy *before* it moves -- which the lag attack explores.
"""
from __future__ import annotations

from dataclasses import dataclass

from .model import normalize


@dataclass
class EpochResult:
    incentive: dict        # miner_uid -> share of miner emissions [0,1]
    dividends: dict        # validator_uid -> share of validator emissions
    trust: dict            # miner_uid -> stake share weighting it above 0
    vtrust: dict           # validator_uid -> agreement with consensus [0,1]
    consensus_weights: dict  # miner_uid -> clipped consensus weight


def _kappa_clip(validators, miner_uid, kappa):
    """Stake-weighted kappa-quantile cap for one miner, and clipped rows."""
    pairs = []
    total_stake = sum(v.stake for v in validators) or 1.0
    for v in validators:
        pairs.append((v.weights.get(miner_uid, 0.0), v.stake / total_stake))
    pairs.sort(key=lambda p: p[0], reverse=True)
    acc, cap = 0.0, 0.0
    for weight, stake_share in pairs:
        acc += stake_share
        cap = weight
        if acc >= kappa:
            break
    return cap


def run_epoch(miners, validators, kappa=0.5) -> EpochResult:
    if not 0.0 < kappa <= 1.0:
        raise ValueError("kappa must be in (0, 1]")
    for v in validators:
        v.weights = normalize({m.uid: v.weights.get(m.uid, 0.0)
                               for m in miners})
    total_stake = sum(v.stake for v in validators) or 1.0

    incentive, trust, consensus = {}, {}, {}
    for m in miners:
        cap = _kappa_clip(validators, m.uid, kappa)
        score, support = 0.0, 0.0
        for v in validators:
            clipped = min(v.weights.get(m.uid, 0.0), cap)
            score += (v.stake / total_stake) * clipped
            if v.weights.get(m.uid, 0.0) > 0:
                support += v.stake / total_stake
        incentive[m.uid] = score
        trust[m.uid] = round(support, 6)
        consensus[m.uid] = score
    incentive = normalize(incentive)
    consensus = normalize(consensus)

    vtrust, dividends = {}, {}
    for v in validators:
        # Agreement: 1 - half the L1 distance to consensus, in [0, 1].
        dist = sum(abs(v.weights.get(m.uid, 0.0) - consensus[m.uid])
                   for m in miners)
        vtrust[v.uid] = round(max(0.0, 1.0 - dist / 2.0), 6)
        dividends[v.uid] = v.stake * vtrust[v.uid]
    dividends = normalize(dividends)
    return EpochResult(incentive=incentive, dividends=dividends, trust=trust,
                       vtrust=vtrust, consensus_weights=consensus)


def owner_shares(miners, incentive) -> dict:
    """Aggregate incentive by controlling entity (the sybil-relevant view)."""
    out = {}
    for m in miners:
        out[m.owner] = out.get(m.owner, 0.0) + incentive.get(m.uid, 0.0)
    return out
