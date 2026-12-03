# Results

The trial's runs finished between 2026-10-12 and 2026-10-13 on Matheus's 24 GB Mac: 28 runs, all complete, all `OK` by `python -m analysis.validate_run`. The questions and the rules for reading them are in `expectations.md`, committed before the first run.

Checked again on 2026-10-15: every run used commit `ca260b9` with no uncommitted change, the same libraries, model snapshot `863c846a` and prompt date `26 Sep 2026`. The repeat of seed 0 is identical to the pilot's log for 370 and 158 steps; the first 30 steps of the uniform and curriculum runs of seeds 1 to 3 are identical to the ten-run run of the same method and seed; all 27 training runs have the same evaluation at step 0 as the pilot (52%, 73.076 tokens). An independent recomputation of the trial tables matched to within 0.05 points.

Every number below comes from the files that one command writes. Run from `rfc-013/`:

```bash
uv run python -m analysis.report
```

It writes the tables to `notes/results/` (`trial.md`, `cost.md`, `ten-run.md`, `ladder.md`, `cost-probe.md`, `shadow.md`, and `pilot-evidence.txt` for the second reading of the pilot) and the figures to `figures/`. Running it twice gives identical files. Success is in percent of the 500 test questions (100 per level, levels 0 to 4), and differences are in points. One evaluation has a standard error of about 2.2 points. Three new seeds per method, so no significance test.

Row 5 of the summary and section 6 are the later reference experiment, with its own rules (`expectations.md`, section 5): a second command, `analysis.reference`, writes its numbers, on the 1,000 test questions of ten levels (800 in the main measures), with five seeds and a paired t-test.

## Summary

| Question | Tiago's prediction | Measured | By the rules of `expectations.md` |
|---|---|---|---|
| 1. Curriculum answers longer than uniform at step 30, by 20 tokens or more | 3 of 4 seeds | 1 of 4 | Mostly an accident of seed 0 |
| 2. Curriculum minus uniform, per token, seeds 1 and 2 | −5 | +11.9 | Better |
| 2. Curriculum minus uniform, per episode, seeds 1 and 2 | +1 | +4.1 in the window of the seed, +7.0 in the window of the pair (section 2.2) | Better |
| 3. Share of the easiest level, steps 51 to 100 | 20% / 17% / 7% | 28.5% / 21.2% / 6.5% | — |
| 4. Cost-aware (RFC formula) minus uniform, per token, seeds 1 and 2 | −1 | −0.2 | At least as good; but one of its two runs degenerated (section 2.3) |
| 5. Reference experiment, curriculum minus uniform, seeds 5 to 9 (section 6) | +5 per token, +4 per episode, ahead in 4 of 5 seeds for each | +8.2 per token, +7.2 per episode, ahead in 5 of 5 for each | Better on both; the proposal is supported, shown by the interval |

The pilot's result, where uniform won per token by 7.7 points on seed 0, does not repeat on seeds 1, 2 and 3: the curriculum is ahead in all three, per token and per episode. Three seeds show a pattern, not a proof: if each seed were a coin flip, three of three would happen one time in eight.

## 1. Ten-run check

Mean test answer length at step 30, curriculum minus uniform, in tokens (`notes/results/ten-run.md`):

| Seed | 0 (pilot's seed, known) | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Difference | +52.5 | −20.2 | −27.3 | −10.1 | +27.8 |

One of the four new seeds passes the 20-token margin; the mean over them is −7.5. By the rule written before the run, the long curriculum answers of the pilot were mostly an accident of seed 0. Uniform can grow long answers too: after 30 steps its test answers were about 100 tokens in seed 1 and about 40 in seeds 3 and 4.

## 2. The trial

![Test success against generated tokens](../figures/trial-success-per-token.png)

![Test success against training episodes](../figures/trial-success-per-episode.png)

![Test success on levels 2 to 4](../figures/trial-success-levels-2-4.png)

### 2.1 Per run

"Per token" is the mean at 4.00 to 5.00 million generated tokens. "Per episode" is the mean at steps 100 to 700. Seed 0 is the pilot: shown beside the new seeds, never in a mean or a verdict. All runs in `notes/results/trial.md`, with levels 2 to 4 alone:

| Method | Seed | Per token | Per episode, window of the seed | Per episode, window of the run |
|---|---|---|---|---|
| uniform | 0 | 72.2 | 61.4 | 61.4 |
| curriculum | 0 | 64.5 | 63.6 | 63.6 |
| uniform | 1 | 66.0 | 55.5 | 55.5 |
| curriculum | 1 | 71.6 | 59.8 | 59.8 |
| cost-aware, RFC formula | 1 | 67.3 | 59.1 | 59.1 |
| cost-aware, mix-decay | 1 | 71.6 | 65.9 | 65.9 |
| uniform | 2 | 55.6 | 53.0 (steps 100-200) | 53.3 |
| curriculum | 2 | 73.9 | 56.9 (steps 100-200) | 63.0 |
| cost-aware, RFC formula | 2 | 54.0 | 54.0 (steps 100-200) | 54.0 (steps 100-200) |
| cost-aware, mix-decay | 2 | 70.8 | 56.5 (steps 100-200) | 63.5 |
| uniform | 3 | 59.9 | 54.4 | 54.4 |
| curriculum | 3 | 74.4 | 60.9 | 60.9 |
| cost-aware, RFC formula | 3 | 58.2 | 55.5 | 55.5 |
| cost-aware, mix-decay | 3 | 76.0 | 63.6 | 63.6 |

On seed 1, curriculum and mix-decay have the same per-token numbers by coincidence: their evaluations differ. Uniform learned little on two of the three new seeds: on levels 2 to 4, where the untrained model is at 20%, it reached 26.0% on seed 2 and 33.2% on seed 3 at 4 to 5 million tokens, against 52.7% to 57.3% for the curriculum.

### 2.2 Method minus uniform

| Method | Measure | Seed 0 | Seed 1 | Seed 2 | Seed 3 | Mean, seeds 1–2 | Mean, seeds 1–3 | Ahead, seeds 1–3 |
|---|---|---|---|---|---|---|---|---|
| curriculum | per token | −7.7 | +5.5 | +18.3 | +14.4 | +11.9 | +12.8 | 3 of 3 |
| curriculum | per episode, window of the seed | +2.3 | +4.3 | +3.9 | +6.5 | +4.1 | +4.9 | 3 of 3 |
| curriculum | per episode, window of the pair | +2.3 | +4.3 | +9.7 | +6.5 | +7.0 | +6.8 | 3 of 3 |
| cost-aware, RFC formula | per token | | +1.2 | −1.6 | −1.7 | −0.2 | −0.7 | 1 of 3 |
| cost-aware, RFC formula | per episode | | +3.5 | +1.0 | +1.2 | +2.3 | +1.9 | 3 of 3 |
| cost-aware, mix-decay | per token | | +5.6 | +15.2 | +16.1 | +10.4 | +12.3 | 3 of 3 |
| cost-aware, mix-decay | per episode, window of the seed | | +10.3 | +3.5 | +9.2 | +6.9 | +7.7 | 3 of 3 |
| cost-aware, mix-decay | per episode, window of the pair | | +10.3 | +10.1 | +9.2 | +10.2 | +9.9 | 3 of 3 |

**Two windows per episode.** The rule written before the runs says: if any run of a seed stops before step 700, every run of that seed is read up to the last multiple of 100 that all of them reached. The RFC formula's run on seed 2 stopped at step 223, so the whole of seed 2 is read at steps 100 and 200 only ("window of the seed"). That rule was written for the two methods of question 2, and both of their seed-2 runs passed step 900. Read up to the steps that both runs of each pair reached ("window of the pair"), curriculum minus uniform on seed 2 is +9.7 instead of +3.9: the curriculum's lead grows after step 200. The verdict, "better", is the same in both readings. We report both, the first as the pre-registered number.

### 2.3 The run that degenerated

The RFC formula's run on seed 2 did not stop by accident. Its answers grew until every answer, in training and on the test questions, hit the 384-token limit (`notes/results/cost.md`, "The first 60 steps"):

| Steps | 1-10 | 11-20 | 21-30 | 31-40 | 41-50 | 51-60 |
|---|---|---|---|---|---|---|
| Tokens per training answer | 77 | 122 | 265 | 338 | 378 | 384 |
| Training answers cut at the limit | 0% | 6% | 48% | 81% | 98% | 100% |

The model writes the answer, then repeats `The final answer is: <answer>N</answer>` until no space is left. The environment scores the answer it finds, so a correct answer cut at the limit still gets reward 1.0: nothing in the reward stops the repetition. From then on each step costs 64 × 384 tokens, which is why the run reached 5 million tokens at step 223, and test success stayed at 53% to 54% (52% untrained).

What is not known is why this run. It is one of four runs of this formula (the seed-0 probe and seeds 1 to 3); none of the other 24 runs cut more than 9% of its test answers, and on seed 2 the other three methods were normal. The first growth was fast: 77 to 338 tokens per answer in 40 steps, where every other run stayed between 27 and 111. The run stays in every table, as the rules say. Its effect on question 4: the "−0.2, at least as good" averages seed 1 (+1.2) with this run (−1.6), against a uniform run that itself learned little on seed 2.

### 2.4 Against the curriculum (exploratory)

Not a question of `expectations.md`; it compares the two ways of counting cost. Method minus curriculum, in points (`notes/results/trial.md`):

| Method | Measure | Seed 1 | Seed 2 | Seed 3 | Mean | Ahead |
|---|---|---|---|---|---|---|
| cost-aware, RFC formula | per token | −4.3 | −19.9 | −16.2 | −13.5 | 0 of 3 |
| cost-aware, RFC formula | per episode, window of the pair | −0.7 | −2.9 | −5.3 | −3.0 | 0 of 3 |
| cost-aware, mix-decay | per token | +0.1 | −3.1 | +1.6 | −0.5 | 2 of 3 |
| cost-aware, mix-decay | per episode, window of the pair | +6.1 | +0.4 | +2.7 | +3.1 | 3 of 3 |

The RFC formula as written learned less than the curriculum that counts cost in episodes, on every seed. It sent 14% to 22% of its episodes to level 0, which the model solves from the start, against 7% for the curriculum, and 7% to 13% to level 4, against 22% to 27% (`notes/results/cost.md`, "Where the episodes went"). The mix-decay form, which removes the two causes named in `interface.md`, sent 5% to 8% to level 0 and tied with the curriculum per token.

### 2.5 What 5 million tokens bought

From `notes/results/cost.md`. Groups with signal per million generated tokens:

| Method | Seed 0 | Seed 1 | Seed 2 | Seed 3 |
|---|---|---|---|---|
| uniform | 571.8 | 284.5 | 286.9 | 705.7 |
| curriculum | 317.7 | 526.0 | 729.7 | 834.9 |

In the pilot, uniform got more groups with signal per token than the curriculum. On the new seeds the curriculum got more on every seed. Its training answers were also shorter than uniform's on seeds 1 and 2 (73 and 59 tokens, against 80 and 79), unlike the pilot (104 against 44): the per-token cost of the curriculum in the pilot came from the length of its answers, which section 1 shows depends on the seed.

### 2.6 Seed 0 repeated

The new trainer, run again on the pilot's seed 0 (`trial/runs/seed0-repeat/`), gives the pilot's training log step for step: `python -m trial.compare_logs` finds 370 of 370 steps identical for uniform and 158 of 158 for the curriculum. So the change of result between seed 0 and seeds 1 to 3 is not a change of trainer.

## 3. Cost probes

100 steps each, seed 0. Share of the episodes on the easiest level over steps 51 to 100, and groups with signal (`notes/results/cost-probe.md`):

| Formula | Easiest level | Tiago | Groups with signal per 1,000 episodes | Per million generated tokens |
|---|---|---|---|---|
| `curriculum-tokens` (RFC) | 28.5% | 20% | 22.5 | 289.5 |
| `curriculum-tokens-mix` | 21.2% | 17% | 39.1 | 582.0 |
| `curriculum-tokens-mix-decay` | 6.5% | 7% | 47.5 | 689.1 |

The RFC's formula sends more episodes than predicted to the level the model already solves, and gets the fewest groups with signal per episode and per token. One probe of 400 groups moves a share by about 2 points; a probe cannot rank formulas. `notes/results/shadow.md` feeds the logged groups of the four trial runs to every formula: on each of them the RFC formula would have given level 0 between 11.6% and 20.9% in every quarter of the run, the mix-decay form between 5.0% and 9.9%.

## 4. Ladder probe

The untrained model on the ten-level `staircase` ladder (`trial/runs/ladder-probe/`, `notes/results/ladder.md`), 100 questions per level:

| Level | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Success | 100 | 99 | 99 | 100 | 67 | 52 | 15 | 11 | 2 | 4 |

Levels 0 to 3 are solved from the start, and success falls from level 4 on.

## 5. Caveats

- Three new seeds per method. The expectations' questions name seeds 1 and 2; seed 3 was added to the run lists before the runs.
- Train and test share questions on level 0: all 100 of its test questions are also in train. Levels 0 and 1 are at 100% from the start, so the levels 2–4 columns carry the comparison.
- The episode window of seed 2: see section 2.2.
- One run degenerated into answers cut at the length limit (section 2.3). The reward of a cut answer is the reward of the answer it contains, so the environment does not discourage it.
- One model (Llama-3.2-1B-Instruct), one task family (sums), one budget (5 million generated tokens).

## 6. The reference experiment

The ten runs of `trial/lists/reference.json` (uniform and curriculum, seeds 5 to 9, 5 million generated training tokens each), on Matheus's 24 GB Mac, started between 2026-11-09 14:01 and 2026-11-10 11:34 UTC, after gates G4 to G6 passed (2026-11-09). Every run used commit `9ac3c5d` (the frozen code of tag `reference-freeze` plus a commit that changes only a project note), with no uncommitted change, mlx 0.32.2, model snapshot `863c846a` and prompt date `26 Sep 2026`; each log ends with `done` at its token budget (5.000 to 5.004 million tokens), and `python -m analysis.validate_run` says `OK` for all ten. The question, the measures, the test and the reading rules are section 5 of `expectations.md`, committed and pushed to our private repository on 2026-11-08, before the runs.

Every number below comes from the files that one command writes, run from `rfc-013/`:

```bash
uv run --no-sync python -m analysis.reference --runs trial/runs/reference --out notes/reference-results
```

It writes `notes/reference-results/`: `reference.md` and `reference.json` (the pre-registered reading, full precision in the JSON), two figures, and `falls.md` and `falls.json` (a reading added after the results, below). A few numbers are computed by hand from `reference.json`, and say so: the spend means, ranges and ratios, the standard-error bound, and the contributions and minimum of levels 2 and 3. Points and percentages are rounded half up to one decimal; t to three significant digits, p to two, hours to two decimals. The reading rules were pushed to our private repository before the runs and the analysis after them; both were published with the reference logs on 2026-11-16, on the fork branch `rfc-013-trial`.

**Checks before reading.** The report lists no warning: all ten runs are complete and selected, their step-0 evaluations agree, and they log the same model snapshot, library versions and prompt date. No run degenerated. Every seed reached step 700, so the per-episode measure reads steps 100 to 700 on every seed.

**Main measures**, levels 2 to 9 (800 test questions; levels 0 and 1 share questions with train and are left out), curriculum minus uniform, in points:

| Measure | Seed 5 | Seed 6 | Seed 7 | Seed 8 | Seed 9 | Mean | Range | t (df 4) | p | 95% interval | Reading |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Per generated token (4.00 to 5.00 M) | +3.7 | +15.2 | +10.4 | +2.7 | +9.2 | +8.2 | +2.7 to +15.2 | 3.59 | 0.023 | +1.9 to +14.6 | Better |
| Per episode (steps 100 to 700) | +12.4 | +3.2 | +5.3 | +2.4 | +12.6 | +7.2 | +2.4 to +12.6 | 3.22 | 0.032 | +1.0 to +13.3 | Better |

The interval is the paired t-interval across the five seeds. One evaluation on the 800 main-level questions has a standard error over its questions of at most 1.8 points (by hand: the largest `se` of the main scope in `reference.json` is 0.0177).

Mean success over the five seeds, with the range across seeds (each seed's value is in `reference.md`, "Each method across seeds"): per token, uniform 77.7% (70.9 to 84.3) and curriculum 85.9% (81.3 to 89.4); per episode, uniform 59.6% (55.3 to 68.8) and curriculum 66.7% (60.6 to 72.5). On all 1,000 questions, with no test, curriculum minus uniform: per token +3.0, +12.1, +8.2, +2.0 and +7.4 on seeds 5 to 9 (mean +6.5); per episode +9.9, +2.6, +4.2, +1.8 and +10.1 (mean +5.7).

**By the rules written before the runs.** Both main measures are *better* (significant at 5%, mean above 0), and for both the lower end of the interval is above −2 points, so the proposal is supported, *shown by the interval*. The two tests are not corrected for each other, as written before the runs; with a Bonferroni correction (5% split over the two tests), only the per-token test (p = 0.023) would stay below its threshold, a reading added on 2026-11-15 for the RFC revision. Tiago predicted +5 per token and +4 per episode, ahead in 4 of 5 seeds for each; the curriculum was ahead in 5 of 5 for each, by more than predicted.

**Spend** (by hand from the per-run checks of `reference.json`). At the same budget of generated tokens, uniform ran 784 to 1,425 steps (50,176 to 91,200 episodes), 674 to 1,318 optimizer updates (mean 1,025) and 1.47 to 1.98 hours of training (mean 1.72); the curriculum 902 to 1,547 steps (57,728 to 99,008 episodes), 885 to 1,525 updates (mean 1,140) and 1.63 to 2.14 hours (mean 1.86). On average the curriculum got 11% more optimizer updates for the same tokens, but not on every seed: curriculum against uniform, −8% on seed 5, +61% on seed 6, +31% on seed 7, −11% on seed 8 and +3% on seed 9. The two seeds where it got fewer updates are also those with its smallest per-token leads (+3.7 and +2.7), and seed 6, with the most extra updates, has the largest (+15.2).

**Falls between evaluations** (`falls.md`). This reading, its 5- and 10-point thresholds and its what-if were chosen after the results; it changes no number above. Comparing consecutive evaluations on the main levels (153 pairs for uniform, 155 for the curriculum), uniform has five falls of 5 points or more and the curriculum one; only uniform has falls of 10 points or more (seed 5 at step 658, seed 6 at steps 400 and 860).

- Uniform seed 5, step 658 (2.26 M tokens), 69.5% → 56.1%: 141 of the 146 questions lost were cut at the length limit, in a short burst of cut training answers (162 of them in 6 of the 58 steps since the evaluation before). The next evaluation, step 700, was at 73.9%. No pre-registered mark reads it.
- In the other five falls (uniform seed 6 at steps 269, 400 and 860, uniform seed 7 at step 784, the curriculum's seed 7 at step 600) none of the questions lost was cut; each lost answer writes a wrong sum, as nearly every wrong answer in these runs does (the baseline column of `falls.md`: 193 of 197 to 299 of 299 unsolved answers at the evaluation before). Four of them are read by a pre-registered mark: uniform seed 6 at step 400 (per episode; back at the earlier level at step 500), uniform seed 6 at 4.00 M tokens (per token; back at step 913), uniform seed 7 at 5.00 M (per token; its last evaluation), and the curriculum's seed 7 at step 600 (per episode; back at the next evaluation).
- No run meets the pre-registered rule for a degenerate run: the worst 50-step window of cut training answers is 8.7% (uniform seed 5), against 90%.
- What-if, descriptive only, no test: replacing each fall of 10 points or more by the mean of its neighbouring evaluations gives +7.8 points per token (seed 6: +12.8) and +6.7 per episode (seed 6: +1.2), with the curriculum still ahead on every seed in both measures. Only two of the three replacements change a number (seed 5's fall is read by no mark). For seed 6 at step 400 the later neighbour (step 430, 38.4%) is still inside the fall, so the replacement (49.8%) keeps part of it. The two smaller falls that a mark reads (uniform seed 7 at 5.00 M, 7.1 points; the curriculum's seed 7 at step 600, 8.5 points) are under 10 points and are left in.

**Caveats.**

- One model (Llama-3.2-1B-Instruct with LoRA, on MLX), one task family (`chain_sum`), one budget, five seeds.
- Levels 0 and 1 are near 100% for both methods from the start and are left out of the main measures, as written before the runs.
- Levels 2 and 3 are in the main measures, at 100% at step 0 in every run, and mostly stay near it (lowest: 78% on level 3, uniform seed 6, step 400, during a fall). By hand from the per-level differences of `reference.json`, they add +0.03 of the +8.2 points per token and +0.11 of the +7.2 per episode (on seed 6 per episode, +0.5 of +3.2), so the differences come almost entirely from levels 4 to 9.
- Uniform's training is less steady: three of its five falls are in seed 6, and three land on pre-registered marks, against one of the curriculum's. With five seeds this is a description, not a finding.
- The reading rules and the analysis were committed before the runs in a private repository and were published with the reference logs on 2026-11-16, after the results, on the fork branch `rfc-013-trial`. The rules were pushed to the private repository before the first run; the analysis only after the results.
