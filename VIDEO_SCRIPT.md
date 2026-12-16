# Demo video script — Subnet Guard (90 seconds)

> **Not recorded yet.** One continuous terminal recording + voiceover.
> Total narration = 208 words ≈ 86–96 s at a calm pace (130–145 wpm). Every number spoken
> appears on screen in the same shot — no claims without receipts.
> Replace `https://github.com/KaderMichaels/subnet-guard` in the closing shot once the repo is public.

## Before recording (2 minutes)

```bash
cd subnet-guard            # fresh clone of the public repo
python3 -m subnet_guard demo   # warm-up run: confirm it works, then clear
clear
```

- Terminal: full-screen, font ≥ 18 pt, dark theme, window ≈ 100×35 so no
  line wraps. Hide other windows/notifications; silence chat apps.
- Recorder (any one): macOS QuickTime (⌘⇧5) / OBS Studio / asciinema
  (`asciinema rec demo.cast`, then convert or upload the cast). Record
  voiceover live, or record silent and narrate over the edit — the script
  below works for both.
- Type commands by hand (don't paste) — judges trust typed commands.
  Each command finishes in <1 s; the pauses are for narration, not waiting.
- Do one full rehearsal. If a take goes wrong, restart from `clear`;
  the whole thing is 90 seconds.

## Shot list + narration

### 0:00–0:12 — Hook (terminal idle, cursor blinking)

**Narration:**
> "Subnet owners usually discover incentive bugs after mainnet — when real
> emissions pay for them. Subnet Guard lets you rehearse the attacks first:
> offline, deterministic, zero dependencies."

### 0:12–0:32 — Sybil attack

**Type:**
```bash
python3 -m subnet_guard attack sybil --sybils 16
```

**On screen:** `attacker share=32.31%  if honest single=2.67%  uplift=12.088x`
and the `duplicate-responses` flag.

**Narration:**
> "Attack one: sybil. One operator splits into sixteen identities serving
> identical work. If validators pay per identity, it captures thirty-two
> percent of emissions — twelve times what one honest miner earns. And the
> detector flags the duplicate responses, with evidence."

### 0:32–0:52 — Collusion ring

**Type:**
```bash
python3 -m subnet_guard attack collusion
```

**On screen:** ring capped at `attacker share=2.29%`, 5 flags
(collusion-suspect ×2, low-vtrust ×2, weight-copying).

**Narration:**
> "Attack two: a validator ring. Two validators holding thirty-one percent
> of stake boost their own weak miners and zero everyone else. Kappa
> clipping caps them at two point three percent — and five flags name the
> ring: collusion-suspect, low vtrust, weight-copying."

### 0:52–1:12 — The kappa cliff (the money shot — slow down here)

**Type:**
```bash
python3 -m subnet_guard sweep --values 0.3,0.4,0.5,0.6,0.7
```

**On screen:** attacker share 0.329 → 0.029 → 0.023 → 0.026 → **1.000**.

**Narration:**
> "But sweep kappa, and there's a cliff. Too low, and the ring takes
> thirty-three percent. In the safe band, two to three percent. But above
> the honest stake share — kappa zero point seven — the ring caps every
> honest miner at zero and takes one hundred percent. Safe kappa is a band
> that depends on your stake distribution. The sweep finds it before
> mainnet does."

### 1:12–1:30 — Proof + close

**Type:**
```bash
python3 -m unittest discover -s tests
```

**On screen:** `Ran 26 tests ... OK`. Then (optional, if time) show the
repo README headline table / `examples/` folder.

**Narration:**
> "Twenty-six tests pin these behaviours, every command speaks JSON, and
> the seeds make every number reproducible. Subnet Guard: check whether
> your design pays for cheating — before mainnet checks for you. Repo
> linked below."

**End card (2 s, text overlay or spoken):**
`Subnet Guard — https://github.com/KaderMichaels/subnet-guard — HackQuest Bittensor, Track 2`

## Command sequence (copy-paste for rehearsal)

```bash
clear
python3 -m subnet_guard attack sybil --sybils 16
python3 -m subnet_guard attack collusion
python3 -m subnet_guard sweep --values 0.3,0.4,0.5,0.6,0.7
python3 -m unittest discover -s tests
```

Expected key outputs (seed 7 defaults — if yours differ, you're not on a
clean clone):

```
attacker share=32.31%  if honest single=2.67%  uplift=12.088x
attacker share=2.29%   ... flags (5): [high] weight-copying ... collusion-suspect x2, low-vtrust x2
kappa=0.3: attacker_share=0.329005 ... kappa=0.7: attacker_share=1.0
Ran 26 tests in ... OK
```

## Upload notes

- Title: `Subnet Guard — rehearse subnet attacks before mainnet (HackQuest Bittensor Track 2)`
- Description: one-liner + `https://github.com/KaderMichaels/subnet-guard` + the four commands above, so viewers
  can reproduce without scrubbing the video.
- Visibility: public or unlisted is fine as long as the link opens without
  login — test it in a private/incognito window before submitting.
- Put the final link in `SUBMISSION.md` (`VIDEO_URL`) and attach the video
  file itself to the X main post if possible.
