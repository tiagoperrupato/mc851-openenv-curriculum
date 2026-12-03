# Deliverable 3: improvement proposal

PDD stage 3, "Bug(s) or improvement proposal(s)" (weight 1.0, due 2026-10-02): pick contribution points for deeper study and for the project. It is handed in on Classroom and at an in-person meeting. This folder holds the deck we presented at that meeting.

**Direction on 2026-10-02:** curriculum learning for OpenEnv, following [RFC 013](../../rfc-013/). It became the project definition (stage 4, 2026-10-16).

## Files

| File | Language | What it is |
|---|---|---|
| `slides.html` | PT (on screen) | 7-slide deck for the meeting |

The deck is a single self-contained HTML file, so it opens directly in a browser with no server. It needs internet only for the fonts. Use the arrow keys to move between slides.

```bash
open -a "Google Chrome" deliverables/improvement-proposal/slides.html
```

`slides.html` is generated HTML full of inline styles. On 2026-10-02 two small text edits were made by hand here: the subtitle of slide 4, and the status bullets on slide 5.

## Contributions so far

Status as of 2026-10-02. All of these come from our fork, [Matheus-F-Scatolin/OpenEnv](https://github.com/Matheus-F-Scatolin/OpenEnv).

| Upstream | What | Status |
|---|---|---|
| Issue [#1250](https://github.com/huggingface/OpenEnv/issues/1250), fixed by PR [#1252](https://github.com/huggingface/OpenEnv/pull/1252) | `finqa_env` accepted `reset(seed)` but ignored it, so the question order could not be reproduced | Approved by the release bot (`cursor[bot]`) on 2026-09-28. Its CI is still waiting for a maintainer to click "Approve and run", so it missed the v0.7.0 release on 2026-10-01. |
| Issue [#1251](https://github.com/huggingface/OpenEnv/issues/1251), fixed by PR [#1253](https://github.com/huggingface/OpenEnv/pull/1253) | Typos in comments and environment docs | Same as above |
| PR [#1256](https://github.com/huggingface/OpenEnv/pull/1256) | RFC 013: task sampling and in-training evaluation | No human review yet |

The RFC source and the pilot behind its preliminary results live in [`rfc-013/`](../../rfc-013/).

## Questions for the professor

The deck ends with three questions for the professor:

1. Is the scope (three components plus the experiment) adequate for the course?
2. If nothing is merged by December, do open PRs still count as a contribution?
3. If the curriculum does not beat uniform sampling, is a well-measured negative result acceptable?
