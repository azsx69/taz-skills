---
name: arena
description: Use when one attempt at a non-trivial artifact would lock in the wrong shape - a design, a query, a module, a risky rewrite - and several parallel candidates should compete first.
disable-model-invocation: true
---

# Arena

Spawn N parallel candidates at the same task, pick a base, and graft the strongest parts of the losers into it.

Track one task per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) in your task list before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Pick the runners. The default is three candidates on the `Agent` tool, one per model your `Agent` tool offers (for example the session's own model, `opus`, and `sonnet`). If only one model is available, run it three times. Spawn more for multiple design directions, and repeat one model when the work is generation-bound, not judgment-sensitive. Tell the user the candidate count and models in one line before launching.
4. Give each candidate its own output location: a git worktree where the repo is under git, otherwise `<OS temp>/arena-<slug>/candidate-<n>/`. Candidates never write to the same path, and never to the user's working files.

## Phase B: Fan out

Spawn all N subagents in one message, each with the task, the path to the shared grounding, its own output path, and instructions to produce the artifact and a short rationale naming the alternatives it considered and what it rejected.

If a candidate produces no output, proceed with N-1 and note the dropout.

## Phase C: Cross-judge

After all Phase B candidates complete, spawn one read-only judge on a different model from yours. While you read in Phase D, the judge scores each candidate, by path label, on each rubric criterion and recommends a base. A model from another vendor is the stronger judge when your setup has one. If every available model is from the same vendor as yours, run the judge anyway on a different model and say in the synthesis note that the judge was same-vendor. If only your own model is available, skip the judge and say so.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare with the cross-judge when Phase C ran one. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or the smaller interface.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, as if the base had been designed with it from the start, so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output: run it, and show what ran. Say which parts you could not run here (for example T-SQL with no SQL Server on this machine). If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

Then clean up what the arena created: remove the worktrees, branches, and temp folders of the candidates, and list them in the note. Remove only paths this run created.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the cross-judge's verdict or that Phase C skipped the judge, each graft with its source candidate, what was rejected and why, any convergence or dropouts, the verification result, and the cleanup.
