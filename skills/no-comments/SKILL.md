---
name: no-comments
description: Use when code carries comments that narrate, apologize, or hide workarounds and they should be stripped, with the constraints they claim turned into something enforced.
disable-model-invocation: true
---

# No comments

Spawn Comment Sicko. Act on accepted findings.

Defer to Comment Sicko's fresh perspective.

## Scope

Use the caller's files or diff. Otherwise use the current diff against the base branch, default `main`, including the working tree.

Deleted comments must be recoverable. If a scoped file is not under version control, stop and ask the user for a backup or a go-ahead before anything is deleted.

Running this skill approves deleting comments in the scope. It does not approve changing code. Steps 3 to 5 change code only after the user approves the changes, or when the user's message already said code edits are fine.

## Steps

1. Spawn the `Agent` tool with `subagent_type: "taz-skills:comment-sicko"`. Pass the scope. Do not restate its rules. If that subagent type is not registered, spawn `subagent_type: general-purpose` instead. Its prompt is [`references/comment-sicko.md`](references/comment-sicko.md) verbatim, then the scope. If you have no subagent tool, or you are a subagent yourself, run that prompt yourself in a fresh pass over the scope.
2. Inspect its report and diff. Reject application-code edits, scope escapes, exception-protected deletions, deleted constraint comments, deleted lint or type-checker suppressions, misstated `MUST KILL` reasons, and flags that treat kept intentional code as guilty. Reshape flags on our-code surprises stay actionable. Do not restore those comments. A keep survives only with proof it is about something we cannot change. Audit missed scoped lint and type-checker suppressions. Correctness or safety suppressions stay actionable `MUST KILL`s. Restore deletions only with exact exceptions and scoped proof. Before accepting thin `IMPORTANT` kills or keeps, trace their symbol or run the **why** skill (`../why/SKILL.md`) on it. If a kill is ambiguous, do not restore. If a keep is refuted or still ambiguous, delete it, except a `REVIEW` keep about an outside rule, which stays until someone checks that rule. Report it open. Revert and rerun one rejected report with the failure named. If you reject the rerun too, revert only its rejected findings, report them open, and go on with the accepted ones.
3. List the code changes the accepted `MUST KILL` flags call for, each with its file, what changes, and what a user of the code would notice (output text, an error that now surfaces, a renamed symbol). Without approval for code edits, stop here, report them as open, and ask. With approval, fix trivial flags directly by deleting a dead path, dropping a parameter, or using the real API. A suppression comment comes out in the same change as the fix for what it suppressed, never before it.
4. Implement the smallest root-cause fix in scope. Remove every named workaround. If the root cause is out of scope, land the smallest in-scope fix and report the rest open. The **principle-fix-root-causes** skill (`../principle-fix-root-causes/SKILL.md`) guides intent only. It does not authorize widening the fence or fixing instances outside it. Never bolt on symptom guards. Run the project's tests after the fix and report the result.
5. Each `CONSTRAINT` comment is still in the file. Leave keeps about things we cannot change. For each of the others, offer the cheapest in-scope type, runtime check, test, schema constraint, or CI lint that enforces it, and wait for approval. If approved, encode it, prove the check fails when the constraint is broken, then delete the comment. Until then the comment stays, and you report the constraint as unenforced. Delete an unencoded constraint comment only when the user says to.
6. Report the deletion count, restored comments, `REVIEW` keeps, `CONSTRAINT` comments still in place, reruns, code changes made or waiting for approval, encoding offers, encodings, and other open work.
