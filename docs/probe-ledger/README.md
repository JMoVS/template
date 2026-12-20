# Probe ledger

> **TL;DR:** One JSON file per evidence row, `<ID>.json`, file name = row id. A row records a mutation probe, control, or review finding that proved or failed to prove coverage at one exact tree. Rows are append-only and prove only at their pinned revision.

## When a row is owed

- A mutation that **no test caught** (an undiscriminated guard): always a row, plus an issue for the gap.
- A **blocking or should-fix** review finding: a row recording the probe or reproduction behind it.
- A slice's **control** probe (a mutation with a known discriminating test, run first to show the harness can go red).

A routine mutation that was caught needs one line in the commit message, no row. Without a row for the three cases above, the claim is unproven.

## Row rules

- Copy `templates/probe-ledger-row.json`. Ids are unique ignoring case.
- `treeSha` is the literal output of `git rev-parse HEAD` at probe time, never a description. It must be reachable from the branch that cites it: merge the base into a slice branch instead of rebasing it, and never re-pin a row without re-probing.
- `site` names exactly one of `file` or `files`, real paths at `treeSha`.
- `citedBy` lists the records that requested the probe (ADR pin, implementation record, issue) and is write-once.
- Never edit or delete another row: citers would dangle. A row proves coverage only at its `treeSha`; once the site changes, the row is history and a new probe needs a new row.
- Read rows filtered by id or site, never the whole ledger. Drift (rows whose site changed since) is computed by a check when needed, never stored.

One file per row makes concurrent branches add rows without merge conflicts; a conflict on a row file means two branches edited the same row and needs a person.

No validator ships with this starter. `docs/automation-roadmap.md` lists what a ledger check verifies.
