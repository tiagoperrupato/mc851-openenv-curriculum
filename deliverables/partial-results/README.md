# Partial results (2026-11-06)

This is the partial-results record of the project of Tiago Perrupato and Matheus Scatolin: implementing curriculum learning for OpenEnv as [RFC 013](../../rfc-013/013-task-sampling-and-training-evals.md) describes it.

**Reference milestone: 2026-11-06. Prepared and updated on 2026-11-08.** This document uses the current project state, including work completed on 2026-11-08; it is not evidence that those changes existed on 2026-11-06. At that date the final record was due on 2026-11-27 and the video on 2026-12-05; the [final results](../final-results/README.md) give the later state.

The measured results below are from the completed October pilot and trial. The new reference experiment is prepared, with its training code frozen and its analysis implemented; its ten full runs have not been verified. Tiny checks with the real model establish implementation consistency, not a new experimental result.

## Progress from 2026-10-22 to 2026-11-08

| Date | Delivered | Evidence |
|---|---|---|
| 2026-10-22 to 2026-10-28 | RFC review addressed; cost weighting removed from the proposal; missing-reward semantics settled and clarified for RFC 014 | RFC revisions, approval from `rycerzes` and successful CI on PR #1256 |
| 2026-11-08 | Sequential sampling, sampler metrics, configurable task ids, missing-reward handling and consistent cost accounting implemented | `rfc-013/samplers/` and its tests |
| 2026-11-08 | Task API in `reasoning_gym_env`, including the session factory, and a pinned copy used by the trainer | Fork commit `7186e70e9e0fe74c78a56b87f40d17a7c6698271`; source/hash tests |
| 2026-11-08 | `EvalSchedule` integrated into the batched MLX loop, with sampler metrics checked in the logs | Commit `6bfd19e`; schedule, loop and validator tests |
| 2026-11-08 | Reference tasks checked for overlap; expectations, reading rules and prediction committed before full runs | `analysis.overlap`, section 5 of `notes/expectations.md`, commit `cb7c2a7` |
| 2026-11-08 | Real-model checks passed on the 8 GB Mac; training code frozen | Both methods identical in 12/12 steps and 3 evaluations; five new logs validated; largest logged training peak 3.88 GB; freeze commit `9862aa72d93aa0b7ac3e77e3aaa8b8685c9fa191`, tag `reference-freeze` |
| 2026-11-08 | Reference analysis implemented independently of the frozen trainer | `analysis.reference`; synthetic-log tests for seed pairing, windows, intervals, degeneracy, overlap and repeat selection |

The fork commit is on [Matheus-F-Scatolin/OpenEnv](https://github.com/Matheus-F-Scatolin/OpenEnv); the other commits and the tag `reference-freeze` are in the repository where the project was developed, not in this one.

## What we show

Our roadmap of 2026-10-12 fixed six items, chosen so that the first three exist even if the experiment shows nothing.

### 1. A sampler library that follows the RFC

`rfc-013/samplers/`: the `TaskSampler` protocol, `UniformSampler` and `CurriculumSampler`, written as if they were already in OpenEnv (standard library only, OpenEnv's docstring format, saved and restored state). The library now includes `SequentialSampler`, `metrics()`, `id_key` for the curriculum, missing rewards, and costs for every group or for none. The curriculum counts unscored rollouts and their spend while leaving them out of reward estimates.

- **Proof that it reproduces the pilot's sampler draw for draw:** `tests/samplers/test_pilot_parity.py` runs the library and the pilot's own sampler side by side for 125 steps on seeds 0, 1 and 2, with 2,000 and with 7 tasks per level, and finds the same tasks and the same probabilities at every step. A uniform sampler driven for 2,196 calls reaches the exact state the pilot's run stored.
- The library also has the cost-aware forms the experiment compared, kept as an option for the experiment: the revised RFC no longer proposes them (section 5), and the copy meant for OpenEnv will not have them.
- At the training-code freeze, all 412 project tests passed without a GPU and with no skips. The reference-analysis tests added afterwards also use no GPU; their fixtures are synthetic.

### 2. A second reading of our own pilot

Seven scripts reanalyse the pilot, five of them from its stored logs (`rfc-013/analysis/pilot_evidence/`); their output is `rfc-013/notes/results/pilot-evidence.txt`, and a test checks that they still reproduce it byte for byte. What they showed:

- The curriculum's answers were 2.4 times longer than uniform's, but choosing harder tasks explains a factor of only about 1.2; the rest was the two trained models moving apart.
- The RFC's weight formula predicted about twice as many useful groups as were observed. The 12 runs on the new seeds show the same (section 5).
- Computed on the pilot's numbers, the RFC's token-cost formula would send 20% to 23% of the training to a level the model already solves.
- All 100 test questions of the easiest level also appear in train.

### 3. Upstream activity, with dates

Checked through GitHub's read-only API on 2026-11-08. Dates are UTC.

| Item | Verified state |
|---|---|
| [PR #1252](https://github.com/openenv/OpenEnv/pull/1252), `finqa_env` seed fix | Merged 2026-10-13; released in v0.9.0 on 2026-10-15 |
| [PR #1253](https://github.com/openenv/OpenEnv/pull/1253), typos | Merged 2026-10-13; released in v0.9.0 |
| [PR #1444](https://github.com/openenv/OpenEnv/pull/1444), seed and episode ids | Merged 2026-10-19; released in v0.10.0 on 2026-10-22 |
| [PR #1256](https://github.com/openenv/OpenEnv/pull/1256), RFC 013 | Open, head `693135e6`, revised 2026-10-28. `rycerzes` approved on 2026-10-22; no maintainer review in the review list. Eleven successful CI checks and one neutral bot check at this head. |
| [Issue #1445](https://github.com/openenv/OpenEnv/issues/1445), RFC tracking | Closed as `not_planned` on 2026-10-28 in a triage pass. [Tiago's reply](https://github.com/openenv/OpenEnv/issues/1445#issuecomment-6486073814), posted 2026-10-29 UTC, remains its last comment: three scope proposals and a request to confirm or change them and reopen the issue. No answer after it. |
| [RFC 014, #1508](https://github.com/openenv/OpenEnv/pull/1508), and [#1528](https://github.com/openenv/OpenEnv/pull/1528) | Merged 2026-10-28. They cite RFC 013 as a proposal; this does not accept RFC 013. |
| Fork branches | `rfc-013-trial` holds the October code and results; `rfc-013-pilot` remains frozen. `feat/reasoning-gym-task-api` holds the Task API implementation. These are distinct from merged upstream contributions. |
| Latest release | [v0.12.0](https://github.com/openenv/OpenEnv/releases/tag/v0.12.0), published 2026-11-05. The experiment keeps its pinned dependencies. |

### 4. The ten-run check

Does the answer length split between the methods in seeds we had not seen? Five seeds × two methods × 30 steps (`rfc-013/notes/results/ten-run.md`). The curriculum's test answers were 20 or more tokens longer than uniform's in 1 of the 4 new seeds (Tiago predicted 3). The pilot's long curriculum answers were mostly an accident of its seed.

### 5. A trial with new seeds

Uniform sampling against the curriculum on seeds 1, 2 and 3, 5 million generated tokens per run, plus two cost-aware forms of the curriculum on the same seeds (`rfc-013/notes/results.md`, with its figures). Test success, curriculum minus uniform, in points:

| | Seed 0 (pilot) | Seed 1 | Seed 2 | Seed 3 |
|---|---|---|---|---|
| Per generated token | −7.7 | +5.5 | +18.3 | +14.4 |
| Per episode | +2.3 | +4.3 | +9.7 (+3.9 by the rule written before the runs) | +6.5 |

- The pilot's result, uniform ahead per token, did not repeat: the curriculum was ahead on every new seed, by both measures.
- The RFC's original token-cost formula learned less than the plain curriculum on every new seed (−4.3, −19.9 and −16.2 points per token). A corrected form matched it per token without beating it (+0.1, −3.1 and +1.6), the unit it was meant to improve (`rfc-013/notes/results/trial.md`). So the revised RFC drops weighting by cost: a measured null result that changed the proposal, and what the review of 2026-10-18 asked for.
- One run degenerated: the model learned to repeat its answer until the length limit, which the task's reward does not penalize. It stays in every table.
- The new trainer reproduced the pilot's logs step for step (370 and 158 steps), so the change of result is not a change of code.
- The weight formula treats the 8 answers to one task as independent. On levels 2 to 4 it predicted about twice the groups with signal that happened (observed / predicted 0.41 to 0.53 per method and level over whole runs), because those answers are not independent: the estimated correlation between two answers to one task is 0.43 to 0.60 in the last quarter of the runs, an estimate that also absorbs differences between seeds and learning within the window (`rfc-013/notes/results/calibration.md`). It ranks the levels; it is not a probability. The revised RFC says so.
- A run of 5 million generated tokens took 1.66 to 2.55 hours of machine time, 2.06 on average over the 12 runs of the new seeds (`rfc-013/notes/results/cost.md`, "Machine time per run").

Three seeds are a pattern, not a significance test.

### 6. The expectation we wrote before running, next to what was measured

`rfc-013/notes/expectations.md` was committed on 2026-10-12, before the first run, with the questions, Tiago's predictions and the rules for reading the results.

| Question | Prediction | Measured | By the rules written before |
|---|---|---|---|
| Curriculum answers 20+ tokens longer at step 30 | 3 of 4 seeds | 1 of 4 | Mostly the pilot seed's accident |
| Curriculum minus uniform, per token, seeds 1–2 | −5 | +11.9 | Better |
| Curriculum minus uniform, per episode, seeds 1–2 | +1 | +4.1 (+7.0 with the full window of each pair) | Better |
| Share of the easiest level, three cost formulas | 20% / 17% / 7% | 28.5% / 21.2% / 6.5% | — |
| RFC's cost formula minus uniform, per token, seeds 1–2 | −1 | −0.2 | At least as good; one of its two runs degenerated |

Two predictions were wrong: the sign per token, and the count of the ten-run check. We report them as they are. On seed 2 the per-episode numbers of section 5 read each pair of runs up to step 700; the rule written before the runs cut all of seed 2 at step 200, because one run stopped at step 223.

## Beyond the six items

- The cost-aware curriculum that the RFC proposed had never been run. It now has three formulas probed and two of them run on three seeds each. Neither beat the plain curriculum per token, so the RFC no longer proposes it.
- One command, `uv run --no-sync python -m analysis.report` in `rfc-013/`, regenerates every table and every figure of the trial from the stored logs, and gives identical files when run twice.
- The RFC was revised twice from what we measured. On 2026-10-16, pushed to PR #1256: the five places where it promised more than OpenEnv's code provides, the pilot explained again with the new seeds, a smaller request for OpenEnv's core, and the facts behind each change checked in the code; the default form of the curriculum counts cost in episodes. On 2026-10-22, in answer to the review: weighting by cost and the `cost` argument leave the curriculum, the protocol gains `metrics()`, the two hooks a trainer needs are stated, the over-prediction of the weight formula is reported, and the reference experiment narrows to uniform sampling against the curriculum on five new seeds.

## Difficulties

- **Upstream scope remains open.** The RFC has contributor approval and successful CI, but no maintainer review or answer to the three scope questions. #1445 is closed; the code of the reference experiment continues independently. The local implementation and a fork branch do not mean the core API is accepted upstream.
- **One machine for every run.** Tiago's Mac has 8 GB, and the pilot peaked at 15.3 GB: even tiny rehearsals there ran out of GPU memory (`Insufficient Memory`) on three launches, each passing only on a retry. Every real run is on Matheus's 24 GB Mac, one at a time. The 28 runs started between 2026-10-12 21:51 and 2026-10-13 22:35 UTC.
- **Repeating the pilot.** The model's chat template writes today's date into every prompt, so a run on another day saw other prompts. We fixed the date to the pilot's day before the first run; with it, the new trainer repeats the pilot step for step.
- **Checks without a record.** The logs of the checks meant to run before the experiments had not been pushed by 2026-11-08; they were added on 2026-11-10 and are in `rfc-013/trial/runs/gate*/`.
- **A rule that cut more than intended.** One run of seed 2 stopped at step 223, so the per-episode rule written before the runs read all of seed 2 only up to step 200. We report that number and, beside it, each pair of runs read to step 700.
- **Part of the proposal did not hold.** The token-cost formula of the RFC's first version learned less than the plain curriculum, and its corrected form only tied. The review of 2026-10-18 asked us to drop weighting by cost; the data agreed, so the RFC dropped it. The weight formula also over-predicts the groups with signal, by about 2× on levels 2 to 4.
- **What the task cannot test.** About 0.1% of the training answers got partial credit, so the trial says nothing about graded rewards; and all 100 test questions of the easiest level also appear in train.

## The reference experiment and what remains

The experiment compares `uniform` and `curriculum` on seeds 5 to 9, with 5 million generated training tokens per run and 1,000 fixed test tasks across ten levels. Main measures exclude every level with train/test question overlap: 800 questions for `rfc`, or 700 for the pre-registered `staircase` fallback. Tiago's prediction is +5 points per token and +4 per episode, ahead on 4/5 seeds in both measures; it is a prediction, not a result.

- **Ready:** samplers, published task levels, pinned environment, trainer integration, run lists, pre-registration, real-model tiny checks and the `reference-freeze` tag. Reference analysis produces per-seed values, means and ranges, paired t-tests only with five pairs, confidence intervals, question standard errors, all-level and per-level readings, training-spend diagnostics and a sensitivity reading without degenerate seeds. It retains the first complete run, including invalid or adverse results, with its validator status.
- **Not verified:** preflight and gates G4-G6 on Matheus's 24 GB Mac, and the ten full reference runs. We estimated about 24 hours of machine time. The new analysis has been checked on synthetic logs, not on reference results.
- **Later RFC work:** TaskAPIClient and guide changes, `finqa_env` Task API support, EnvEvalHarness and comparison/CLI/collect changes, TRL callback and upstream packaging remain outside this delivery. The reference build does not complete all six rollout steps.
- **Final outputs:** results and RFC update after the runs, final record on 2026-11-27 and video on 2026-12-05.

## Where to read it

Also public, outside this repository: RFC 013 and its review on [huggingface/OpenEnv#1256](https://github.com/huggingface/OpenEnv/pull/1256); the trial's code, run logs, `notes/expectations.md` and the tables cited here as `rfc-013/notes/results/` (at `notes/results/` there) on the branch [`rfc-013-trial`](https://github.com/Matheus-F-Scatolin/OpenEnv/tree/rfc-013-trial) of our fork, whose README says how to run the commands below; the pilot on the branch [`rfc-013-pilot`](https://github.com/Matheus-F-Scatolin/OpenEnv/tree/rfc-013-pilot).

## How to check

From `rfc-013/`, with the project's environment:

```bash
uv run --no-sync pytest -q
```

```bash
uv run --no-sync python -m analysis.report
```

```bash
uv run --no-sync python -m trial.compare_logs pilot/runs/pilot/llama3.2-1b-uniform-s0/log.jsonl trial/runs/seed0-repeat/llama3.2-1b-uniform-s0/log.jsonl --steps 370
```

```bash
uv run --no-sync python -m trial.compare_logs pilot/runs/pilot/llama3.2-1b-curriculum-s0/log.jsonl trial/runs/seed0-repeat/llama3.2-1b-curriculum-s0/log.jsonl --steps 158
```

The first runs every test that needs no GPU; the second regenerates `notes/results/` and the three `figures/trial-*.png`; the last two print `identical in 370/370 steps, 4 evaluations compared` and `identical in 158/158 steps, 2 evaluations compared`, the reproduction of section 5.

The reference has a separate command, documented in `rfc-013/notes/reference-analysis.md`. Run after logs are available; use the fallback numbering only if the gates selected it:

```bash
uv run --no-sync python -m analysis.reference --runs trial/runs/reference --out notes/reference-results
```

All four outputs (Markdown, full-precision JSON and two figures) are regenerated by that command. The command reports missing runs and validation problems; successful generation does not certify the input runs. It does not modify the frozen training code or the logs.
