"""CLI: simulate / attack / sweep / demo.  Stdlib only, fully offline.

Examples:
  python -m subnet_guard demo
  python -m subnet_guard attack sybil --sybils 16 --json
  python -m subnet_guard sweep --param kappa --values 0.3,0.5,0.7,0.9
"""
from __future__ import annotations

import argparse
import json
import sys

from . import attacks, detectors, metrics
from .consensus import owner_shares, run_epoch
from .model import make_honest_subnet


def evaluate(scenario="honest", seed=7, n_miners=32, n_validators=8,
             kappa=0.5, **kw) -> dict:
    if scenario not in attacks.SCENARIOS:
        raise ValueError(f"unknown scenario {scenario!r}; choose from "
                         f"{sorted(attacks.SCENARIOS)}")
    if n_miners < 1 or n_validators < 1:
        raise ValueError("miners and validators must both be >= 1, got "
                         f"miners={n_miners} validators={n_validators}")
    miners, validators = make_honest_subnet(n_miners, n_validators, seed)
    fn = attacks.SCENARIOS[scenario]
    miners, validators, info = fn(miners, validators, seed=seed, **kw)
    result = run_epoch(miners, validators, kappa=kappa)
    flags = detectors.run_all(miners, validators, result)
    owners = owner_shares(miners, result.incentive)
    attacker = info.get("attacker")
    out = {
        "scenario": scenario, "seed": seed, "kappa": kappa,
        "description": info["description"],
        "metrics": metrics.summarise(miners, result),
        "top_owners": sorted(owners.items(), key=lambda kv: -kv[1])[:5],
        "attacker_share": (round(owners.get(attacker, 0.0), 6)
                           if attacker else None),
        "flags": [{"kind": f.kind, "subjects": f.subjects,
                   "severity": f.severity, "evidence": f.evidence,
                   "message": f.message} for f in flags],
        "top_miners": sorted(result.incentive.items(),
                             key=lambda kv: -kv[1])[:5],
    }
    # Attacker uplift vs. the same operator as ONE honest miner.
    if attacker:
        solo_miners, solo_vals = make_honest_subnet(n_miners, n_validators,
                                                    seed)
        from .model import Miner, honest_weights
        import random
        q = next(m.quality for m in miners if m.owner == attacker)
        solo_miners = solo_miners + [Miner(uid=len(solo_miners), quality=q,
                                           owner=attacker)]
        rng = random.Random(seed)
        for v in solo_vals:
            v.weights = honest_weights(solo_miners, rng)
        solo = run_epoch(solo_miners, solo_vals, kappa=kappa)
        solo_share = owner_shares(solo_miners, solo.incentive)[attacker]
        out["attacker_share_if_honest_single"] = round(solo_share, 6)
        out["attacker_uplift_x"] = (round(out["attacker_share"] / solo_share, 3)
                                    if solo_share > 0 else None)
    return out


def _print_report(r: dict):
    print(f"\n=== {r['scenario']} (seed={r['seed']}, kappa={r['kappa']}) ===")
    print(r["description"])
    m = r["metrics"]
    print(f"miners={m['miners']}  gini={m['gini_incentive']}  "
          f"top5_share={m['top5_share']}  "
          f"quality_corr={m['quality_correlation']}  "
          f"honest_share={m['honest_share']}  mean_vtrust={m['mean_vtrust']}")
    if r["attacker_share"] is not None:
        print(f"attacker share={r['attacker_share']:.2%}  "
              f"if honest single={r['attacker_share_if_honest_single']:.2%}  "
              f"uplift={r['attacker_uplift_x']}x")
    print("top owners:", ", ".join(f"{o}={s:.2%}" for o, s in r["top_owners"]))
    if r["flags"]:
        print(f"flags ({len(r['flags'])}):")
        for f in r["flags"]:
            print(f"  [{f['severity']}] {f['kind']}: {f['message']}")
    else:
        print("flags: none")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="subnet-guard",
        description="Bittensor subnet incentive simulator + anti-cheat "
                    "test harness (offline, deterministic).",
        epilog="examples: subnet-guard demo | subnet-guard attack sybil "
               "--sybils 16 --json | subnet-guard sweep "
               "--values 0.3,0.4,0.5,0.6,0.7")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("simulate", "attack", "demo", "sweep"):
        sp = sub.add_parser(name)
        sp.add_argument("--seed", type=int, default=7)
        sp.add_argument("--miners", type=int, default=32)
        sp.add_argument("--validators", type=int, default=8)
        sp.add_argument("--kappa", type=float, default=0.5)
        sp.add_argument("--json", action="store_true")
        if name == "attack":
            sp.add_argument("scenario", choices=sorted(attacks.SCENARIOS))
            sp.add_argument("--sybils", type=int, default=8)
            sp.add_argument("--ring-validators", type=int, default=2)
        if name == "sweep":
            sp.add_argument("--scenario", default="collusion",
                            choices=sorted(attacks.SCENARIOS))
            sp.add_argument("--param", default="kappa")
            sp.add_argument("--values", default="0.3,0.5,0.7,0.9")
    args = p.parse_args(argv)
    base = dict(seed=args.seed, n_miners=args.miners,
                n_validators=args.validators, kappa=args.kappa)
    try:
        return _dispatch(args, base)
    except ValueError as exc:  # bad kappa / counts / sweep values, etc.
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _dispatch(args, base) -> int:
    if args.cmd == "simulate":
        reports = [evaluate("honest", **base)]
    elif args.cmd == "attack":
        kw = {}
        if args.scenario == "sybil":
            kw["sybils"] = args.sybils
        if args.scenario == "collusion":
            kw["ring_validators"] = args.ring_validators
        reports = [evaluate(args.scenario, **base, **kw)]
    elif args.cmd == "demo":
        reports = [evaluate(name, **base) for name in
                   ("honest", "sybil", "collusion", "weight-copying", "lazy")]
    else:  # sweep
        if args.param != "kappa":
            print(f"unsupported sweep param: {args.param}", file=sys.stderr)
            return 2
        reports = []
        for raw in args.values.split(","):
            try:
                kappa = float(raw)
            except ValueError:
                raise ValueError(
                    f"sweep values must be comma-separated numbers, "
                    f"got {raw!r}") from None
            r = evaluate(args.scenario, **{**base, "kappa": kappa})
            reports.append(r)
            if not args.json:
                print(f"kappa={raw}: attacker_share={r['attacker_share']} "
                      f"quality_corr={r['metrics']['quality_correlation']} "
                      f"gini={r['metrics']['gini_incentive']} "
                      f"flags={len(r['flags'])}")
    if args.json:
        print(json.dumps(reports, indent=2))
    elif args.cmd != "sweep":
        for r in reports:
            _print_report(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
