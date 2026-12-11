---
name: benchmark-checklist
description: Use when a performance number is about to be reported or acted on - a benchmark, a before and after, a query that got faster, a speedup or regression claim, a choice between two options based on timing.
disable-model-invocation: true
---

# Benchmark checklist

Use this when you produce a performance number: a PR's before and after, a regression claim, a tuning loop, or a library, index, or config choice. Answer each question with evidence from a run, not a guess about the code.

For a quick ballpark the user asked for, one run is enough. Still check questions 4 and 7, and say that it is one run. Skip the rest unless that run looks wrong. A choice between options is never a ballpark.

When you cannot run the measurement yourself (the database or machine is the user's), give the user the exact commands for each question and say which answers you are still waiting for. A question nobody checked stays unchecked in the report. Never skip one silently.

## Before you run anything

- Write down the claim you expect to make, in the words you would ship ("export is 30% faster at p50 on the 60k-row dataset"). The questions test that sentence.
- Read the measurement script. Note what it times, counts, and ignores.
- Check how busy the machine is and how many cores it has. Linux or macOS: `uptime` and `nproc`. Windows PowerShell: `Get-Counter '\Processor(_Total)\% Processor Time' -SampleInterval 1 -MaxSamples 5` and `$env:NUMBER_OF_PROCESSORS`. If the machine is busy, find out what is running. If you cannot stop it, interleave the sides so both see the same noise, and say so in the report.

## The questions

1. **Why not double?** Name the limiter. Profile in a run you do not report, because profilers and tracers slow the work down. Use CPU per process (`top`, `pidstat`, or `Get-Process | Sort-Object CPU -Descending`), a runtime profiler (`python -m cProfile`, `py-spy`, `node --cpu-prof`, `perf`), I/O wait, and syscall counts (`strace -c` on Linux), then map the hot spot to source. Watch the load generator too: if it saturates first, you measured the load generator. If a change did not move the number, the limiter explains why, so find it before you call the change useless.
2. **Was it tuned?** Run every side the way production runs it: release builds, production flags and env, batching and transaction settings, connection pools, caches as warm or cold as production sees them, and the same versions and data. If one side runs on defaults, you compared configurations, not implementations. A limiter that is a setting (a commit per row, a debug build, a missing index) means that side is untuned. Tune it and measure again before you pick a winner. If you cannot tune it, do not pick a winner from that run. When the user is choosing what to adopt, narrowing the claim to the code as it ships today does not fix this, because they adopt the option, not today's settings.
3. **Did it break limits?** Do the arithmetic. Compare bytes per second with disk and network bandwidth, operations per second times cost per operation with your cores, and the time saved with the time the changed piece took. Removing a piece that takes 10% of the run can make the run at most about 11% faster. A result past a limit measured something other than the work, such as a cache, a no-op, or a bug.
4. **Did it error?** Count failures and non-success responses, and check that outputs are correct, not just present. Rejections are often fast, and timeouts and retries are slow. If the script does not count errors, add the count. A `try`/`except` or `catch` inside the timed code that returns early is an error the script hides.
5. **Does it reproduce?** Run each side at least 5 times, alternating (A, B, A, B, and so on) so warmup, lazy initialization, caches, and drift favor neither. Report the median and range. A gap smaller than the run-to-run variation is no measurable difference. When the call is close, use a rank-sum test or the harness's own statistics.
6. **Does it matter?** Next to any micro result, measure the end-to-end path a user waits on, with realistic data sizes and concurrency, and report the micro result as a share of the whole. A helper that takes 1% of a request can make the request at most 1% faster, however fast the helper gets.
7. **Did it even happen?** Confirm the work ran inside the timed region: the request reached the server, the rows were written, the bytes were read, and the code used the result. Lazy code (generators nobody iterates, promises nobody awaits, results the JIT can discard) and timeouts produce numbers for work that never happened.

## SQL Server

The same seven questions, with these tools. Measure on a dev or staging instance. Never run a load test or clear a cache on production.

- **What to read.** `SET STATISTICS IO, TIME ON;` and the actual execution plan. Report logical reads and CPU time next to elapsed time. Elapsed time in SSMS includes sending and drawing the rows, so discard results after execution or compare CPU time and reads.
- **Question 1, the limiter.** The plan operator with the most reads or the largest share of cost, a scan where a seek was expected, a key lookup, a spill to tempdb, or a wait (`sys.dm_exec_session_wait_stats` for the session). An index that is in the plan is evidence. An index that merely exists is not.
- **Question 2, tuned.** Both sides on the same data volume, with statistics current (`UPDATE STATISTICS`) and the same compatibility level. A dev table with 1,000 rows says little about a production table with 10 million.
- **Questions 4 and 7, same answer.** Compare the two result sets with `EXCEPT` in both directions and compare row counts. A faster query that returns different rows is a different query.
- **Question 5, cold and warm.** The first run after a change pays for compilation and a cold buffer pool, so one run before and one run after compares cold against warm. Alternate the two versions at least 5 times each. `DBCC DROPCLEANBUFFERS` and `DBCC FREEPROCCACHE` belong only on an instance you own.
- **Parameter sniffing.** Use the same parameter values on both sides, and try a second, differently sized value. `OPTION (RECOMPILE)` on a test run shows whether a cached plan is the difference.

## Report

- Lead with the verdict: faster, slower, no measurable difference, or inconclusive.
- Give the number with its unit, the run count, the range, and the limiter. For example, "p50 41 ms → 33 ms, median of 7 runs per side, range 32 to 35 ms after, bound by JSON parsing on one core."
- Call the verdict inconclusive when you claim a difference but cannot name the limiter, when a side ran untuned, or when you could not check questions 4 and 7. Name the gap, including any tool this machine did not have.
- Keep a PR body or commit message to one primary number. Put the runs, range, and limiter evidence in a linked artifact or notes file.
