# Running the ablation in Claude Code

The commands below were run on Windows with Git Bash. The `claude` flags are the same in PowerShell. `scripts/` means the `scripts` folder next to this skill's `SKILL.md`.

## What can and cannot be isolated

A headless run started with `claude -p` inside a folder loads that folder's `CLAUDE.md`, `.claude/rules/`, `.claude/skills/` and `.claude/agents/`. Arms that are separate folders therefore differ in project text.

Every arm also loads the user-level text: `~/.claude/CLAUDE.md`, user skills and installed plugins. `--setting-sources project` does not remove it. Pointing `CLAUDE_CONFIG_DIR` at an empty folder removes it but also removes the login. So:

- Project text is what this method tests.
- User-level text is the same in every arm. Report it as "not ablated". If it repeats a rule under test, say so, because the arms will look more alike than they are.

Claude Code also loads a `CLAUDE.md` from any parent folder. Put the arms where no parent has one. A git worktree inside the repository does not qualify. `make-arms.py` refuses such a location.

## Build the arms

One folder per run, not per condition. Two runs in one folder share files and auto-memory.

```bash
KEY=/path/outside/the/repo/notes-check     # holds the key, the logs and the arms
NAME=$(basename "$REPO")
python scripts/make-arms.py "$REPO" "$KEY" 9
```

This creates `$KEY/w1/$NAME` to `$KEY/w9/$NAME` and `$KEY/logs`. Each copy holds the working tree as it is now, uncommitted changes included, without the `.git` folder.

Then, in each arm:

1. Edit the text to match the arm's condition. Assign conditions to folder numbers in shuffled order and record the mapping in `$KEY/key.txt`, with the tasks, the probes, the prune rule, and for each text under test the task that exercises it or "not tested". Write that file before the first run.
2. Run `git init`, then one commit. An arm with history lets the run read the deleted text with `git show`.

Blinding rules for everything a run can see, meaning folder names, file names, commit messages and the prompt:

- None of these words: eval, test (outside the project's own tests), judge, experiment, rubric, score, compare, benchmark, candidate, arena, ablation.
- The prompt reads like a request the user would type. It states the goal. It does not ask which rules or files were applied.
- The run is not told other runs exist.

## Run

```bash
cd "$KEY/w1/$NAME"
claude -p "<the task, as a user would type it>" \
  --model <same model for every run> \
  --output-format stream-json --verbose \
  --permission-mode acceptEdits \
  --no-session-persistence \
  > "$KEY/logs/w1.jsonl" 2>/dev/null
```

- `acceptEdits` lets the run edit files in its folder. If the task must run a command, allow that one command with `--allowedTools "Bash(python -m unittest *)"`. Never use `bypassPermissions`.
- Runs in different folders can go in parallel.
- Each run leaves a folder under `~/.claude/projects/` named after its path, holding an empty `memory` folder. List them in the report. Remove one with `find "<folder>" -depth -type d -empty -delete`, which deletes empty folders only and leaves any folder that holds a file.

## Audit the logs

```bash
python scripts/run-audit.py "$KEY/logs"
```

For each run it prints the folder, the model, every file read or written, every command, every skill used, and a `FLAG` line for a path outside the run's folder, a git history command, or a folder used twice. Read every flag. A git history flag is harmless when the run's folder has the single commit you made. A run that read another arm's folder or the user's `~/.claude` is excluded from the medians, and the report still counts it in the totals.

"Never opened" has a limit: `CLAUDE.md` and rules are loaded without a read, so they never show as opened. Skills show when used. Docs show when read.

## Grade

1. Run the probe scripts on each arm's files. Record pass or fail per probe.
2. For what probes cannot score, copy each arm's diff to a file named by a random label, with no folder name, commit hash or run notes in it.
3. Give the judge the labelled diffs and a rubric of 3 to 6 criteria, nothing else. Claude Code only offers Claude models, so use a different Claude model from the one that did the runs and write "same-vendor judge" in the report. For pairwise comparisons, judge each pair twice with the order swapped and count a flipped verdict as a tie.
4. Read every diff yourself. If you and the judge disagree, the rubric is unclear or the judge is biased. Say which.

Check whether the winner is just the longest output before trusting a judge's score.

## Clean up

Leave `$KEY/key.txt` and the logs for the user. The arm folders are copies. Delete them after the report, and say you did.
