# Fictional walkthrough: transactional CSV import

This example explains the records. It represents no implemented feature, actual commit, or active backlog item. All identifiers below are fictional.

**Requirement REQ-EX-1:** When a user imports a CSV file, either every valid row is committed or the stored collection remains unchanged. If a row is invalid, report its line number.

**Platform question:** Does the selected database transaction cover both new records and the import summary? The platform expert checks the actual library/version and runs a rollback experiment. A documentation claim about transactions alone would not settle which writes participate.

**ADR-EX-1:** Use one database transaction for the records and summary. Compare that with buffering the entire import and compensating deletes. Record memory cost, lock duration, and error-reporting tradeoffs. The draft, its review, and the named owner's acceptance land in one pull request.

- **EX-1 — Valid input commits records and summary together.**
- **EX-2 — A later invalid row leaves both unchanged.**
- **EX-3 — The error identifies the invalid row.**

Its Implementation line points at `docs/adr/impl/EX-1.md`, whose TL;DR reads **open**.

**Issue #EX-1 (fictional):** Implement transactional import, covering all three pins. Track: import. Milestone: first usable importer. Implementation category: advanced. Review: a rollback miss would be silent, so two independent reviewers with different starting lenses (`docs/workflow.md` § Review).

The coordinator assigns an implementation worktree with a known base. Because a rollback miss would be silent, an independent test specification is written first: a valid file, a failure after one valid row, and the expected line number, each naming the fault that must make it fail (for EX-2: commit the first row early). The implementer writes the code and updates the plan with actual results.

The coordinator runs the full checks and replays the implementer's mutation list. Two reviewers check the combined candidate, each in its own worktree with a different starting lens: one on the transaction predicate, one on lifecycle and untested surface. The first devises its own mutation: the summary write moved outside the transaction. If no test fails, that is a finding (an undiscriminated guard) and a ledger row. Each reverts from a byte copy and records results against the candidate examined.

Suppose rollback and valid input pass, but the line number remains wrong. The candidate sets the record's value to **partial**, listing EX-1 and EX-2 as built with their tests and EX-3 as not built. The ADR text does not change. The ADR is still accepted. The original work item cannot be called complete unless its scope is explicitly revised and a new work item cites EX-3.

After all obligations pass and the required review is complete, the final candidate sets the record to **complete** in the same diff as the fix, and the PR describes it. At merge, the forge identifies the actual integrated commit. Nobody writes that commit into the ADR: `git log` on the record leads to the change that set it, and from there to its merge and PR. If this project defines 'shipped' as released, release evidence remains pending even after merge.

The important transition is explicit: accepted design → candidate implementation → verified and reviewed candidate → integrated change → released behavior, if release is part of the project's lifecycle.
