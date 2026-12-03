# Final results (2026-11-29)

The final record of the project of Tiago Perrupato and Matheus Scatolin: curriculum learning for [OpenEnv](https://github.com/openenv/OpenEnv) (`huggingface/OpenEnv` until 2026-10-28), as our [RFC 013](../../rfc-013/013-task-sampling-and-training-evals.md) proposes it. It covers the whole project; the [partial results](../partial-results/README.md) describe the state of 2026-11-08.

Every number names its source. Rounded results come from [`rfc-013/notes/results.md`](../../rfc-013/notes/results.md), four-digit ones from [`reference-results/reference.md`](../../rfc-013/notes/reference-results/reference.md), and predictions from [`expectations.md`](../../rfc-013/notes/expectations.md). The state of each pull request and issue is as read on GitHub on 2026-11-29. Dates are UTC.

Three statuses, always in these words:

- **Merged and released**: in OpenEnv's `main` and in a published release.
- **In review upstream**: an open pull request on `openenv/OpenEnv`.
- **Fork only**: a public branch of our fork, [`Matheus-F-Scatolin/OpenEnv`](https://github.com/Matheus-F-Scatolin/OpenEnv), with no pull request.

**In short.** Nothing of RFC 013 is in OpenEnv: the RFC (#1256) has been in review since 2026-09-27 without a maintainer review, and a new core API needs an accepted RFC. Three preparatory fixes are merged and released, four pull requests are in review, the rest of the code is on fork branches, and the reference experiment supports the proposal on the task we measured.

## What we set out to do

- **2026-10-02.** The project, agreed with the professor: implement curriculum learning for OpenEnv as RFC 013 describes it.
- **2026-10-12.** Our roadmap of that day. What counts as success: "an interesting project that is feasible for OpenEnv. A merge upstream is a bonus." Its final goal: all six steps of the RFC's rollout plan implemented by the final record (2026-11-27) and the class video (2026-12-05). "Implemented" meant code with tests on a branch of our fork, opened upstream as a pull request (a draft while the RFC is in review), and the reference experiment, 3 methods × 3 seeds, run and reported. Merging was never ours to decide.

Later changes:

| Date | Change |
|---|---|
| 2026-10-20 | After the review of 2026-10-18 and the October trial, weighting by cost leaves the RFC, and the reference experiment becomes two arms, `uniform` and `curriculum`, on five unused seeds (5 to 9), replacing 3 methods × 3 seeds. |
| 2026-10-28 | After #1445 was closed in a triage pass: no implementation pull request with core API upstream until a maintainer settles the three scope questions (where the curriculum lives, `TaskAPIClient` in core, Harbor coverage). Environment code does not wait. |
| 2026-11-08 | The reference experiment's code is frozen and its prediction written down. The rest of the implementation waits until after the freeze. |
| 2026-11-15 | All six steps again: every rollout step built, each on its own fork branch, before a code freeze on 2026-11-29; what is not done by then is recorded as not done. The final presentation moves to 2026-12-04 and the video to 2026-12-09. |
| 2026-11-23 | What goes upstream: the two environment branches as ordinary pull requests, the evaluation harness as a draft that depends on RFC 013, every other branch on the fork, linked from the #1256 description, until the RFC is accepted. |
| 2026-11-29 | The class video moves to 2026-12-11. |

## Progress

### The six implementation steps

Status: GitHub, checked on 2026-11-29. Test counts of the three pull requests are those of their descriptions on GitHub; those of the fork branches come from our own run of each branch's test files between 2026-11-21 and 2026-11-23. Every branch is public, so anyone can run them again.

| Step | What | Where | Status | Tests |
|---|---|---|---|---|
| 1 | RFC 013, revised after each review and measurement | [#1256](https://github.com/openenv/OpenEnv/pull/1256) | In review upstream | Documentation only |
| 2 | `TaskAPIClient` and the reserved task keys of the Task API guide | `feat/task-api-client` | Fork only | 33 passed |
| 3 | The Task API in `finqa_env` | [#1708](https://github.com/openenv/OpenEnv/pull/1708) | In review upstream | 109 passed, 16 skipped (FinQA data, which CI also skips) |
| 3 | The Task API in `reasoning_gym_env` | [#1709](https://github.com/openenv/OpenEnv/pull/1709) | In review upstream | 69 passed (CI skips this file: `reasoning_gym` is not installed there) |
| 3 | Its session factory, which resets by task | `feat/reasoning-gym-harness-tasks` | Fork only | 76 passed, counted on the joined branch before the split of 2026-11-23 |
| 4 | `TaskSampler`, `UniformSampler`, `SequentialSampler`; the curriculum as an example | `feat/task-samplers` | Fork only | 75 passed |
| 5 | `EnvEvalHarness`, its outcomes and scores | [#1710](https://github.com/openenv/OpenEnv/pull/1710), a draft | In review upstream | 174 passed (all its test files) |
| 5 | Run folders, reproducibility check, `compare_eval_results` | three branches | Fork only | 131 passed in the harness's test file, the four pieces together |
| 5 | `openenv eval` | `feat/eval-cli` | Fork only | 193 passed |
| 5 | Collect changes: seeds, episode outcome, failure records, token counts, `--tasks` | five branches | Fork only | 71, 72, 119, 169 and 29 passed |
| 5 | The harness writing the records of `openenv collect` | `feat/eval-harness-records` | Fork only | 372 passed |
| 5 | A model step that submits a text reply as the answer | `feat/reasoning-gym-text-answer` | Fork only | 11 passed |
| 6 | `EvalSchedule` and a TRL callback | `feat/eval-schedule` | Fork only | 11 passed, 1 skipped (`transformers` missing) |
| 6 | The training example | `feat/task-sampling-example` | Fork only | 295 passed, 2 skipped |

The [#1256 description](https://github.com/openenv/OpenEnv/pull/1256) links all 16 fork-only branches, step by step.

### The experiments

- **Pilot** (2026-09-26, seed 0) and **October runs** (28, all complete: the ten-run check, the ladder probe, cost probes, the trial on seeds 1 to 3 and a repeat of seed 0): the curriculum against uniform sampling on the pilot's five levels, plus two cost-weighted versions of the curriculum ([`results.md`](../../rfc-013/notes/results.md), sections 1 to 5). The new trainer repeats the pilot's log step for step: 370 of 370 steps identical for uniform and 158 of 158 for the curriculum (section 2.6).
- **Reference experiment**: ten runs on Matheus's 24 GB Mac, started between 2026-11-09 14:01 and 2026-11-10 11:34 UTC: `uniform` against `curriculum`, seeds 5 to 9, 5 million generated training tokens each, Llama-3.2-1B-Instruct with LoRA on `chain_sum` (reasoning_gym), ten levels. The question, the test and the reading rules were committed before the first run (`expectations.md`, section 5). On the 800 test questions of levels 2 to 9 the curriculum was ahead on all five seeds (results below). Logs, code, rules and analysis are public on the fork branch `rfc-013-trial` since 2026-11-16 (GitHub).

One command rebuilds the six files of [`reference-results/`](../../rfc-013/notes/reference-results/) from the run logs, in the project's environment (`uv sync --locked --group train` once, from `rfc-013/`); run on 2026-11-29 on Tiago's 8 GB Mac, in about 9 seconds, all six came out identical:

```bash
cd rfc-013
OUT=$(mktemp -d)
uv run --no-sync python -m analysis.reference --runs trial/runs/reference --out "$OUT"
diff -r "$OUT" notes/reference-results && echo "all six files identical"
```

### Upstream timeline

GitHub, checked on 2026-11-29. Each line names who opened the pull request, issue or comment.

| Date | Event |
|---|---|
| 2026-09-26 | Matheus opened issues #1250 (`finqa_env` drops the seed of `reset()`) and #1251 (typos), and their fixes #1252 and #1253. |
| 2026-09-27 | Matheus opened #1256, RFC 013. |
| 2026-10-12 | Tiago commented on #1382, an RFC proposal by `rycerzes`, on how an environment's spend would reach the RFC 013 sampler; its author adopted the answer in his proposal. |
| 2026-10-13 | #1252 and #1253 merged; released in v0.9.0 on 2026-10-15. |
| 2026-10-16 | Tiago opened issue #1443 (three environments drop `seed` and `episode_id`) and its fix #1444. Matheus opened #1445, the RFC's tracking issue, with three scope questions for the maintainers. |
| 2026-10-18 | First human review of #1256, by `rycerzes`, a contributor (author of RFC 006): changes requested on weighting by cost. |
| 2026-10-19 | #1444 merged by `burtenshaw`, a maintainer, after he added a commit of his own ("fix: preserve explicit episode ids"); released in v0.10.0 on 2026-10-22. The release notes of v0.9.0 and v0.10.0 list each of us under "New Contributors". |
| 2026-10-22 | `rycerzes` approved #1256, after the revision that dropped weighting by cost. |
| 2026-10-26 | `burtenshaw`, a maintainer, asked the maintainers on #1445 to confirm the three scope decisions. |
| 2026-10-28 | #1445 closed as "not planned" in a triage pass, with a 48-hour message; nobody had answered the questions. The same day RFC 014 (#1508) was merged as a design; its handling of an unscored reward "depends on acceptance of RFC 013 (#1256)". |
| 2026-10-29 | Tiago replied on the closed #1445 with the RFC's position on the three questions, as proposals. No answer since. |
| 2026-11-16 | Tiago posted the reference results on #1256. |
| 2026-11-23 | Tiago opened #1708, #1709 and the draft #1710; the #1256 description now links every fork branch. |
| 2026-11-29 | No review or comment on #1256, #1708, #1709 or #1710 since 2026-11-23. |

The RFC 008 validation plan on upstream `main`, written by a maintainer, suggests "the evaluation harness proposed in RFC 013" for its workstream 9, "Training signal", with the RFC 013 authors among its suggested owners; [our comment of 2026-11-16 on #1256](https://github.com/openenv/OpenEnv/pull/1256#issuecomment-6905791203) links the passage. Its owners are "suggestions for discussion": a proposal, not an acceptance.

## Expected and achieved

Each prediction was committed in [`expectations.md`](../../rfc-013/notes/expectations.md) before its runs (2026-10-12 for October, 2026-11-08 for the reference), with the rule that reads it. Measurements and readings are from [`results.md`](../../rfc-013/notes/results.md) (Summary).

| Question | Predicted | Measured | Reading by the rule written before | Prediction |
|---|---|---|---|---|
| Ten-run check: curriculum answers 20 tokens or more longer at step 30 | 3 of 4 seeds | 1 of 4 | Mostly an accident of seed 0 | Wrong |
| Trial, curriculum minus uniform, per token, seeds 1 and 2 | −5 | +11.9 | Better | Wrong sign |
| Trial, the same per episode | +1, no clear difference | +4.1 (+7.0 in the window of each pair) | Better | Right sign, wrong reading |
| Cost probes: share of the easiest level, three cost formulas | 20% / 17% / 7% | 28.5% / 21.2% / 6.5% | No rule | Too low for the first two |
| Cost-weighted curriculum (RFC formula) minus uniform, per token | −1 | −0.2 | At least as good; one of its two runs degenerated | Right |
| Reference, curriculum minus uniform, seeds 5 to 9 | +5 per token, +4 per episode, ahead in 4 of 5 seeds for each | +8.2 per token, +7.2 per episode, ahead in 5 of 5 for each | Better on both; the proposal is supported, shown by the interval | Right direction, too small |

**The reference result**, levels 2 to 9 (`results.md`, section 6), in points: per generated token +3.7, +15.2, +10.4, +2.7 and +9.2 on seeds 5 to 9, mean +8.2, t = 3.59, p = 0.023, 95% interval +1.9 to +14.6; per episode +12.4, +3.2, +5.3, +2.4 and +12.6, mean +7.2, t = 3.22, p = 0.032, interval +1.0 to +13.3. Unrounded, the means are 8.225 and 7.161 (`reference.md`). Before training the model solved 44% of these questions (`reference.md`, step 0, scope `main`). Mean success per token: uniform 77.7% (70.9 to 84.3 across seeds), curriculum 85.9% (81.3 to 89.4). One evaluation has a standard error of at most 1.8 points over its questions.

**Caveats.** The two tests were not corrected for each other, as written before the runs: the chance that at least one is significant by chance alone is up to about 10% (`expectations.md`). With a Bonferroni correction, a reading added on 2026-11-15, after the results, only the per-token test (p = 0.023) would stay below its threshold (`results.md`, section 6). The scope is one task family, one model, one budget, one machine and five seeds. At the same budget the curriculum got 11% more optimizer updates on average, but not on every seed. Uniform's curves had five falls of 5 points or more and the curriculum's one, a reading chosen after the results that changes no number (`results.md`, section 6; `reference-results/falls.md`).

**Results against the proposal, reported as they came.** The pilot's per-token loss of the curriculum (−7.7 points, seed 0) did not repeat on new seeds. Weighting the curriculum by token cost lost to the plain curriculum on every trial seed (−4.3, −19.9 and −16.2 points per token), and a corrected version only tied (+0.1, −3.1 and +1.6) (`results.md`, section 2.4). The RFC dropped weighting by cost.

## Not done

- **Steps 2, 4 and 6, `openenv eval` and the collect changes of step 5 were never opened upstream**, not even as drafts, which our roadmap counted as part of "implemented". After the triage closure of #1445 on 2026-10-28 we decided to open no pull request with new core API until a maintainer settles the three scope questions; we kept that rule on 2026-11-15 and narrowed it on 2026-11-23, when only #1708, #1709 and the draft #1710 were opened. The other branches stay on the fork, linked from the #1256 description.
- **The reference experiment did not run as 3 methods × 3 seeds.** It ran as 2 methods × 5 seeds, because the review of 2026-10-18 and the trial dropped weighting by cost.
- **Never run:** the TRL callback inside a real `GRPOTrainer`; anything with vLLM; the training example beyond a tiny two-step run. `openenv eval` has no option to read plain-text answers; the model step that would do it exists on `feat/reasoning-gym-text-answer`.
- **Not opened yet:** the session factory of `reasoning_gym_env` waits for #1709 to merge, and three follow-ups of the harness (run folders, reproducibility check, `compare_eval_results`) wait for #1710.
- **No upstream acceptance** of the RFC or of any core API.

## Difficulties

- **No maintainer review.** #1256 has been open since 2026-09-27; its only approval is a contributor's, of 2026-10-22, and no maintainer has reviewed it (GitHub, checked on 2026-11-29). The tracking issue was closed by a triage pass with its questions unanswered. Our small fixes were merged in 3 to 17 days; the RFC did not move.
- **An upstream that moved fast.** On 2026-10-28 the repository moved to the `openenv` organisation and adopted a charter that asks for signed-off commits. By 2026-11-20 upstream `main` was [834 commits ahead](https://github.com/Matheus-F-Scatolin/OpenEnv/compare/7186e70e...1f9a7638) of the base of our first Task API branch, and its move to FastMCP 4 on 2026-11-20 (#1304) meant our branches were tested again in a fresh environment.
- **One machine for every run.** Tiago's Mac has 8 GB, and the pilot peaked at 15.3 GB; every real run used Matheus's 24 GB Mac, one at a time ([partial results](../partial-results/README.md)).
- **Rules and analysis public only after the results.** The reading rules were committed and pushed on 2026-11-08, before the first run on 2026-11-09 (`results.md`, section 6); the analysis was committed before the runs and pushed after them. Both became public on 2026-11-16, with the logs (GitHub). They were fixed before the runs, but nobody outside could see them then.
- **Repeating the pilot.** The model's chat template writes today's date into every prompt; we pinned the pilot's date, `26 Sep 2026`, before the first new run.
- **A rule that cut more than intended.** One trial run of seed 2 stopped at step 223, so the per-episode rule read all of seed 2 only up to step 200; we report both readings.
- **Part of the proposal did not hold.** Besides weighting by cost, the RFC's weight formula over-predicts the groups with signal, by about 2× on levels 2 to 4 ([partial results](../partial-results/README.md), section 5).
- **What the task cannot test.** About 0.1% of the training answers got partial credit, so graded rewards are untested ([partial results](../partial-results/README.md), "Difficulties"); on the easiest levels test questions also appear in train (100 and 47 of 100 on levels 0 and 1 of the reference, left out of its main measures; `expectations.md`, section 5).

## Lessons

For students who will work with OpenEnv:

1. Start with a small fix, such as an environment that ignores the seed of `reset()`, to learn the code and the review process. Ours were merged in 3 to 17 days; the RFC still waits.
2. Read the invariants and the RFC process first: a new core API needs an accepted RFC, whatever the code.
3. Branch from upstream `main`, which moves fast, never from a fork's stale `main`.
4. Sign off every commit (`git commit -s`): the charter asks for a Developer Certificate of Origin.
5. Write predictions and reading rules before running, and publish them before running: ours were committed before, but public only after.
6. Pin every source of randomness, the prompt date included.
7. Answer any question on your issue within 48 hours, even one addressed to the maintainers: a triage pass closes an issue 48 hours after a question goes unanswered.

## Links

**Merged and released**

- [#1252](https://github.com/openenv/OpenEnv/pull/1252), `finqa_env` honours `reset(seed)`, and [#1253](https://github.com/openenv/OpenEnv/pull/1253), typos: released in [v0.9.0](https://github.com/openenv/OpenEnv/releases/tag/v0.9.0).
- [#1444](https://github.com/openenv/OpenEnv/pull/1444), `reset(seed)` in three environments: released in [v0.10.0](https://github.com/openenv/OpenEnv/releases/tag/v0.10.0).

**Open upstream** (GitHub, checked on 2026-11-29)

- [#1256](https://github.com/openenv/OpenEnv/pull/1256), RFC 013: open, in review, approved by one contributor, no maintainer review; [the reference results posted on it](https://github.com/openenv/OpenEnv/pull/1256#issuecomment-6905791203).
- [#1708](https://github.com/openenv/OpenEnv/pull/1708) and [#1709](https://github.com/openenv/OpenEnv/pull/1709), the Task API in `finqa_env` and `reasoning_gym_env`: open.
- [#1710](https://github.com/openenv/OpenEnv/pull/1710), `EnvEvalHarness`: open as a draft until the RFC is accepted.

**Issues and discussions**

- [#1250](https://github.com/openenv/OpenEnv/issues/1250), [#1251](https://github.com/openenv/OpenEnv/issues/1251) and [#1443](https://github.com/openenv/OpenEnv/issues/1443): closed by the merged fixes.
- [#1445](https://github.com/openenv/OpenEnv/issues/1445), the RFC's tracking issue, closed as "not planned" on 2026-10-28; [our reply](https://github.com/openenv/OpenEnv/issues/1445#issuecomment-6486073814).
- [Our comment on #1382](https://github.com/openenv/OpenEnv/issues/1382#issuecomment-6117373039), adopted by the proposal's author.

**Fork only**

- The fork: [`Matheus-F-Scatolin/OpenEnv`](https://github.com/Matheus-F-Scatolin/OpenEnv).
- [`rfc-013-trial`](https://github.com/Matheus-F-Scatolin/OpenEnv/tree/rfc-013-trial): the trial and the reference experiment, with code, logs, reading rules and analysis.
- [`rfc-013-pilot`](https://github.com/Matheus-F-Scatolin/OpenEnv/tree/rfc-013-pilot): the pilot of 2026-09-26.
- The branches of every implementation step, listed step by step in the [#1256 description](https://github.com/openenv/OpenEnv/pull/1256).
