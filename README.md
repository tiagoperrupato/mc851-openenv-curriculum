# Curriculum learning for OpenEnv (RFC 013)

This repository holds the semester project of **Tiago Perrupato** and **Matheus Scatolin** for MC851 (Projeto em Computação I) at UNICAMP, second semester of 2026. We studied [OpenEnv](https://github.com/openenv/OpenEnv), a framework for the environments in which AI agents are trained with reinforcement learning, contributed fixes to it, and proposed [RFC 013](rfc-013/013-task-sampling-and-training-evals.md): a small `TaskSampler` interface that decides which task a trainer practises next, a curriculum sampler that favours the difficulty levels where the model still learns, and evaluation during training. We tested the proposal by training Llama-3.2-1B with GRPO and LoRA on the sums of `reasoning_gym_env`, on one machine. In the reference experiment (five seeds, 5 million generated tokens per run), the curriculum beat uniform sampling by +8.2 points of test success at the same budget of generated tokens and by +7.2 at the same number of episodes, and was ahead on all five seeds. That is one model, one task family and one budget: evidence for the proposal, not a general result. The RFC is in review upstream ([#1256](https://github.com/openenv/OpenEnv/pull/1256)); as of 2026-12-03 none of it is merged.

The slides show Portuguese text, because we presented in Portuguese. Everything else is in English.

## Deliverables

| Due | Deliverable | Folder |
|---|---|---|
| 2026-09-18 | System overview video: OpenEnv's concepts, features, code quality, community and adoption | [`deliverables/overview-video/`](deliverables/overview-video/) |
| 2026-09-25 | Installation and test environment video: OpenEnv installed from a clone (upstream commit `e401886d`), one line changed in `echo_env`, and a client that shows the change | [`deliverables/installation-video/`](deliverables/installation-video/) |
| 2026-10-02 | Improvement proposal: the meeting deck, and the status of our first upstream issues and pull requests | [`deliverables/improvement-proposal/`](deliverables/improvement-proposal/) |
| 2026-10-16 | Project definition: curriculum learning for OpenEnv, through RFC 013 | — |
| 2026-11-06 | Partial results | [`deliverables/partial-results/`](deliverables/partial-results/) |
| 2026-12-04 | Final results: the written record | [`deliverables/final-results/`](deliverables/final-results/) |
| 2026-12-04 | Final meeting: the deck | [`deliverables/final-meeting/`](deliverables/final-meeting/) |
| 2026-12-11 | Final video for the class: the deck | [`deliverables/final-video/`](deliverables/final-video/) |

Each deck is a `slides.html` that opens directly in Chrome, with no server. The decks of `overview-video/`, `final-meeting/` and `final-video/` use reveal.js and need internet for it and the fonts: the arrow keys move between slides and `F` turns on full screen. The deck of `improvement-proposal/` is one self-contained file that needs internet only for the fonts; the arrow keys move between its slides. To export one PDF page per slide (into the deck's `export/` folder, which git ignores):

```bash
uv run --no-project --with playwright tools/export_pdf.py deliverables/final-meeting/slides.html
```

The video recordings are not in this repository. [`data/`](data/) holds the dated snapshots behind the numbers on the slides (GitHub counts, a census of OpenEnv Spaces on the Hugging Face Hub, chart data), and [`tools/`](tools/) the scripts that produced them, the screenshots and the exports. [`docs/PDD.md`](docs/PDD.md) is the course plan, translated into English; [`docs/project-selection.md`](docs/project-selection.md) says why we chose OpenEnv.

## RFC 013: code and results

Everything lives in [`rfc-013/`](rfc-013/):

| Path | What it is |
|---|---|
| [`013-task-sampling-and-training-evals.md`](rfc-013/013-task-sampling-and-training-evals.md) | The RFC, identical to the file of pull request #1256 |
| [`samplers/`](rfc-013/samplers/) | The `TaskSampler` protocol, `SequentialSampler`, `UniformSampler` and `CurriculumSampler`, written as if already in OpenEnv (standard library only) |
| [`evals/`](rfc-013/evals/) | `EvalSchedule`: when to evaluate during training |
| [`trial/`](rfc-013/trial/) | The trainer (`python -m trial.train`; only `trial/mlx_policy.py` imports MLX), the run queue, the run lists in `trial/lists/`, and every run log in `trial/runs/` |
| [`analysis/`](rfc-013/analysis/) | Scripts that read the logs: `validate_run` checks a run, `report` writes every table and figure of the trial, `reference` and `falls` read the reference experiment, `pilot_evidence` reads the pilot again |
| [`tests/`](rfc-013/tests/) | Tests of all of the above; none needs MLX or a GPU |
| [`notes/expectations.md`](rfc-013/notes/expectations.md) | The questions, predictions and reading rules, written before the runs |
| [`notes/results.md`](rfc-013/notes/results.md) | Every result, run by run: the pilot, the trial and the reference experiment (section 6) |
| [`notes/results/`](rfc-013/notes/results/) | The tables `analysis.report` writes |
| [`notes/reference-results/`](rfc-013/notes/reference-results/) | What `analysis.reference` writes: [`reference.md`](rfc-013/notes/reference-results/reference.md), `reference.json`, two figures, and the falls between evaluations |
| [`notes/reference-analysis.md`](rfc-013/notes/reference-analysis.md) | What the reference analysis implements |
| [`notes/interface.md`](rfc-013/notes/interface.md) | What the trainer, the samplers and the analysis agree on: method names, run folders, log events |
| [`figures/`](rfc-013/figures/) | The figures of the RFC and of the trial |
| [`pilot/`](rfc-013/pilot/) | The pilot of 2026-09-26 (seed 0), kept as it ran; its README says how to rerun it |

The `git_commit` in each run log names a commit of the repository where the project was developed, not of this one. The README of the fork's [`rfc-013-trial`](https://github.com/Matheus-F-Scatolin/OpenEnv/tree/rfc-013-trial) branch says which code each of those commits holds, and how to run the experiments again.

## Upstream

- OpenEnv: [openenv/OpenEnv](https://github.com/openenv/OpenEnv), named `huggingface/OpenEnv` until 2026-10-28; the old links redirect.
- RFC 013: pull request [#1256](https://github.com/openenv/OpenEnv/pull/1256).
- Our fork, from which every pull request comes: [Matheus-F-Scatolin/OpenEnv](https://github.com/Matheus-F-Scatolin/OpenEnv). Its branch [`rfc-013-trial`](https://github.com/Matheus-F-Scatolin/OpenEnv/tree/rfc-013-trial) holds the trial and the reference experiment as a standalone project, and [`rfc-013-pilot`](https://github.com/Matheus-F-Scatolin/OpenEnv/tree/rfc-013-pilot) the pilot that the RFC cites.
- Merged: [#1252](https://github.com/openenv/OpenEnv/pull/1252) (`finqa_env` honours `reset(seed)`) and [#1253](https://github.com/openenv/OpenEnv/pull/1253) (typos), released in v0.9.0; [#1444](https://github.com/openenv/OpenEnv/pull/1444) (`reset()` honours `seed` and `episode_id` in three more environments), released in v0.10.0.
- Open: [#1708](https://github.com/openenv/OpenEnv/pull/1708) and [#1709](https://github.com/openenv/OpenEnv/pull/1709) (the Task API in `finqa_env` and in `reasoning_gym_env`), and the draft [#1710](https://github.com/openenv/OpenEnv/pull/1710) (`EnvEvalHarness`).

## Rerun the tests and the analysis

From a clone, in `rfc-013/`:

```bash
git clone https://github.com/tiagoperrupato/mc851-openenv-curriculum.git
cd mc851-openenv-curriculum/rfc-013
uv sync --locked --group train
uv run --no-sync pytest -q
uv run --no-sync python -m analysis.report
git status --short
OUT=$(mktemp -d)
uv run --no-sync python -m analysis.reference --runs trial/runs/reference --out "$OUT"
diff -r "$OUT" notes/reference-results && echo "all six files identical"
```

- `uv sync --locked --group train` is the only command that changes the environment: Python 3.12 and the exact versions of `uv.lock`. Its `train` group adds MLX, which installs only on a Mac with Apple silicon and is needed only to train. The tests and the analysis need no GPU; on another platform, leave out `--group train` (not tried).
- Run the tests in a git clone: some of them make tiny runs, which record the git commit.
- `analysis.report` rewrites `notes/results/` and the three `figures/trial-*.png` in place; when they come out identical, `git status --short` prints nothing. We checked this on macOS with Apple silicon only; PNG bytes may differ elsewhere.
- `analysis.reference` rebuilds the six files of `notes/reference-results/` from the ten run logs. `--runs` must be exactly `trial/runs/reference`, because the JSON records it.

Training needs the model download and a Mac with 24 GB; the pilot's README and the README of the `rfc-013-trial` branch give the commands.
