# Production promotion (dormant while the project is in development mode)

> **TL;DR:** While the project's mode is development (`docs/project.md`), per-change process optimizes iteration speed. Before the first production use, a one-time system-level audit runs; afterwards the stricter per-change process below applies to production-bound work. Fill in or delete.

## The promotion gate

Not a re-review of accumulated diffs: the context is gone and the ADRs hold the reasons. A system-level audit, once, before production:

1. **Invariant-driven adversarial review** of the assembled critical path. Questions are invariants, not diffs: can any path produce wrong output, lose data, or corrupt stored state?
2. **Full mutation sweep**: every guard on the critical path shown discriminated by a failing test, recorded as evidence rows. An undiscriminated guard is blocking.
3. **Strongest-category review** at the system level, including an adversarial test specification for the highest-risk tier.

"Critical path" means code that produces or serves output treated as truth, not only code that transmits it.

## After promotion

- Critical-path diff ⇒ dual independent review in isolated worktrees, reconciled before commit; an independent test specification before coding; frozen interfaces first for the highest risk.
- One behavior change per slice: a pure refactor (zero outcome changes, proven by the suite passing unedited) separate from each semantic change. Split before the interface freezes when a slice exceeds roughly 150 production lines, five acceptance criteria, or three call sites with new semantics.
- Every review includes at least one mutation the reviewer devised; static tracing has a demonstrated false-clear rate.
