# Publish checklist — Subnet Guard

> **Nothing here is done yet.** The code, docs and sample outputs are
> submission-ready locally; publishing (GitHub repo, video upload, X post,
> HackQuest form) is done by hand, in this order. Total hands-on time:
> ≈45–60 minutes including the video take.
> Deadline: **2027-01-19 23:59 (UTC+8)** — do not leave this to the last day;
> aim to submit at least 48 h early in case the form or a link misbehaves.

## 0. Final local check (5 min)

```bash
cd bittensor-tools
python3 -m unittest discover -s tests        # expect: Ran 26 tests ... OK
python3 -m subnet_guard demo                 # expect: 5 scenarios, sybil 6.6x
python3 -m subnet_guard sweep --values 0.3,0.4,0.5,0.6,0.7   # kappa cliff
```

- [ ] All three match the README numbers (honest corr 0.968, sybil ×8
      17.6%/6.6×, collusion capped 2.3%, kappa 0.7 → attacker_share 1.0).
- [ ] No secrets in the tree (already scanned: no keys/tokens/passwords;
      re-scan if anything was added since).
- [ ] Decide on the process docs (`SUBMISSION.md`, `X_POST.md`,
      `VIDEO_SCRIPT.md`, this file): keeping them in the public repo is
      fine and shows the work — just replace placeholders first (step 2).
      Deleting them before the first commit is also fine.

## 1. Create the public GitHub repo (10 min)

- [ ] Repo name: **`subnet-guard`** (if taken under your account, fall back
      to `bittensor-subnet-guard` — then update the clone line in README).
- [ ] Visibility: **Public**. Do **not** initialise with README/.gitignore/
      license (the local tree already has all three; an initialised repo
      causes a merge conflict on first push).
- [ ] Description (paste into the repo "About"):
      `Offline incentive simulator + anti-cheat test harness for Bittensor subnet designers — rehearse sybil/collusion/weight-copying attacks before mainnet. Zero dependencies.`
- [ ] Topics: `bittensor`, `tao`, `subnet`, `incentive-design`, `sybil`,
      `anti-cheat`, `simulator`, `hackquest`
- [ ] Website field: leave blank until the video exists, then set it to the
      video link.

## 2. Replace placeholders, then push (10 min)

- [ ] Replace `REPO_URL` with the real repo URL in: `README.md`,
      `SUBMISSION.md`, `X_POST.md`, `VIDEO_SCRIPT.md`
      (`grep -rn REPO_URL .` should return nothing afterwards, except this
      checklist's own mentions).
- [ ] Replace `[TEAM / BUILDER NAME]` in `SUBMISSION.md`.
- [ ] Push:

```bash
cd bittensor-tools
git init
git add .
git status            # eyeball the file list: code, tests, examples, docs only
git commit -m "Subnet Guard: offline incentive simulator + anti-cheat harness for Bittensor subnet designers"
git branch -M main
git remote add origin REPO_URL
git push -u origin main
```

- [ ] Open the repo page logged-out (or incognito): README renders, tables
      intact, `examples/` files visible, MIT license detected by GitHub.
- [ ] Fresh-clone smoke test in a temp folder — this is exactly what a
      judge does:

```bash
git clone REPO_URL /tmp/subnet-guard-check && cd /tmp/subnet-guard-check
python3 -m subnet_guard demo
python3 -m unittest discover -s tests
```

- [ ] Optional but nice: tag the submission state
      (`git tag v0.1.0 && git push origin v0.1.0`) so later commits can't
      confuse judging.

## 3. Record + upload the demo video (15–20 min)

- [ ] Follow `VIDEO_SCRIPT.md` (90 s, 4 commands, narration provided).
      Record from a fresh clone so the closing `REPO_URL` is real.
- [ ] Upload (YouTube unlisted/public, or the platform the form prefers).
      Title/description are in `VIDEO_SCRIPT.md` § Upload notes.
- [ ] Test the link in an incognito window: plays without login.
- [ ] Put the link into `SUBMISSION.md` (`VIDEO_URL`) and the repo
      "About → Website" field. Commit the SUBMISSION.md change if that file
      is in the repo.

## 4. Post on X (5 min)

- [ ] Use `X_POST.md`: main post (attach the video file) + 6-post thread,
      `REPO_URL` replaced. All posts verified ≤280 chars even with a real
      link; still glance at the composer counter after pasting.
- [ ] Verify any @handles in-app before tagging (none are hard-coded).
- [ ] Copy the main post's URL — the HackQuest form may ask for it.

## 5. Submit on HackQuest (10 min)

- [ ] Open the 2026 Bittensor Global Hackathon submission form,
      **Track 2: Tools & Infrastructure ($3,000)** (already registered).
- [ ] Paste each field from `SUBMISSION.md` (project name, tagline, short
      description, problem, solution, demo results, how to run, tech stack,
      why Track 2, links, roadmap). If the form's fields differ, map by
      content — every block is self-contained.
- [ ] Links field: repo URL + video URL (+ X post URL if asked).
- [ ] Re-read the filled form once for leftover placeholders
      (`REPO_URL`, `VIDEO_URL`, `[TEAM...]`) before hitting submit.
- [ ] Submit **before 2027-01-19 23:59 (UTC+8)**; screenshot the
      confirmation page and note the submission ID if one is shown.

## 6. After submitting

- [ ] Don't force-push or rename the repo during judging; small doc fixes
      are fine, behaviour changes are not.
- [ ] Watch the repo issues + the email used for HackQuest registration.
- [ ] If selected as a winner: complete KYC promptly (prize paid in USDC);
      have a USDC receiving address ready.
- [ ] Roadmap items (metagraph import, plugin API) are post-hackathon —
      only start them if the project continues; they are not submission
      requirements.
