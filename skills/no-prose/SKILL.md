---
name: no-prose
description: Use when the user types /no-prose, or asks to prune CLAUDE.md, rules, skills or agent-facing docs down to the text that earns its place.
disable-model-invocation: true
---

# No prose

Audit the instruction text agents read in scope. Replace what a check can enforce with the check. Keep the rest only if it proves its value in a blinded ablation.

Scope is the repository root, or the files and folders the caller names. `~/.claude/CLAUDE.md` and `~/.claude/skills/` are in scope only when the caller names them. Never edit an installed plugin's copy under `~/.claude/plugins/`. Edit the plugin's source.

Reply in the user's language.

## 1. Inventory and classify

List every agent-facing file in scope: `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, `.claude/rules/**`, `.claude/skills/**`, `.claude/agents/**`, and architecture or spec docs. Record each file's size in bytes.

Classify each claim, not each file. A file usually holds several classes.

| Class | The claim | What happens to it |
|---|---|---|
| restates | says what code, types, scripts or another loaded file already say | deleted |
| stale | contradicts the code | reported with the file that disagrees, then deleted or corrected |
| enforced | is already enforced by a test, linter, constraint, hook or ignore rule | deleted |
| enforceable | could be enforced by a check, and no check exists | check written, then deleted |
| judgment | needs a person's or a model's judgment | kept, and goes to step 4 |
| guardrail | protects production, data, money or security | kept until real enforcing code exists and passes |

A reason the code cannot state, such as why timestamps are truncated instead of rounded, is judgment. It is not a restatement. Language does not change the class: a rule written in Thai is classified like one in English.

## 2. Show the plan and wait

Before changing any file, show the user:

- the table of claims with class and action, grouped by file
- each check you would add, where it goes, and how you will prove it fails
- the size of every file now

Then wait for a go-ahead. Skip the wait only when the caller's message already allows edits. These files steer every later session, so the user sees the cut before it happens.

## 3. Enforce first and delete dead prose

Apply the **principle-encode-lessons-in-structure** skill (`../principle-encode-lessons-in-structure/SKILL.md` relative to this skill's folder).

1. Delete the restates and enforced claims. For a stale claim, say which side you believe and why.
2. Turn each enforceable claim into the strongest check the repository already has a place for: a type, schema or database constraint, then a lint rule, then a test, then an ignore rule or a pre-commit check. A Claude Code hook or permission rule in `settings.json` is also a check. Ask before changing settings.
3. Prove each new check. Break the rule on purpose, see the check fail, restore the file with `git checkout -- <file>`, see it pass. Keep no backup copies. Then delete the prose completely. Never leave the sentence beside the check that replaced it.
4. If existing code already breaks the rule, stop on that claim. Do not add a check that turns the suite red. Do not fix the offending file on your own. Do not delete the prose. Report the file and line, and what you need from the user to finish.
5. Guardrails stay as written. A sketch of code you did not write and run is not enforcement. Keep the sentence until the enforcing code exists and you have seen it block a real violation.
6. Shrink always-on files such as `CLAUDE.md` to what checks cannot catch. A judgment call that matters for one kind of task lives in that task's skill, or in a rule under `.claude/rules/` scoped by `paths:`. When the same call appears in a root file and in a skill, keep the skill's copy.
7. Run the full test suite. Leave the changes uncommitted unless the user asked for a commit.

Reply with what was deleted and why, each check with its fail-then-pass proof, what stays and why, and the size before and after of every file in the inventory, unchanged ones included.

Stop here when nothing survives, or when the only survivors are a few short guardrails. Otherwise offer step 4, with the cost from [references/ablation.md](references/ablation.md), and wait.

## 4. Blinded ablation of the survivors

This step costs real usage: 3 conditions, 3 replicates and 1 or 2 tasks make 9 or 18 headless Claude Code runs, plus grading. State that number, the model, the tasks and the prune rule, then wait for a go-ahead.

Follow [references/ablation.md](references/ablation.md). It has the commands for copying the repository into one folder per run with `scripts/make-arms.py`, running each with `claude -p`, and auditing the logs with `scripts/run-audit.py`. It also says what cannot be isolated.

1. Pick 1 or 2 real tasks from the repository. Each needs probe checks a script can run. For every text under test, name the task that exercises it: a task a run would do better for having read that text. A skill for writing release notes is not exercised by a task that adds a stored procedure. Text that no task exercises is "not tested". Say so before running, and add a task for it or leave it out of the prune rule.
2. Write the prune rule down before any run. For example: drop the larger text set unless its median beats the smaller set by 2 probe points with no probe regression.
3. Run 3 fresh replicates per condition:
   - A: the full text as it stands after step 3.
   - B: project knowledge only. Keep decisions, guardrails and rules specific to this project. Drop general coding and process advice.
   - C: a minimal root file, no skills, no extra docs.
4. Audit every log for the files the run opened, and for leaks: reads outside its own folder, git history, another run's folder.
5. Grade artifacts only, under random labels, probes first. Use a judge only for what probes cannot score.

Guardrails are exempt from the prune rule. They stay whatever the scores say. Pick tasks that cannot reach production from a copy of the repository.

## 5. Report, prune by the rule, encode failures

1. Report the scorecard for A, B and C: medians, spread across replicates, probe pass rates, sizes before and after.
2. List every doc and skill no run opened, every leak or blinding defect, and each place the extra text helped or hurt.
3. Apply the prune rule the user approved in step 4 to the text the tasks exercised. Do not argue for keeping text that missed the bar. Text that was not tested stays, listed as not tested: a tie between arms says nothing about text no task needed. Delete a tracked file with git, where it stays recoverable. Ask before deleting a file git does not track.
4. Turn each failure that recurred across replicates into a test, type or lint rule, not into a new sentence.
