# HackQuest Submission — Subnet Guard (paste-ready)

> **Status: NOT SUBMITTED.** Every field below is final text ready to paste
> into the HackQuest form. Replace the three placeholders first:
> `REPO_URL`, `VIDEO_URL`, `[TEAM / BUILDER NAME]`.
> Event: 2026 Bittensor Global Hackathon, **Track 2: Tools & Infrastructure
> ($3,000)**. Deadline: **2027-01-19 23:59 (UTC+8)**. Already registered.
> Full publish sequence: see `PUBLISH_CHECKLIST.md`.

---

## Field: Project name

```
Subnet Guard
```

## Field: Tagline / one-liner

```
Rehearse sybil, collusion, weight-copying and lazy-miner attacks against your Bittensor subnet's incentive design before mainnet — offline, deterministically, in seconds.
```

## Field: Track

```
Track 2: Tools & Infrastructure
```

## Field: Team / builder

```
[TEAM / BUILDER NAME]
```

## Field: Short description (≈100 words, for cards/listings)

```
Subnet Guard is an offline incentive simulator and anti-cheat test harness for Bittensor subnet designers. It models a subnet (miners, validators, Yuma-like kappa-clipped consensus) in pure Python with zero dependencies, then runs four attacks against an honest baseline — sybil splitting, validator-ring collusion, weight copying, and lazy replay pools — reporting how much each attacker gains versus playing honestly (uplift) and whether explainable detectors flag it. A kappa sweep exposes parameter cliffs before they cost real emissions. No chain, no TAO, no keys, no network: clone, run one command, see if your design pays for cheating.
```

## Field: Problem

```
A subnet's scoring function is an economic mechanism, and every mechanism gets attacked: one operator splitting into many sybil identities, a validator ring boosting its own miners, lazy validators copying weights instead of scoring, replay pools serving one cached answer. Subnet owners typically discover these incentive bugs after launch, when real emissions pay for them. There is no lightweight, offline way to ask, before committing stake and emissions: "Does my scoring design pay for cheating, and would I even see it?" Testing on mainnet answers both questions at full price.
```

## Field: Solution / what we built

```
Subnet Guard is a zero-dependency Python CLI (Python >= 3.10, stdlib only) that simulates a Bittensor-style subnet: miners with true work quality, strategy, controlling owner and response fingerprint; validators with stake and weights; Yuma-like consensus with stake-weighted kappa-quantile clipping, vtrust and dividends. On top of the simulator sit three layers subnet designers actually need:

1. Attack scenarios (sybil, collusion, weight-copying, lazy replay) that mutate an honest baseline and report attacker uplift: emission captured versus playing as one honest miner. Uplift >> 1 means the design pays for the attack.
2. Explainable anti-cheat detectors — duplicate response fingerprints, near-identical validator weight vectors, weight concentration on low-quality miners, low vtrust. Every flag carries its evidence numbers, so a flagged operator can be shown why. Threshold-based and auditable, not a black box.
3. Parameter sweeps and health metrics (Gini, top-5 share, quality-to-pay correlation, honest share, mean vtrust), with --json output on every command and deterministic seeds, so results are reproducible and scriptable.

A subnet owner plugs their scoring function in as validator weights, keeps the attacks and detectors, and validates incentive safety pre-launch — or sweeps kappa against their expected stake distribution to stay off both parameter cliffs.
```

## Field: Demo results / key findings

```
All numbers reproducible in one command (seed 7, 32 miners, 8 validators, kappa 0.5); sample outputs are committed in the repo under examples/.

- Honest baseline: quality-to-pay correlation 0.968, zero detector flags.
- Sybil: 1 operator splitting into 8 identities captures 17.6% of emissions (6.6x uplift vs. one honest miner); 16 identities capture 32.3% (12.1x). Per-identity scoring pays for splitting almost linearly — consensus cannot fix that; the scoring function must deduplicate responses or score marginal contribution. The duplicate-response detector flags the cluster.
- Collusion: a 2-validator ring holding 31% of stake, boosting 3 weak miners and zero-weighting everyone else, is capped at 2.3% of emissions by kappa clipping, with 5 detector flags (collusion-suspect, low vtrust 0.023, weight-copying).
- Weight copying: 3 validators copying the leader do no scoring work, yet mean vtrust rises from 0.908 to 0.924 — copying pays under vtrust alone. The detector flags all 6 identical weight pairs.
- Lazy replay pool: 6 miners serving one cached low-quality answer earn 7.0x uplift; flagged as a duplicate cluster.
- The kappa cliff (found by the sweep): kappa 0.3 lets the collusion ring take 32.9% and collapses quality correlation to 0.02; kappa 0.4-0.6 caps the ring at 2.3-2.9%; but kappa 0.7 — above the honest stake share — lets a zero-weighting ring cap every honest miner at 0 and take 100% of emissions. Safe kappa is a band that depends on the validator stake distribution, which is exactly what the sweep finds.
```

## Field: How to run / installation

```
Requires Python >= 3.10. Zero dependencies, fully offline.

git clone REPO_URL subnet-guard
cd subnet-guard
python3 -m subnet_guard demo                                  # all five scenarios
python3 -m subnet_guard attack sybil --sybils 16              # bigger sybil attack
python3 -m subnet_guard attack collusion --ring-validators 2 --json
python3 -m subnet_guard sweep --scenario collusion --values 0.3,0.4,0.5,0.6,0.7
python3 -m unittest discover -s tests                         # 26 tests, stdlib only

Optional: pip install -e .  (installs the `subnet-guard` console script)
```

## Field: Tech stack

```
Python >= 3.10, standard library only (argparse, dataclasses, hashlib, json, random, unittest). No third-party packages, no network calls, no chain client, no keys. Packaged with pyproject.toml (setuptools), MIT license, 26 unittest cases covering consensus, attacks, the kappa cliff, edge cases, and CLI JSON/error handling.
```

## Field: Why Track 2 (Tools & Infrastructure)

```
Subnet Guard is pure tooling for subnet builders: it deploys no subnet, spends no testnet or mainnet TAO, and touches no user funds. It gives every current and future subnet owner a pre-launch safety check for the most expensive class of subnet bugs — incentive bugs — plus detectors they can wire into validator/miner review. Infrastructure that makes other subnets safer is exactly what this track exists for.
```

## Field: Links

```
GitHub repo (open source, MIT): REPO_URL
Demo video (90 seconds): VIDEO_URL
```

## Field: Roadmap / what's next

```
- Import real metagraph/weight snapshots (read-only) to audit live subnets with the same detectors.
- Bond/EMA dynamics and multi-epoch simulation, including copying-with-lag and adaptive attackers that jitter fingerprints/weights to probe detector thresholds.
- Scoring-function plugin API plus sybil-resistant scoring templates (response deduplication, marginal-contribution scoring) so designers can A/B a fix against the same attacks.
- HTML report export for subnet governance reviews.
```

## Field: Limitations (honesty notes — include if the form has an
## "anything else" / additional-notes field; otherwise keep for Q&A)

```
Subnet Guard is a design-time simulator, not a chain client and not a mainnet emission predictor. Consensus is a simplified Yuma-like model (row-normalised weights, kappa-quantile clipping, vtrust, dividends) without bonds/EMA dynamics, tempo, or registration costs; miner quality and response fingerprints are synthetic; detector thresholds would need calibration on live data, and flags are evidence for human review, not auto-punishment. The findings are directional: sybil uplift >> 1 under per-identity scoring, the two kappa cliffs, and copying raising vtrust.
```

---

## Pre-submit sanity (do not paste)

- [ ] `REPO_URL` / `VIDEO_URL` / `[TEAM / BUILDER NAME]` replaced everywhere
      (this file, README, X_POST.md).
- [ ] Repo is public, README renders, `python3 -m subnet_guard demo` works
      from a fresh clone.
- [ ] Video link opens without login.
- [ ] Submitted before **2027-01-19 23:59 (UTC+8)**; confirmation
      screenshot saved.
- [ ] If selected as a winner: KYC ready (prize paid in USDC).
