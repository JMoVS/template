---
description: Run one mutation-probe cycle (baseline, control first, probe, verdict, revert, ledger row when owed) against the current suite.
---

Args: `<site> <mutation>`, for example `/probe "Parser.parseHeader length check" "invert the bound compare"`. Missing ⇒ ask for both.

Every step runs, in order:

1. **Worktree only.** Run the isolation guard (`docs/roles/implementer.md`). Without an assigned worktree, stop and dispatch the probe to one: probes mutate code, and the primary checkout is shared.
2. **Baseline.** A probe that owes a ledger row runs on a committed candidate, so `treeSha` contains the probed code. Run the relevant tests from `docs/project.md`. Require a summary line, a nonzero count, zero failures. Record counts and skips. Anything else ⇒ baseline void, stop.
3. **Snapshot** each file the control or the probe will mutate, by byte copy into `"$(git rev-parse --git-dir)/probe-snapshots/"`. Every revert below restores from these copies by explicit path, never a glob, never `git checkout --`.
4. **Control first.** Apply a mutation with a known discriminating test, run the same tests, confirm failure, revert from the snapshot. A green control means the harness is broken (stale build, mutation not applied) ⇒ run void, stop: a green suite and a broken harness look the same from outside.
5. **Apply** the mutation with an exact, unique anchor. An ambiguous anchor ⇒ stop and re-derive the site; never guess. If the mutation can trigger a process-ending halt, inject a non-exiting handler first, or the run truncates.
6. **Run** the same tests; diff failures, counts, and skips against the baseline.
7. **Verdict**: `CAUGHT` (name the failing tests) · `NOT-CAUGHT` (an undiscriminated guard: a finding, needs an issue) · `TRUNCATED` (summary line absent) · `VOID` (control failed).
8. **Revert** from the snapshot. `git status --short` must match the pre-probe state before any claim.
9. **Ledger row when owed** (`docs/probe-ledger/README.md`: not caught, a blocking or should-fix finding, a slice's control). One new file from `templates/probe-ledger-row.json`; `treeSha` = the literal `git rev-parse HEAD`. Never edit another row.
10. **Report**, telegraphic: verdict · site · failing tests · row id.
