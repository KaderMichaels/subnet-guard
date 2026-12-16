# Subnet Guard

![Subnet Guard banner](assets/banner.svg)

**Repo:** https://github.com/KaderMichaels/subnet-guard

![The kappa cliff](assets/chart-kappa-cliff.svg)

![Attacker uplift by scenario](assets/chart-attacker-uplift.svg)

**Offline incentive simulator + anti-cheat test harness for Bittensor subnet designers.**

Subnet owners usually discover incentive bugs *after* mainnet, when real
emissions pay for them: sybil operators multiplying their share, validator
rings boosting their own miners, lazy validators copying weights instead of
scoring. Subnet Guard lets you rehearse those attacks against your scoring
design **before** launch — deterministically, in seconds, with no chain, no
TAO, no keys and no network.

Built for HackQuest Bittensor **Track 2: Tools & Infrastructure**.

## The problem

A subnet's scoring function is an economic mechanism, and every mechanism
gets attacked. The classic failure modes are well known — one operator
splitting into many sybil identities, a validator ring boosting its own
miners, validators copying each other's weights instead of doing scoring
work, replay pools serving one cached answer — yet a subnet designer has no
lightweight, offline way to ask two basic questions before committing stake
and emissions:

1. **Does my design pay for cheating?** (How much more does an attacker earn
   than playing honestly?)
2. **Would I even see it?** (Is the attack detectable from weights and
   responses alone, with evidence I can show the operator?)

Testing on mainnet answers both questions at full price. Subnet Guard
answers them on a laptop.

## The solution

A zero-dependency Python CLI that models a Bittensor-style subnet — miners
with true work quality, strategy, controlling owner and response
fingerprint; validators with stake and weights; Yuma-like kappa-clipped
consensus with vtrust and dividends — and layers on:

1. **Attack scenarios** that mutate an honest baseline and report attacker
   **uplift**: emission captured vs. playing as one honest miner.
   Uplift ≫ 1 means your design pays for the attack.
2. **Explainable detectors** (duplicate responses, weight-copying cosine,
   collusion concentration, low vtrust). Every flag carries its evidence
   numbers, so a flagged operator can be shown *why* — threshold-based and
   auditable, not a black box.
3. **Parameter sweeps** (e.g. kappa) and **health metrics** per epoch:
   Gini of incentive, top-5 share, Pearson correlation between true quality
   and pay, honest-miner share, mean vtrust.

Everything is deterministic given a seed, runs offline, and emits JSON for
scripting (`--json` on every command).

## Install

Requires Python ≥ 3.10. Zero dependencies — nothing to download, no network
calls anywhere in the codebase.

```bash
git clone https://github.com/KaderMichaels/subnet-guard subnet-guard
cd subnet-guard

# Option A: run straight from source (no install step)
python3 -m subnet_guard demo

# Option B: install the `subnet-guard` console script
pip install -e .
subnet-guard demo
```

## Quick start

```bash
python3 -m subnet_guard demo                                  # all five scenarios
python3 -m subnet_guard simulate                              # honest baseline only
python3 -m subnet_guard attack sybil --sybils 16              # one attack, bigger
python3 -m subnet_guard attack collusion --ring-validators 2 --json
python3 -m subnet_guard sweep --scenario collusion --values 0.3,0.4,0.5,0.6,0.7
python3 -m unittest discover -s tests                         # 26 tests, stdlib only
```

Sample outputs from these exact commands are committed under
[`examples/`](examples/) (`demo.txt`, `demo.json`, `sweep-kappa.txt`,
`attack-sybil-16.json`, `scenarios.json`), so the headline numbers below can
be checked without running anything.

### CLI reference

| Command | What it does |
|---|---|
| `simulate` | Honest baseline epoch: metrics + detector flags (expect none). |
| `attack <scenario>` | One attack vs. the honest baseline, with attacker share and uplift. Scenarios: `honest`, `sybil`, `collusion`, `weight-copying`, `lazy`. |
| `demo` | All five scenarios back to back — the 30-second tour. |
| `sweep` | Re-run a scenario across kappa values to find the safe band. |

Common flags: `--seed` (default 7), `--miners` (32), `--validators` (8),
`--kappa` (0.5), `--json`. Attack flags: `--sybils` (8),
`--ring-validators` (2). Sweep flags: `--scenario` (collusion),
`--values` (comma-separated kappas). Invalid input (kappa outside (0, 1],
`--sybils 0`, a ring larger than the validator set, …) exits with code 2
and a one-line error — never a traceback.

## Attack model

Each scenario starts from the same honest baseline (32 miners, 8 validators,
seed 7 unless overridden) and changes exactly one thing:

| Scenario | Attacker | Mechanism |
|---|---|---|
| `sybil` | 1 miner operator | Splits into N identities (default 8) serving the same work at the same quality with near-identical response fingerprints. Validators score each identity on its quality, so per-identity scoring multiplies the operator's share. |
| `collusion` | Validator ring + its miners | The largest validators (default 2, ≈31% of stake) zero-weight every honest miner and boost 3 low-quality ring miners. Kappa clipping is the only thing capping the take. |
| `weight-copying` | Lazy validators | 3 validators copy the largest validator's weights verbatim instead of scoring. They do no work, yet agree with consensus — so vtrust *rewards* them. |
| `lazy` | Replay pool | 6 miners return one cached low-quality answer (quality 0.15), suspiciously fast and identical. |

**Uplift** is measured against the same operator playing as a *single*
honest miner of the same quality, so uplift 1.0× = "attack pays nothing"
(verified by test: `--sybils 1` gives exactly 1.0× and zero flags).

Detectors run on every epoch, honest or attacked:

| Flag | Signal | Threshold |
|---|---|---|
| `duplicate-responses` | Miner response fingerprints near-identical (sybil / replay pool) | cosine ≥ 0.98 |
| `weight-copying` | Validator weight vectors near-identical | cosine ≥ 0.999 |
| `collusion-suspect` | ≥50% of a validator's weight on its top 3 miners, ≥2 of them below median quality | concentration ≥ 0.5 |
| `low-vtrust` | Validator strongly disagrees with consensus | vtrust < 0.5 |

## Measured results (seed 7, 32 miners, 8 validators, κ = 0.5)

| Scenario | Result |
|---|---|
| Honest baseline | quality↔pay correlation **0.968**, zero flags |
| Sybil: 1 operator → 8 identities | **17.6%** of emissions, **6.6× uplift**, flagged as duplicate-response cluster |
| Sybil: 1 operator → 16 identities | **32.3%** of emissions, **12.1× uplift** |
| Collusion: 2 validators (31% stake) boost 3 weak miners | ring capped at **2.3%** by kappa clipping; 5 flags (collusion-suspect ×2, low vtrust 0.023 ×2, weight-copying) |
| Weight copying: 3 validators copy the leader | mean vtrust *rises* 0.908 → **0.924** — copying pays; detector flags all 6 identical pairs |
| Lazy replay pool: 6 miners, one cached answer | **7.0× uplift**, flagged as duplicate cluster |

Two readings worth noting:

- **Sybil uplift is the design smell.** Consensus cannot fix per-identity
  scoring: if validators pay each identity for the same work, splitting
  multiplies income almost linearly (6.6× at 8, 12.1× at 16). The fix lives
  in the scoring function — deduplicate responses or score marginal
  contribution — and the duplicate-response detector is what makes the
  attack visible in the first place.
- **Collusion uplift (5.9×) flatters the ring** because its miners are the
  weakest on the subnet, so the honest-single baseline is tiny. The number
  that matters is the *share*: 2.3%, i.e. kappa clipping works — at this
  kappa. Which brings us to the cliff.

### The kappa cliff (found by `sweep`)

Sweeping κ against the collusion ring exposes a cliff subnet owners should
know about:

```
kappa=0.3: attacker_share=0.329  quality_corr=0.022
kappa=0.4: attacker_share=0.029  quality_corr=0.944
kappa=0.5: attacker_share=0.023  quality_corr=0.940
kappa=0.6: attacker_share=0.026  quality_corr=0.910
kappa=0.7: attacker_share=1.000  quality_corr=-0.375
```

κ too low lets a minority ring's boost through unclipped (32.9% of
emissions, quality correlation collapses to 0.02). But κ **above the honest
stake share** is catastrophic in the other direction: a ring that
zero-weights everyone else caps every honest miner's consensus weight at 0,
handing the ring 100% of emissions. Safe κ lives in a band that depends on
your validator stake distribution — exactly what the sweep is for.

## Using it on your own subnet design

- Plug your scoring function in as validator weights (`honest_weights` in
  `model.py` is the placeholder), keep the attacks and detectors, and
  re-run. If sybil uplift stays ≫ 1, your scoring pays per-identity instead
  of per-unit-of-work — deduplicate responses or score marginal
  contribution before launch.
- Sweep κ against your expected stake distribution; stay off both cliffs.
- Wire detector flags into validator/miner review: they are threshold-based
  and auditable, not a black box.
- Script it: every command takes `--json`, seeds make runs reproducible,
  and the 26-test suite (`python3 -m unittest discover -s tests`) pins the
  headline behaviours — including the kappa cliff, the sybil=1 sanity
  check, and CLI error handling.

## Layout

```
subnet_guard/
  model.py      miners, validators, honest baseline generation
  consensus.py  Yuma-like kappa-clipped consensus, owner aggregation
  attacks.py    sybil / collusion / weight-copying / lazy scenarios
  detectors.py  explainable anti-cheat flags with evidence
  metrics.py    Gini, top-share, quality correlation, summaries
  cli.py        simulate / attack / sweep / demo (--json everywhere)
tests/          26 unittest cases (consensus, attacks, kappa cliff,
                edge cases, CLI JSON + error handling)
examples/       committed sample outputs (txt + JSON) for every command
```

## Limitations & honesty notes

This is a **design-time simulator**, not a chain client:

- Consensus is a simplified Yuma-like model: row-normalised weights,
  stake-weighted kappa-quantile clipping, vtrust from agreement with
  consensus, dividends ∝ stake × vtrust. No bonds/EMA dynamics, no tempo,
  no registration or burn costs, no multi-epoch adaptation.
- Miner quality and response fingerprints are synthetic; real scoring noise,
  latency and task heterogeneity will move the exact numbers. The
  *direction* of each result (sybil uplift ≫ 1 under per-identity scoring,
  the two kappa cliffs, copying raising vtrust) is the finding, not the
  third decimal.
- Detectors use fixed similarity/concentration thresholds tuned for the
  simulated signals; on a live subnet they would need calibration against
  real response/weight distributions, and a determined attacker who jitters
  responses or weights can evade any single threshold — which is why flags
  carry evidence for human review instead of auto-punishing.
- It answers "does my incentive design pay for cheating, and would I see
  it?" — it does not predict mainnet emissions. No network calls are made
  anywhere in the codebase.

## Roadmap

- Import real metagraph/weight snapshots (read-only) to audit live subnets
  with the same detectors.
- Bond/EMA dynamics and multi-epoch simulation, including
  copying-with-lag (copy last epoch's consensus) and adaptive attackers
  that jitter fingerprints/weights to probe detector thresholds.
- Scoring-function plugin API plus sybil-resistant scoring templates
  (response deduplication, marginal-contribution scoring) so a designer can
  A/B a fix against the same attacks.
- HTML report export for subnet governance reviews.

## License

MIT
