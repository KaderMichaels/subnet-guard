# X post — Subnet Guard (HackQuest Bittensor, Track 2)

> **FINAL — ready to post, repo link live.** Attach `assets/demo-video-90s.mp4`
> to the main post. X wraps links to 23 characters; re-check the composer
> counter after pasting. Verify any @handles in-app before tagging.

## Main post (single-post version)

```
Subnet owners find incentive bugs after mainnet — when emissions pay for them.

Subnet Guard rehearses the attacks first: sybil, collusion, weight-copying, lazy miners. Offline, zero deps.

Sybil x8 = 6.6x uplift. 🧵👇
https://github.com/KaderMichaels/subnet-guard
#Bittensor #TAO
```

## Thread version (post 1 = hook; reply-chain the rest)

### 1/6 — hook

```
Your subnet scoring function is an economic mechanism. It will be attacked.

Question is whether you find out before launch, or after emissions pay for it.

I built Subnet Guard: an offline attack simulator + anti-cheat harness for Bittensor subnet designers. 🧵
```

### 2/6 — sybil

```
Attack 1: sybil.

One operator, 8 identities, identical work. If validators pay per-identity, it captures 17.6% of emissions — 6.6x one honest miner. 16 identities: 32.3%, 12.1x.

Consensus can't fix per-identity scoring. Your scoring function must.
```

### 3/6 — collusion + kappa cliff

```
Attack 2: validator ring.

2 validators (31% of stake) boost their weak miners, zero everyone else. Kappa clipping caps them at 2.3%.

But sweep kappa: too low, ring takes 32.9%. Above the honest stake share, ring takes 100%.

Safe kappa is a band. Sweep finds it.
```

### 4/6 — weight copying

```
Attack 3: weight copying.

3 validators copy the leader's weights instead of scoring. Zero work — yet mean vtrust RISES (0.908 → 0.924). Copying pays.

So vtrust alone won't catch lazy validators. Subnet Guard's detector flags all 6 identical weight pairs, with evidence.
```

### 5/6 — how it works

```
How it works: pure Python, zero deps, no chain, no TAO, no network.

git clone https://github.com/KaderMichaels/subnet-guard
python3 -m subnet_guard demo

Five scenarios, attacker uplift, explainable flags, --json everywhere, 26 tests. Seeded = reproducible.
```

### 6/6 — close / CTA

```
Built for the HackQuest Bittensor Global Hackathon, Track 2: Tools & Infrastructure.

Plug in your scoring function, keep the attacks + detectors, and check your design before mainnet does it for you.

https://github.com/KaderMichaels/subnet-guard
#Bittensor #TAO #HackQuest
```

## Posting notes

- Numbers are from the committed reference run (seed 7, 32 miners,
  8 validators, κ = 0.5) — same as README/`examples/`, so anyone clicking
  through can reproduce them in one command.
- If the form asks for the X post link, post first, then paste the post URL
  into the HackQuest submission (see `PUBLISH_CHECKLIST.md` for order).
- Pin the thread to the profile until judging ends (optional).
