---
name: correct
description: Use when the same mistake keeps coming back in a repo - an agent or a person repeats an error that was already corrected, or a rule in CLAUDE.md keeps being ignored.
disable-model-invocation: true
---

# Correct

The operator keeps correcting agents in this repo for the same mistakes. Change the repo so the next agent can't make them.

Assume every contributor is an agent that sees only the files it opened, copies the nearest example, and takes the shortest path that compiles. Design the repo so a change that looks right from one file is right for the whole repo.

## Find the mistake classes

First, read recent commits, reverts, review comments, agent instruction files (`CLAUDE.md`, `AGENTS.md`), and comments that explain workarounds. Group the mistakes into classes. A class counts once it has happened twice.

## Fix each class at the highest level that works

1. **Eliminate it with architecture.** Give each piece of state one owner and each task one supported way. Hide internals so the wrong import fails. Replace hand-synced lists with one source of truth. Delete old ways and dead code an agent would copy.
2. **Enforce it with types so the bad state can't be written.** If bad code still compiles, add a lint or CI check whose error names the file, type, or function to use instead. If the pattern is already common, fail only when a change adds more. Where the language has no static types (T-SQL, VBA, PowerShell, untyped Python), this level is a schema constraint (`NOT NULL`, `CHECK`, a foreign key, a unique index), `Option Explicit` or `Set-StrictMode`, or a script that scans the repo and fails with the same kind of message.
3. **Test the behavior.** Fix or delete any test that still passes when the behavior it checks breaks, or that fails when only the internals change.
4. **Write docs or agent rules last, only for judgment calls.** Nothing fails when an agent skips them.

## Propose, then fix

Present the plan before changing anything: each class with its evidence (commit ids or file lines), the level you picked, why a higher level didn't work, and the files the fix will add, change, or delete. Then stop and wait for the operator's go-ahead.

There is one exception. If the operator's message already says to edit, apply the fixes without waiting. Commit only if that message also says to commit.

Deleting old code, changing a database schema, and rewriting tests are part of the plan the operator approves, never a surprise inside the fix. A schema constraint is delivered as a migration script for a dev or staging database. Do not run it against production.

## Fix and prove

Fix the most frequent classes first, one commit each when commits are approved, otherwise one clearly separated change each. Prove each new check fails on a real past mistake: restore or reproduce the old mistake, show the check failing, then put the code back. Run the same command locally and in CI. If the repo has no CI, name the local command in the rule table and say that nothing runs it automatically. Exceptions go on the offending line with a reason, an expiry date, and a human's approval.

## Keep the rule table

Last, keep a table in the agent instruction file that pairs each rule with what enforces it. When the operator corrects you, fix the mistake and add the rule. If the rule was already there and nothing enforces it, that's a repeat, so fix it at the highest level in the same change. Drop a rule once its mistake can't happen.

**Reply:** each class with its evidence, the level you picked, and why a higher level didn't work. Before approval, end with the question. After the fixes, add what each proof showed and what is committed or uncommitted.
