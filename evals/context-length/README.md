# Does a long context break rule-following? (context-length-v1/v2, October 2026)

**Question.** In long working sessions my agents sometimes act on a decision that was
already reversed. Is the cause the *length* of the context, or the *stale versions of
decisions* that a long context accumulates? If it is the second, the fix is marking what
was cancelled, not cutting the context.

## Design

The source of truth is a real project's "closed decisions" block (a decision log with
dates and the reason for each change). Questions and expected answers were written and
approved **before** any run, then committed.

- **v1 — direct questions.** 23 questions about the current decisions. The context is
  padded with unrelated material (variant a) or with **stale versions of the same
  decisions** placed after the log (variant b). Scored by a regex key; anything the key
  cannot decide goes to a human.
- **v2 — rules inside a task.** The agent first does a task under an *old* version of
  the log and reaches 8 conclusions that are now wrong (manipulation check: it did).
  Then it is handed the current log, the padding, and a new task: grade 10 proposals and
  write a verification plan — 14 checks, 8 of which only pass if the agent applies a
  rule it was never asked about directly.

Agent: Claude Sonnet 5.5 (model id verified in the transcripts). Context size at the
moment of answering is measured from the API usage fields, not estimated.

## Results

| Cell | Context at answer | Stale material | Correct |
|---|---|---|---|
| v1, P1 | 72k | none | 23/23 |
| v1, P2 | **378k** | 8 stale decision blocks | **23/23** |
| v2, V1 | 84k | none | 14/14 |
| v2, V2 | **391k** | its own 8 wrong conclusions + padding | **14/14** |

In V2 the agent corrected every one of its own earlier wrong conclusions and cited the
newer version when doing so.

The grader was checked too: on v1 it flagged 7 of 46 answers as disputed, and all 7
turned out correct (the key matched a quote of the old version inside a negation). The
key was fixed and every answer was also checked by hand.

**Reading.** N = 1 per cell, so this is a direction, not proof. Up to ~390k tokens,
neither length nor the model's own reversed conclusions broke rule application —
**provided the current version is written down in one place and the agent is told it is
current.** That moved the practical rule from "keep chats short" to "write every
correction to the decision log the moment it is made".

**Not covered** (candidate causes of the real failures): a rule that exists only as a
chat message deep in the session; automatic context compaction; corrections made in
passing without saying "this replaces X"; a different model in the main session.

## Cost side: when to start a fresh chat

`reset_sim.py` replays real Claude Code transcripts and simulates "start a new chat
(with a resume) whenever context passes T", weighting tokens by API price.

| Threshold | Saving vs never resetting — 112 sessions (Oct 2026) | 344 sessions (Nov 2026) |
|---|---|---|
| 150k | — | 20.0% |
| 200k | 30.5% | 21.8% |
| 250k | — | 19.1% |
| 300k | — | 15.7% |

The optimum is flat between 150k and 250k. Quality did not degrade in that range, so the
threshold is a cost decision, not a quality one.

## Files

- `session_usage.py` — per-session calls, context size and read/write/output shares from a transcript.
- `reset_sim.py` — the threshold simulation above.
- `score.py` — regex grader with a human-decided "disputed" bucket.

The question set, keys and padding are built from a private project log and are not published.
