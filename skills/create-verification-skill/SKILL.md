---
name: create-verification-skill
description: "Use when the user types /create-verification-skill, asks for a verify or control skill for a repo, or a project has no scripted way to launch its app, drive it the way a user does and capture proof of UI, CLI or service behavior."
disable-model-invocation: true
---

# Create a verification skill

Every serious project needs a scripted way to drive the real app and prove behavior: launch it, exercise a feature the way a user would, and capture evidence. This skill generates that as a project-local skill (`<skills>/verify-<app>/`) tailored to the repo. `<skills>` is the harness's project skill folder: `.claude/skills/` in Claude Code, `.cursor/skills/` in Cursor, `.agents/skills/` in Codex and others. If the repo already keeps skills in one of these, use that one. You write the output for the next agent, not for a human: it will be read cold, mid-task, by an agent that has never seen the app.

Adapted from pstack `create-verification-skill` (MIT, see `LICENSE-pstack.txt`).

## Boundaries

These hold for this run and are written into the generated skill, so every later run holds them too.

- **Write scope.** Create files only under `<skills>/verify-<app>/` and under a per-run scratch folder in the OS temp dir. Every other file in the repo is read-only: product code, config, `.env`, `.gitignore`, docs. When the app cannot start without changing one of them, stop and report the exact error and the smallest change that would fix it. The user makes that change or approves it.
- **Disposable data only.** Launch against a data store the run creates. When the repo's own config points at a real database, file share, API, printer, payment or messaging system, override it through the process environment or command-line flags. When it cannot be overridden without editing a file, stop and ask.
- **No real values in generated files.** A password, token, key, connection string or internal host name from `.env` or config never appears under `<skills>/verify-<app>/`. The harness generates its own test credentials per run, or names the environment variable that holds a value.
- **Own processes only.** Record the PID of everything the run starts and stop exactly those PIDs. A port already in use belongs to someone else: report it, leave it running.
- **This machine's shell.** Commands are written for the OS and shell the repo is used on. On Windows that means PowerShell or Python helpers, `$env:TEMP` and PID-based stop; `tmux` and `/tmp` do not exist there.

## 1. Interview the repo

Answer these from the codebase. Reading is free; nothing is written or started in this step.

- **Surface:** what does a user actually touch? A web UI, a CLI/TUI, a desktop app, an API, a mobile app, a library? A repo can have several; pick the primary one and note the rest.
- **Run:** how does the app start locally? Prefer the repo's own documented dev command (package scripts, Makefile, README quickstart). Note ports, env vars, seed data, auth.
- **Targets:** every external thing the app touches when it runs with the repo's config as-is (database, share, API, printer, mail), and how each is replaced or switched off for a verification run.
- **Drive:** how can an agent interact with it programmatically? Existing harnesses first: Playwright/Cypress specs, expect scripts, PTY helpers, curl-able endpoints, a debug port. Only then pick a generic recipe: browser/CDP for web and Electron, a PTY harness for CLI/TUI, plain HTTP for services.
- **Observe:** what evidence can be captured? Screenshots, terminal transcripts, response bodies, logs, exit codes, DB state.
- **Isolate:** can two instances run side by side (ports, data dirs, profiles)? If not, the generated skill says so and refuses to drive an instance it did not start.

## 2. Show the plan and wait

Before creating any file or starting any process, send the user this plan and end your turn. Continue only after they answer.

1. Surface chosen, and the surfaces left out.
2. Launch command, with every environment override.
3. Targets found in step 1, and what replaces each one in a verification run. Name any target that cannot be replaced.
4. Harness that will drive the app.
5. Files that will be created (the list from steps 3 and 4 below).
6. Features the proof run in step 5 will drive, the processes it will start, and the ports they use.
7. Anything the repo could not answer.

## 3. Generate the skill

Write `<skills>/verify-<app>/SKILL.md` from [`references/skill-template.md`](references/skill-template.md). Keep every section of the template and fill each one from what the interview found. A section that does not apply states why in one line.

- **Launch:** the exact command that starts the app for verification, and how to tell it's ready (a log line, a prompt). Launch must reach a usable state from an empty data dir, including any migrations and seed data. Ready means usable, not just that a process answers. A database health check can pass while its init scripts are still running. Include teardown. For a short-lived CLI or TUI there is no server to keep alive: launch means build the binary (or install deps) once, then start each drive in its own isolated session.
- **Doctor:** one read-only check that answers "is this instance worth driving?": process up and started by this run, right version/build, port owned by our PID, and the data target is this run's disposable store. Doctor fails when the instance is reading real data. An agent runs this first whenever anything looks off.
- **Drive:** the harness recipe with real selectors/commands from this repo, not examples. Prefer stable handles (ARIA labels, data attributes, prompt strings, route paths) over coordinates and tab order.
- **Evidence:** proof goes to `<skills>/verify-<app>/evidence/<run-id>/`. Create `<skills>/verify-<app>/evidence/.gitignore` containing the two lines `*` and `!.gitignore`, so proof is never committed and no repo file needs editing. Earlier runs' folders are kept; a new run gets a new `<run-id>`. State the proof standards: exercise the real user path, not internal setters or test-only endpoints; capture the action and the resulting state, not just the final screen; verify side effects (files written, rows inserted, messages sent) alongside what's visible; mocks only where a production boundary already isolates the external system. When the safe path is a dry-run or test mode, verify what it actually skips by observing (files, network, git refs) rather than trusting its name: some dry-runs still touch the network or open a browser. Mask credentials in transcripts.
- **Cleanup:** stops the PIDs the run recorded and deletes the run's scratch folder. Evidence lives outside the scratch folder, so cleanup cannot reach it.
- **Helpers:** any script the skill ships is executable and its invocation is shown in the skill body. A helper the reader has to reverse-engineer is not a helper.

## 4. Seed the feature map

Create `<skills>/verify-<app>/features/README.md` plus one file per user-facing feature you can identify (aim for the top 3-5 to start, from routes, commands, menus, or docs). Follow the shape in [`references/feature-map-example/`](references/feature-map-example/), with a README index and one file per feature. Each file answers, from the user's point of view: what the feature is, how to reach it, how to drive it with the harness, and what observable end state proves it works. The four H2s are `Sub-features`, `How to get to it (user POV)`, `Driving it with <harness>`, and `Gotchas`. If the seed data lacks a precondition that a journey needs, the journey reports a failure and the reason goes in that feature's `Gotchas`. Never weaken the journey to make it pass. The map is the repo's maintained verification source; a proof that drives one convenient entry point is incomplete when the map lists others.

The README has a `Status` table with one row per sub-feature ID: `ID | Last proven | Evidence`. A row starts as `never`. Only a live drive that passed in this repo sets a date and the evidence path. Reading the code, or driving a different entry point, leaves the row at `never`.

## 5. Prove the generated skill before handing it over

Run its own instructions end to end once: launch, doctor, drive the features named in the plan (one is enough; the map exists so later runs can cover the rest), capture evidence, clean up. After cleanup, confirm the evidence still exists at the named location. Fix what fails, and run the generated cleanup after every failed iteration too, so broken attempts don't strand processes and ports. A failed iteration keeps its evidence folder, and the retry gets a new `<run-id>`. Then update the `Status` rows you drove. A generated skill that was never executed is a draft, not a deliverable. If you proved it in a stand-in for the real target (a container in place of a fresh VM, a local stack in place of a remote one), list every setup step the stand-in did that the target will not. Those steps stay unverified until a run on the real target covers them.

## 6. Hand over

The final message has these parts, in this order:

1. Files created.
2. Sub-features proven in this run, with evidence paths.
3. Sub-features still at `never`.
4. Boundaries the skill cannot verify (a real printer behind a file mode, a real payment provider).
5. Processes started and confirmation each is stopped.
6. Upkeep: after a change to a mapped feature, re-drive it with `verify-<app>` and update its `Status` row; add a feature file when a new user-facing feature ships.
