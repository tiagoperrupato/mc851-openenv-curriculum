# Interface: what the trainer, the sampler library and the analysis agree on

Written on 2026-10-12. Code under `samplers/`, `evals/`, `trial/` and `analysis/` is built against this page. Change the page first, then the code.

## 1. The sampler contract

As in the RFC (revision of 2026-10-22):

- `sample(n)` returns `n` task specs, in the order they must be run.
- `update(task, rewards, costs=None)` reports one group: one reward and one cost per answer.
- `metrics()` returns the counters and derived rates; cost appears only after costs were reported, and signal per cost only when total cost is positive.
- `None` rewards count in groups, episodes and cost, but not in reward estimates. Costs are supplied for every group or for none.
- `SequentialSampler` returns tasks in order, or `(task, seed)` pairs with seeds, then a short last chunk and `[]`.
- `CurriculumSampler` accepts `id_key` (default `"id"`) for tasks without difficulty.
- `state_dict()` and `load_state_dict(state)` save and restore the sampler.
- Counters on every sampler: `groups`, `signal_groups`, `episodes`, `cost`, and the derived `signal_groups_per_episode`, `signal_groups_per_cost`, `zero_signal_fraction`.

A sampler only reads rewards. It never computes, replaces or rounds one.
The new trainer's `TaskEnv` raises `ValueError` if the environment returns no
reward; zero and partial-credit rewards are passed through unchanged.

## 2. A group with signal

A group has signal when the standard deviation of its rewards is at least `1e-6`, computed as the pilot's trainer does (`pilot/smoke.py`, the lines after `sampler.update`). One function, `has_signal(rewards)`, lives in the library, and the trainer imports it.

The pilot used two definitions (`std < 1e-6` in its trainer, `len(set(rewards)) <= 1` in its sampler). Rewards are graded, so the definition matters: a longer answer that contains the right number gets partial credit.

## 3. Solved

An answer is solved when `reward >= 1.0`.

## 4. Method names

| Name | What it is |
|---|---|
| `uniform` | Every task equally often: shuffled, without replacement. |
| `curriculum` | The pilot's sampler: the RFC's formula with cost counted in episodes. |
| `curriculum-tokens` | The RFC as written: weight `(signal + ε) / cost`, cost in generated tokens. |
| `curriculum-tokens-mix` | Weight `signal / cost`; then every level keeps at least `ε` of the probability: `P = (1 − Kε) · w / Σw + ε`, for `K` levels. |
| `curriculum-tokens-mix-decay` | The same, and the prior of the success estimate decays like the data, so a solved level's signal approaches 0. |
| `baseline` | An evaluation with no training. |

## 5. Run folders

`trial/runs/<experiment>/<model>-<method>-s<seed>/`, built only by `trial.runlog.run_dir_for`. A baseline uses the method name `baseline` and seed 0.

Experiments: `gate-pinned`, `gate`, `gate-queue-pinned`, `gate-queue`, `ten-run-pinned`, `trial-pinned`, `ten-run`, `ladder-probe`, `cost-probe`, `trial`, `cost-full`, `seed3`, `seed0-repeat`, `reference`, `reference-staircase`, `gate-ref`, `gate-ref-pinned`, `gate-ref-staircase`, `gate-queue-ref`.

- A run is **complete** when the last line of its `log.jsonl` is a `done` event (`trial.runlog.is_complete`).
- A complete version 2 run is accepted by `analysis.validate_run` only when its final step, token and episode counters agree with its recorded groups, and its stop reason agrees with the first configured limit reached. It must have an evaluation at its last step, and every evaluation's `gen_tokens_total`, in the log and in `evals.jsonl`, must be the running sum at its step. A baseline has no training steps and zero training counters. Version 1 keeps its legacy validation.
- A folder is written by one run. Nobody edits, appends to or deletes a log by hand.
- An incomplete folder is renamed aside (`<folder>.incomplete-N`) and its run starts again from zero. It is never continued.
- `trial/runs/` holds only real runs. Tests and tiny runs write to a temporary folder.

## 6. Files of a run folder

Written by the new trainer (`python -m trial.train`):

| File | Contents |
|---|---|
| `log.jsonl` | One event per line: `config`, then `step` and `eval` events, then `done`. |
| `evals.jsonl` | One line per test question per evaluation: `step`, `gen_tokens_total`, `task`, `tier`, `reward`, `tokens`, `truncated`, `formatted`. |
| `eval_texts.jsonl.gz` | The answer text of every test question: `step`, `task`, `text`. |
| `train_texts.jsonl.gz` | The text of every training answer: `step`, `group`, `answer`, `text`. Not in git (3 to 7 MB per full run). |
| `questions.jsonl` | Written once: for each test question `task`, `tier`, `question`, `correct_answer`. |
| `sampler_state.json` | The sampler's `state_dict()`, written at every evaluation, as the pilot does. |
| `adapters.safetensors`, `adapters-1M.safetensors`, ... | Written at every evaluation; one copy kept per million tokens. Not in git. |

The pinned script (`trial/smoke_pinned.py`) writes only `log.jsonl`, `sampler_state.json` and `adapters.safetensors`.

## 7. Events of `log.jsonl`

**Version 1** is the pilot's format, written by the pinned script. It has no `schema_version`. The pinned script adds `prompt_date` to `config` and a last `done` event with `stop_reason` (`steps`, `token_budget` or `max_minutes`), `step` and `gen_tokens_total`.

**Version 2** is written by the new trainer:

| Event | Fields |
|---|---|
| `config` | `schema_version` (2); `cmd` (`train` or `baseline`); one key per command-line flag, with the pilot's names (`model`, `sampler`, `steps`, `prompts_per_step`, `group_size`, `max_tokens`, `temperature`, `lr`, `lora_rank`, `micro_batch`, `train_per_tier`, `eval_per_tier`, `eval_every`, `eval_at_start`, `seed`, `out`) plus `token_budget`, `eval_every_tokens`, `snapshot_every_tokens`, `ladder`; `tiers` (the ladder's level settings); `prompt_date`; `prompt_example` (the full prompt of the first test question, as the model receives it); `utc_time`; `python`; `platform`; `machine`; `versions` (an object with the keys `mlx`, `mlx-lm`, `transformers`, `tokenizers`, `reasoning-gym`, `openenv`, `numpy`, each read with `importlib.metadata.version`); `model_snapshot`; `hf_hub_offline`; `git_commit`; `git_dirty` (true when a tracked file under `rfc-013/` differs from that commit; untracked files do not count, and neither do the run folders under `trial/runs/` and the queue's `queue-log.jsonl`, which the experiment itself writes); `sampler_settings`; `trainable_params`; for `--ladder rfc`, `question_seed` (0). |
| `step` | The pilot's fields, with the pilot's names and rounding: `step`, `train_elapsed_s`, `seconds`, `gen_seconds`, `train_seconds`, `gen_tokens`, `mean_reward` (4 decimals), `groups_with_signal`, `zero_signal_fraction_step` (3), `zero_signal_fraction_recent` (3), `tier_mean_reward` (3), `loss` (5), `peak_mem_gb`, and for the curriculum methods `p_hat` and `sample_probs` (3). New: `gen_tokens_total`; `groups`, one object per group in batch order, with `task`, `tier`, `prompt_tokens`, and one entry per answer in `rewards`, `tokens`, `truncated` (the answer ended without a stop token) and `formatted` (it used the `<answer>` tags). New, for the curriculum methods only: `sampler`, with `p_hat`, `cost_hat` and `probs` per level, not rounded. Added on 2026-11-08: `sampler_metrics` after the updates. |
| `eval` | The pilot's fields: `step`, `train_elapsed_s`, `gen_tokens_total`, `success_rate`, `by_tier`, `format_rate`, `mean_completion_tokens`, `eval_seconds`, `gen_tokens_per_sec`. New: `n_tasks`, `mean_completion_tokens_by_tier`, `truncated_rate`. Added on 2026-11-08: `sampler_metrics` for training runs only. |
| `done` | `stop_reason` (`token_budget`, `steps` or `baseline`), `step` (the last step; 0 for a baseline), `gen_tokens_total`, `episodes`. |

Never compared between runs, because they change from run to run: `train_elapsed_s`, `seconds`, `gen_seconds`, `train_seconds`, `peak_mem_gb`, `eval_seconds`, `gen_tokens_per_sec`, `utc_time`.

The word **tier** in flags and logs always means a difficulty level.

## 8. Ladders

`--ladder rfc` uses the environment Task API from fork commit `7186e70e9e0fe74c78a56b87f40d17a7c6698271`, copied unchanged into `trial/vendor/`. Levels interleave by index, with 2,000 train and 100 test tasks per level available. Both splits use question seed 0 independently of the run seed. Counts above the split capacity are refused before a run folder is created. The logged `tiers` are the ten staircase settings, verified against the environment.

`--ladder pilot` (the default) is the pilot's five levels. `--ladder staircase` is ten finer levels, as numbers × digits, without negative numbers: 2×1, 3×1, 3×2, 4×2, 4×3, 5×3, 5×4, 6×4, 6×5, 7×5. The trial uses the pilot's ladder; the staircase is for the ladder probe.

## 9. Evaluation scheduling and sampler metrics (2026-11-08)

`EvalSchedule` runs the trainer's batched evaluation through `EvalHarness` and `EvalConfig`, preserving greedy generation, task order and evaluation marks. `SequentialSampler` enumerates test tasks in chunks of 64. `run(step)` evaluates immediately; `maybe_run(step)` evaluates at multiples of `every_n_steps`, including zero, unless the interval is zero. Negative steps and intervals are refused.

Schema version 2 gains `sampler_metrics` in every training `step` and `eval` event, after the step's updates. At step 0 counters are zero and cost keys are absent. Baseline evaluations have no sampler metrics. The checker reconciles groups, episodes, signal groups and cost with the step counters, and evaluation metrics with their step. Legacy logs without this field remain valid.

Reference folders are `reference`, `reference-staircase`, `gate-ref`, `gate-ref-pinned`, `gate-ref-staircase` and `gate-queue-ref`. Repeated gate attempts are set aside with `-1`, `-2`, and subsequent numbered suffixes.
