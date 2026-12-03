"""Pick the class video's opening question from a reference run, by a fixed rule.

The rule, fixed before any answer was read: in the given run, take the first
test question of level 4 or higher, by task index, that the model fails at its
first evaluation (step 0, before training) and solves at its last evaluation.
"Solved" means reward >= 1.0, as in rfc-013/trial/loop.py.

Prints the question, the model's answer at both evaluations, and how many test
questions of the run went from wrong to right and from right to wrong. Each
further run folder given is only read for the same question, so the video can
say whether the other method solves it too.

Reads evals.jsonl, questions.jsonl and eval_texts.jsonl.gz; standard library only.

Usage:
    python3 -I tools/hook_question.py <run folder> [<other run folder> ...]

Example:
    python3 -I tools/hook_question.py \\
        rfc-013/trial/runs/reference/llama3.2-1b-curriculum-s5 \\
        rfc-013/trial/runs/reference/llama3.2-1b-uniform-s5
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

MIN_LEVEL = 4
SOLVED = 1.0


def task_index(task: str) -> int:
    """`chain_sum-test-12` -> 12."""
    return int(task.rsplit("-", 1)[1])


def read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def first_and_last(run: Path) -> tuple[int, dict[str, dict], int, dict[str, dict]]:
    """The per-question rows of the run's first and last evaluation."""
    by_step: dict[int, dict[str, dict]] = {}
    for row in read_jsonl(run / "evals.jsonl"):
        if "task" in row:
            by_step.setdefault(row["step"], {})[row["task"]] = row
    first, last = min(by_step), max(by_step)
    return first, by_step[first], last, by_step[last]


def answer_texts(run: Path, task: str, steps: set[int]) -> dict[int, str]:
    texts: dict[int, str] = {}
    with gzip.open(run / "eval_texts.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if row["task"] == task and row["step"] in steps:
                texts[row["step"]] = row["text"]
    return texts


def changes(
    before: dict[str, dict], after: dict[str, dict]
) -> tuple[list[str], list[str]]:
    """Questions that went from wrong to right, and from right to wrong."""
    up = [t for t in before if before[t]["reward"] < SOLVED <= after[t]["reward"]]
    down = [t for t in before if after[t]["reward"] < SOLVED <= before[t]["reward"]]
    return up, down


def report_changes(run: Path, before: dict[str, dict], after: dict[str, dict]) -> None:
    up, down = changes(before, after)
    levels = [before[t]["tier"] for t in up + down]
    span = f", levels {min(levels)} to {max(levels)}" if levels else ""
    print(
        f"{run.name}: {len(before)} test questions; {len(up)} wrong -> right, "
        f"{len(down)} right -> wrong{span}"
    )


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    runs = [Path(arg) for arg in sys.argv[1:]]

    run = runs[0]
    questions = {row["task"]: row for row in read_jsonl(run / "questions.jsonl")}
    first, before, last, after = first_and_last(run)
    pick = next(
        task
        for task in sorted(before, key=task_index)
        if questions[task]["tier"] >= MIN_LEVEL
        and before[task]["reward"] < SOLVED <= after[task]["reward"]
    )
    q = questions[pick]
    print(f"run: {run.name}")
    print(f"question: {pick}, level {q['tier']}")
    print(f"  {q['question']}")
    print(f"  correct answer: {q['correct_answer']}")
    texts = answer_texts(run, pick, {first, last})
    for step, rows in ((first, before), (last, after)):
        print(f"--- step {step}: reward {rows[pick]['reward']}")
        print(texts[step])
    report_changes(run, before, after)

    for other in runs[1:]:
        o_first, o_before, o_last, o_after = first_and_last(other)
        print(
            f"{other.name}: {pick} has reward {o_before[pick]['reward']} at step "
            f"{o_first} and {o_after[pick]['reward']} at step {o_last}"
        )
        report_changes(other, o_before, o_after)


if __name__ == "__main__":
    main()
