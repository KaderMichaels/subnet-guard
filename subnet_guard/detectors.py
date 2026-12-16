"""Anti-cheat detectors: turn raw epoch data into reviewable flags.

Detectors are intentionally explainable (similarity thresholds, not ML):
a subnet owner must be able to show a flagged operator *why* they were
flagged.  Each flag carries the evidence numbers behind it.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class Flag:
    kind: str
    subjects: list
    severity: str          # low | medium | high
    evidence: dict = field(default_factory=dict)
    message: str = ""


def cosine(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


def detect_duplicate_miners(miners, threshold=0.98) -> list:
    """Cluster miners whose response fingerprints are near-identical."""
    flags, seen = [], set()
    for i, a in enumerate(miners):
        if a.uid in seen:
            continue
        cluster = [a.uid]
        for b in miners[i + 1:]:
            if cosine(a.fingerprint, b.fingerprint) >= threshold:
                cluster.append(b.uid)
        if len(cluster) > 1:
            seen.update(cluster)
            flags.append(Flag(
                kind="duplicate-responses", subjects=cluster,
                severity="high" if len(cluster) >= 4 else "medium",
                evidence={"cluster_size": len(cluster),
                          "cosine_threshold": threshold},
                message=f"{len(cluster)} miners serve near-identical "
                        f"responses (possible sybil / replay pool)."))
    return flags


def detect_weight_copying(validators, threshold=0.999) -> list:
    """Validator pairs whose weight vectors are (near-)identical."""
    flags = []
    vecs = {v.uid: [v.weights.get(k, 0.0)
                    for k in sorted({u for x in validators
                                     for u in x.weights})]
            for v in validators}
    uids = sorted(vecs)
    for i, a in enumerate(uids):
        for b in uids[i + 1:]:
            sim = cosine(vecs[a], vecs[b])
            if sim >= threshold:
                flags.append(Flag(
                    kind="weight-copying", subjects=[a, b], severity="high",
                    evidence={"cosine": round(sim, 6)},
                    message=f"Validators {a} and {b} set near-identical "
                            f"weights (cosine {sim:.4f}); one is likely "
                            f"copying instead of scoring."))
    return flags


def detect_collusion(miners, validators, result,
                     concentration=0.5) -> list:
    """Validators concentrating weight on miners consensus rates poorly."""
    flags = []
    quality = {m.uid: m.quality for m in miners}
    median_q = sorted(quality.values())[len(quality) // 2] if quality else 0
    for v in validators:
        top = sorted(v.weights.items(), key=lambda kv: kv[1],
                     reverse=True)[:3]
        share = sum(w for _, w in top)
        low_q = [u for u, _ in top if quality.get(u, 1) < median_q]
        if share >= concentration and len(low_q) >= 2:
            flags.append(Flag(
                kind="collusion-suspect", subjects=[v.uid] + low_q,
                severity="high",
                evidence={"top3_weight_share": round(share, 4),
                          "low_quality_miners": low_q,
                          "vtrust": result.vtrust.get(v.uid)},
                message=f"Validator {v.uid} puts {share:.0%} of weight on "
                        f"3 miners, {len(low_q)} of them below median "
                        f"quality -- classic ring-boost pattern."))
    return flags


def detect_low_vtrust(validators, result, floor=0.5) -> list:
    return [Flag(kind="low-vtrust", subjects=[v.uid], severity="medium",
                 evidence={"vtrust": result.vtrust.get(v.uid)},
                 message=f"Validator {v.uid} disagrees strongly with "
                         f"consensus (vtrust {result.vtrust.get(v.uid)}).")
            for v in validators if result.vtrust.get(v.uid, 1) < floor]


def run_all(miners, validators, result) -> list:
    return (detect_duplicate_miners(miners)
            + detect_weight_copying(validators)
            + detect_collusion(miners, validators, result)
            + detect_low_vtrust(validators, result))
