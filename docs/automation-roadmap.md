# Optional automation — not implemented

Add machinery only after the manual records prove useful, and only where an agent instruction would not do (`docs/workflow.md` § Tests, checks versus instructions). Start with one local command, then call that same command from hooks and from the forge. Prompt instructions and local hooks help agents remember; required server-side checks enforce the project's merge policy.

1. **Verification entry point.** Configure `scripts/verify` with real project checks. Make root and comparison base explicit for change-sensitive validation; write reports outside the checkout; record dirty files. Report layers separately; an unselected layer stays unverified. Reject zero relevant tests, skipped mandatory checks, and truncated runs.
2. **Record checks.** Shipped: the ADR citation check (`scripts/validate-adr-refs.py`, described below). Still to build: validate stable IDs, links, legal statuses, implementation-record pointers and values, duplicate items, and ADR pin citations (a cited pin must exist in the named ADR). An ADR citation check fails when ADR text written after an adoption cutoff cites issue, pull-request, or work-queue IDs; line age comes from `git blame` against the cutoff, so older text stays legacy until edited; exceptions are an inline marker naming each excused token and a reason. Structure alone does not prove implementation.
3. **Evidence-ledger check.** Each row's `treeSha` resolves and is reachable from the candidate; `site` files exist at it; ids unique; rows never edited or deleted against the base; `citedBy` write-once. Drift of rows whose site changed is reported as a warning, computed each run, never stored.
4. **Code-anchor check.** Records anchor code by name; a bare line number without `@commit` fails; a renamed or removed declaration that a record names fails until the citation is re-pointed.
5. **Structure cap.** A file-size planning line with a ratchet baseline; crossing it needs a split plan in the same change; a split is its own pure-relocation commit.
6. **Completion checks.** Compare base and candidate. Require completed work to have its plan archived, implementation records updated, and evidence present. Support partial work explicitly.
7. **One heavy run at a time.** When several agents share a host; design below.
8. **Local-run stamp.** Let a passed local verification stand in for the slow CI job; design below.
9. **Review requirements.** Calculate risk from changed paths and declared requirements. Require review evidence for the candidate being integrated, from the configured independent reviewers. Protect policy changes from bypassing their own checks.
10. **Drift report.** Surface accepted ADR obligations that no test, evidence row, or work item cites, implementation records that contradict remaining work, stale evidence, and completed work with missing integration records.
11. **Computed implementation state.** One compiler-checked symbol or test tag per obligation ID; tests that cover an obligation carry its tag. A deleted or renamed obligation then breaks the build wherever it is cited, and the record's value can be computed instead of written by hand. A tag is a claim, not proof: the obligation's own mutation stays the evidence.

Choose schemas, identity and provenance mechanisms, and forge helpers in the consuming project. This package ships one CI workflow (ADR citation check, its self-tests, `scripts/verify`), the ADR citation validator, and the template's own link check; it provides no other validator, hook, issue synchronization, self-hash receipt mechanism, or automatic semantic proof.

## Designs proven in use

These two were built and run in a multi-agent project; its code is not part of this package. The notes below are the design and the lessons, enough for an agent to build its own.

### One heavy run at a time

Problem: several agents on one host each start builds, test suites, or mutation runs at once; runs time out, timings become meaningless, and a test red at a deadline is load, not a defect.

- **Lock**: an exclusive `flock` on a fixed path (not `$TMPDIR`, which differs between harnesses). The kernel drops it when the holder dies, so a crash needs no cleanup and PID reuse cannot fake a holder. Skip locking in CI and where the lock directory is absent.
- **Nesting**: the holder sets an environment variable so its children (a runner's own build calls, nested wrappers) run straight through instead of deadlocking on their parent.
- **Who takes it**: the project's runners (verification, probe, census) take the lock themselves; a direct build or test command goes through a small wrapper (`run-exclusive --label WHO -- CMD…`). A PreToolUse Bash hook refuses those commands unwrapped, matched at command position, including inside `&&` chains.
- **Fairness**: a bare lock lets a caller that re-requests the instant its run ends starve earlier waiters. Order attempts with a queue directory of tickets (`<lane>-<monotonic ns>-<pid>`); only the first live ticket tries the lock; the lock alone excludes, a ticket never grants. A ticket is live while its owner holds a lock on it; a ticket whose heartbeat stops is skipped after a timeout measured on the reader's monotonic clock, never by comparing wall-clock mtimes (laptop sleep and clock steps would age everything).
- **Priority lane**: an opt-in flag queues ahead of normal waiters, used only on the user's instruction; it never pre-empts the holder.
- **Lanes**: separate locks for independent resource classes (for example compile-heavy versus Python-only checks), with one fixed acquisition order for anything that needs both.
- **Hold**: a measurement window can reserve the host: a detached keeper process takes every lane's lock as soon as each holder finishes, keeps them until release, deadline, owner death, or signal, and a `--wait-idle` returns only once the host is quiet. Release by id; a hold that did not stand to the end voids the measurement.
- **Visibility**: waiters print one line per minute naming the holder and their queue position; a `--queue` command lists holder, hold, and waiters without taking anything.
- **Waiting agents**: run waits in the background so the harness wakes the agent on exit. A companion hook refuses `while`/`until` loops that poll the process table by pattern (`pgrep -f`, `ps | grep`): the loop matches its own command line and never ends.

### Local-run stamp gate

Problem: the full CI job is slow, while the coordinator has usually just run the same verification locally on the exact candidate.

- **Stamp**: after a passed local run on a clean checkout, the coordinator posts a commit status on the head: version, head, tree, base, a digest of the verifier's own files, layer counts, and any skipped classes. The stamp's context is never itself a required check.
- **Gate**: the required check is a small gate job. It passes on a valid stamp while the integration branch is green; otherwise (no stamp, a stamp failing a field, the branch red or unknown) it runs the full job and takes its verdict. A field failure fails in seconds and names the field.
- **Poster refusals**: dirty tree, stale run, different verifier digest, any red layer, or a skipped class the diff requires (re-derived from `git diff base head`, not trusted from the report).
- **Backstop**: a post-merge job runs everything on each merged commit and decides whether the integration branch is green; while it is red, every pull request takes the full job.
- **Merge re-read**: just before merging, re-read the preconditions (branch still green, stamp still standing, branch protection still in the expected shape) and refuse otherwise: a status posted after the gate passed does not revoke it on the forge.
- **Forge quirks met**: a cancelled superseded run reports `failure`; on some Forgejo versions jobs re-run only from the web UI, and re-running only the gate job re-reads the old route's result, so re-run all jobs.
