# Project selection: why OpenEnv

All facts below were checked on **2026-09-14** (reading code, GitHub API, Hugging Face Hub API, literature). Rejections are **contextual** (course criteria, our profile and hardware), not judgments about the quality of the projects. Where data is missing, we say so.

## Context

- **Course:** MC851-A (UNICAMP, 2s2026) is about Free Software. We study a FOSS community's dynamics, find contribution points and run a project. Stages and weights are in [`PDD.md`](PDD.md).
- **Team:** two undergraduates, strong in Python/ML.
  - One of us does undergraduate research (PIBIC) on LLM agents for e-commerce, took a Reinforcement Learning course, and works in an AI trust/security/forensics lab.
- **Hardware and time:** MacBook Air M2 8 GB, no GPU, cheap LLM APIs, local development, ~8 h/week per person for ~9–10 weeks.
- **Why we were choosing again:** our first pick, Open WebUI, uses a custom license since v0.6.6 that is not OSI-approved and requires a CLA. For a Free Software course we restarted the choice with a free license as the entry gate.

### Criteria, in elimination order

0. **Free license (gate).** All five candidates pass (MIT, Apache-2.0, BSD-3-Clause).
1. **Reproducibility (filter, not a goal).** It must run on a machine like ours, on any OS.
2. **Openness to external contributors.** We can't depend on discretionary approval before starting, given the course's fixed deadlines.
3. **Fit and scope.**
   - A relevant contribution with real AI substance, good for a CV, not mechanical or procedural.
   - Feasible in the time available; a merged PR is a bonus, not a requirement.
   - Our explicit fear: finding out too late that the contribution makes no sense.
4. **Tie-break.**

---

## Chosen: OpenEnv (`huggingface/OpenEnv`)

- **Numbers and governance:**
  - 2,579 stars, BSD-3-Clause;
  - technical committee of 11 organizations since 06/2026: Meta-PyTorch, Reflection, Unsloth, Modal, Prime Intellect, Nvidia, Mercor, Fleet AI, Microsoft, Hugging Face, RadixArk;
  - public RFC process.
- **Preliminary project direction** (to be confirmed at the 16/10 stage):
  - an empirical audit of reward integrity (reward hacking) and learnability of the environments;
  - it implements the statistical level (level 4) of RFC 008, which maintainers explicitly leave to "operators" with compute and models. We take that role with cheap APIs, without colliding with the RFC author, who is working on levels 1–3.
- **Why it's feasible for us:**
  - it runs without Docker for ~20 of the 39 environments;
  - estimated API cost US$ 30–80;
  - it produces a tool, a public dataset and a report in the official schema even without a merge.
- **Our CV score for it:** 8/10.

---

## Pi (`earendil-works/pi`): dropped early

**What it is and does well**
- 105,073 stars, MIT, TypeScript, created 08/2025.
- A minimalist agent harness with 4 tools (read, write, edit, bash); everything else comes through TypeScript extensions.
- Created by Mario Zechner; acquired in 04/2026 by Earendil (Armin Ronacher).
- Discord and public RFCs at rfc.earendil.com.

**Activity**
- ~1,677 commits in 12 weeks (~140/week), mostly by the core team straight to `main`.
- 69 open PRs; only 20% of the last 100 closed PRs were merged.
- Zero "good first issue" labels.

**Why not (decisive):**
- `CONTRIBUTING.md` says issues and PRs from new contributors are **auto-closed by default**.
- A maintainer must reply `lgtmi` (unlocks issues) or `lgtm` (unlocks issues and PRs), and you must not open a PR before getting `lgtm`. Automation is blocked permanently.
- In a semester with fixed deadlines, needing discretionary approval before we can even start is a structural risk.

**Why not (secondary):**
- TypeScript is outside our Python/ML profile.
- Development is company-driven, so there is little "community dynamics" to analyze as a contributor. It would be a great case study of governance in the era of LLM-generated PRs, though.

**When it would have been the right choice:** if our goal were to study defensive governance, or if we already had `lgtm`.

---

## OpenHands (`OpenHands/OpenHands`): dropped in the second round

**What it is and does well**
- The famous repo (formerly All-Hands-AI): 87,891 stars, MIT, now 95% TypeScript (Electron/React app).
- The Python core moved to `OpenHands/software-agent-sdk`: 1,111 stars, 549 open issues, SWE-bench Verified 77.6 (badge), technical report arXiv 2511.03690, Slack.
- Event-stream architecture (Actions/Observations); local or Docker/K8s runtime through an Agent Server.
- **The most welcoming community in numbers:**
  - 84% merge rate in the last 100 closed PRs, from 20 authors (an internal bot accounts for 51 of the 84 merges);
  - 26 "good first issue" labels.

**Why not**
- **The repository split dilutes the project.** The impressive numbers belong to the TypeScript app; a Python contribution would go to a much less visible SDK.
- **Hardware:** the full experience needs a heavy Docker runtime, which is hard on 8 GB.
- **Competition:** the most contested topic of the five (autonomous software-engineering agents).
- **Size:** a very large system to map before contributing in depth within the deadline.

**When it would have been the right choice:** if the priority were a guaranteed merge and structured onboarding.

---

## edge0 (`Edge0-AI/Edge0`): failed the reproducibility filter

**What it is and does well**
- Created 2026-09-08, six days before our analysis; 1,695 stars, Apache-2.0, Python on MLX.
- An on-device MoE inference engine:
  - experts kept on SSD, loaded on demand;
  - Recover-LoRA;
  - a prerouter (+59% decode speed).
- Models: Edge0-35B-A3B (23 GB on disk, ~2.9 GiB active RAM) and Edge0-8B-A1B (4.2 GB, ~1.0 GiB).
- Official benchmarks on a Mac mini M4 Pro 24 GB: 23.9–25.3 tok/s (8B).
- A real company behind it (edge0.ai, on-device AI).
- Trivial install (venv + `pip install -e`), unit tests that run without weights, a versioned benchmark script, per-subsystem docs.

**Why not**
- **Apple Silicon only.** It runs only on macOS; the CUDA backend is an empty slot, so both of us would need an M-series Mac.
- **Doesn't reproduce on our class of machine.** Issue #17 reports 0.7–0.8 tok/s on an M1 8 GB, ~30× below the documented numbers.
  - The maintainer answered with `EDGE0_PREWARM=1` and `MLX_CACHE_LIMIT_MB=1024` and asked for traces. That's a real opportunity, but a conditional one.
- **Almost no community or history** for the overview stage (1.5 pts):
  - six days old, 2 commit authors;
  - ~99 PR numbers used in one week;
  - no CONTRIBUTING, code of conduct or templates.
- **Risk of pivot or abandonment,** typical of a project that just went viral.

**When it would have been the right choice:** if both of us had Apple Silicon *and* the project were exactly the performance anomaly in #17.

---

## browser-use (`browser-use/browser-use`): runner-up, tied with OpenEnv on score

**What it is and does well**
- 114,607 stars, MIT, Python 3.11+, v0.13.10, created 10/2024.
- Architecture: direct CDP (`cdp-use`) and a 1,406-line DOM serializer, which is the heart of the product.

**Activity**
- 550 commits in 12 weeks, 237 of them in the last 4.
- 271+ open PRs and growing (oldest: 241 days).
- A stale bot closes PRs after 59 days.

**Contributors and business model**
- 79% of recent commits come from 5 employees.
- ~10 external contributors had a PR merged in 11 days (small, single-topic patches).
- Duplicate-PR farming; no CLA, no "good first issue", weak triage.
- US$ 17M seed round (Felicis, 03/2025).
- **Open core:**
  - `AGENTS.md` tells agents to recommend the paid model and cloud;
  - the evaluation CI calls a private platform and is closed to outsiders;
  - the Python core is in maintenance while a Rust runtime is being built.

**Our best idea for it, and how it held up**
- Two initial ideas fell apart on verification:
  - issue #5747 (performance degradation) already had 2 of 4 proposals implemented, so it's noise;
  - the sensitive-data leak cluster has a real bug, but there's already a third-party PR (#5709), duplicates, and a security policy that requires private disclosure.
- The best contribution we found was strong. **"BU-Inject"** is an offline prompt-injection benchmark plus a lightweight guard integrated without touching the core.
  - The code has no injection defense.
  - External PR #5241 was closed by the stale bot on 09/14 without review.
  - Issue #4763 (data:/blob: URLs bypassing `allowed_domains`) has had no answer since April.
  - StakeBench (arXiv 2606.13385) measured 41.7–68.6% injection success against browser-use.
- It scored 36/40 and 8/10 for CV, the same as the OpenEnv direction, and was our recommendation in an intermediate round.

**Why it lost the tie-break** (contextual reasons, not quality; the difference was small):
1. **The project doesn't ask for this work.** An evaluation-harness proposal (#5057) has been ignored since 06/2026, and the company runs a competing private evaluation platform. In OpenEnv the lane is written in the RFC and reserved for whoever has compute.
2. **Crowded literature** (StakeBench, BrowseSafe-Bench, WARD, WASP, TRAP), versus an OpenEnv corpus that has never been audited.
3. **A weaker bridge to RL,** which connects the RL course and our undergraduate research.
4. **Heavier machine load:** 15–30 h of Chromium on an 8 GB Mac, versus in-process Python environments.
5. **OpenEnv was our original preference.**
6. **Richer community material for the course:** committee, RFCs, the "agentic-first" culture.

BU-Inject remains a legitimate plan B.

**When it would have been the right choice:** if our central question were "can this agent be hijacked by a web page?" instead of "does this environment teach anything, or can it be hacked?".

---

## Comparison

| | OpenEnv | Pi | OpenHands | edge0 | browser-use |
|---|---|---|---|---|---|
| Stars (2026-09-14) | 2,579 | 105,073 | 87,891 (app) · 1,111 (SDK) | 1,695 | 114,607 |
| License · language | BSD-3-Clause · Python | MIT · TypeScript | MIT · TypeScript app + Python SDK | Apache-2.0 · Python/MLX | MIT · Python |
| Runs on our hardware? | Yes (~20 of 39 envs without Docker) | Yes | Partly (heavy Docker runtime) | No (Apple Silicon only; 0.7–0.8 tok/s on M1 8 GB) | Yes, but heavy (Chromium) |
| Open to external contributors | RFC process, public committee | Auto-closes new contributors without `lgtm` | Very open (84% merge, 26 good first issues) | Too new to tell | Many open PRs, stale bot, weak triage |
| Fit with our profile | Strong (Python, RL, evaluation) | Weak (TypeScript) | Medium (contribution lands in the SDK) | Weak (systems/inference) | Strong (Python, agent security) |
| Exit reason | **Chosen** | Contribution gate | Fit and scope | Reproducibility filter | Tie-break (small difference) |

## Short justification (for the video)

We picked OpenEnv because it cleared every filter we set:
- a free license;
- it runs on our laptops;
- a public process for external contributors;
- a Python/RL profile that matches ours.

On top of that, the project itself describes a contribution area it doesn't cover. edge0 didn't reproduce on our hardware, Pi auto-closes contributions from newcomers, and OpenHands spreads its Python core across a less visible SDK. browser-use came very close; OpenEnv won the tie-break because of its link to reinforcement learning, a lighter machine load, and a richer community to study in a Free Software course.
