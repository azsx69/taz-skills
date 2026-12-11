---
name: verify-<app>
description: "Use when a change to <app> (<surface>) needs proof from the running app, or when asked to run, drive, verify or reproduce <app> behavior."
---

# Verify <app>

<One paragraph: what the app is, which surface this skill drives, which surfaces it leaves out.>

## Boundaries

- Write only under this skill's folder and the run's scratch folder. Product code, config, `.env` and `.gitignore` are read-only.
- Data target for every run: <the disposable store and how it is created>. Real targets this skill replaces: <each one, by role, and what replaces it>.
- Credentials: <how the harness gets test credentials>. No real value is written here.
- Stop only the PIDs this run recorded. A busy port belongs to someone else.
- Parallel runs: <supported, and how; or not supported, and why>.

## Launch

<Exact command. Readiness signal. What "usable" means here. Teardown command.>

## Doctor

<Exact command. What it checks: our PID, our port, build or version, data target is this run's disposable store.>

## Drive

<Harness commands with real handles from this repo.>

## Evidence

Proof goes to `evidence/<run-id>/` in this skill's folder (ignored by `evidence/.gitignore`). Earlier runs are kept.

<What a proof contains for this app. Proof standards. What the dry-run or test mode skips, and how that was observed.>

## Cleanup

<Exact command. Stops recorded PIDs, deletes the scratch folder. Evidence stays.>

## Helpers

<Each script, with its invocation. Or: none.>

## Not verified by this skill

<Each real boundary a run does not exercise. Or: none.>

## Feature map

See [`features/README.md`](features/README.md). Update its `Status` table after every live drive.
