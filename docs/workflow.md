# Working across sessions and agents

> **TL;DR:** One bounded item per branch and pull request. The coordinator dispatches from the primary checkout; every edit and experiment happens in an assigned worktree. The coordinator runs the mechanical checks; reviewers add independent reading and their own mutations. Land by merge, pinned to the checked head, then verify issue state and clean up.

## A bounded change

1. Select a ready work item (§ Issues and selection). Name its branch `<work-id>-<slug>`. Resolve blockers and acceptance conditions; create a plan only if useful.
2. Research unknown facts and obtain acceptance for consequential design decisions.
3. For logic whose failures would be silent, commission an independent test specification from the ADR before coding (§ Tests).
4. Commit briefing documents (plan, test specification) first; new worktrees start from committed history. Assign implementation in an isolated worktree with a known base. Parallel agents own separate scopes and branches.
5. Integrate their changes into a candidate branch; resolve interactions there.
6. Run the mechanical checks and review the candidate (§ Review). Material fixes require renewed checks and review of affected behavior.
7. Update the work item, the ADR implementation record, and evidence rows; archive the plan in the completing pull request. Land (§ Landing).

Worktrees and pull requests fit together: worktrees isolate local edits; branches identify candidate history; a pull request presents a branch for integration. One issue may span several pull requests; one pull request may hold several atomic commits; several agent branches can feed one candidate. A reviewer's worktree is scratch space and needs no pull request of its own. Recheck the combined result after dependencies land.

## Coordinator and workers

- **Coordinator** runs in the primary checkout, without entering a worktree merely to coordinate. The primary checkout is for reads, planning discussion, and dispatch. It never switches branch and never commits. Fast-forward it only when it is idle and clean; preserve unrelated files.
- **Workers**: every implementer and reviewer, and any other agent that writes files or runs mutations, gets its own worktree. Request isolation on each spawn even when the agent definition already sets it. Dependent branches start from the named integration candidate, not an implicit default.
- **Isolation guard**: before any edit, a worker resolves the repository root, inspects the worktree list, and confirms it is in its assigned linked worktree at the assigned base. Directory naming alone is not proof. A mismatch means write nothing and request a respawn.
- **Continuity**: review fix rounds resume the same implementer, whose context is intact. Durable learnings go to notes or ADRs, never agent memory.

## Mechanical checks belong to the coordinator

Per candidate revision, in the background beside the review, taking input from neither implementer nor reviewer:

- the project's full verification (`docs/project.md`), on a clean tree for the final candidate;
- a replay of the implementer's mutation list, checking the implementer's claims (not review evidence);
- a consumer census whenever the diff changes a declaration, with symbols picked from the diff by a separate agent, never from the implementer's own list.

The reviewer receives the reports and may add census symbols. Its own run is reading plus self-devised mutations.

## Review

- One review pass before committing non-trivial changes; trivial reversible edits (typos, links) are exempt unless the project's floor says otherwise. A logic diff requires the reviewer to run at least one self-devised mutation; static reading alone does not clear it.
- Findings are **blocking**, **should-fix**, or **nit**, each with location, trigger, impact, and evidence. A review states "no blocking issues" explicitly rather than approving by silence.
- **Silent-failure logic** (decisions whose misses no one sees: data integrity, access, verdicts, persistence ordering, merge or evidence admission) gets two independent frontier reviews (`docs/model-policy.md`), in separate worktrees, each with a different starting lens (for example correctness of the predicate; lifecycle, concurrency, and untested surface), neither forbidden the other's ground, plus an independent test specification before coding. Each pass reports a lens tally: its lens, findings by severity, findings only its lens reached. Everything that fails loudly gets one review and the implementer's own tests.
- Cap silent-failure review at two rounds for non-blocking findings; later ones become issues. A blocking finding is always fixed, never capped.
- **Escalation**: a blocking finding in round 1 goes back to the same implementer. A blocking finding again in round 2: stop and escalate to the decision owner with both rounds' blockers, what the fix attempts changed, and options, before another fix round. Options include a fresh implementer one capability category higher and a fresh reviewer with a different starting lens. Never escalate to the most expensive option automatically.
- Check where findings cluster. When they sit in input plumbing (parsing another tool's output, configuration, file formats) rather than in the rule being implemented, change the input instead of patching each finding.
- Before integration, review the whole combined diff once more. Earlier passes each saw a version that changed afterwards.
- **Unmeasured corners**: a review corner no captured evidence shows happening gets the cheapest fail-safe (halt, or refuse) plus a filed residual with its trigger. A precise build needs field evidence.

## Tests

Every test, whether from an independent specification or the implementer, states:

- (a) **named fault**: the mutation that must make it fail. None means do not write it.
- (b) **observation level**: externally observable output (bytes on the wire, files on disk, the public interface) is preferred; an internal-state seam needs a stated reason.
- (c) **existing higher-level coverage**: if an evidence row, current at the candidate, shows an end-to-end run failing on a mutation at this path, a regression test at most, no new seam-level pin. A run that merely executes the path does not count.
- (d) **duplication**: which existing test it duplicates or supersedes.

A reviewer rejects tests missing (a)–(d). The specification writer receives a lookup of existing tests for the behavior.

"Green but measuring nothing" patterns to reject: literal compared with literal; containment checked over an already-filtered collection; a derived local checked while the stored state carries the fault; a nil check true on both branches; a source-text scan where the property needs the type.

**Tooling** (scripts, test harnesses, validators): a failure that is loud (abort, nonzero exit, missing line, timeout) is tested by the tool's next live run: no new tests, no mutation probes, no fix rounds for its nits. Tests and probes are owed only where a tooling bug is silent, harmful (leaks a secret, performs a destructive step), or can fake a pass or admit bad evidence (verdicts, gates, validators).

**Checks versus instructions**: a proposal to cover a documented rule weighs a mechanical check against one line in the writing agent's definition, and names its pick with the reason.

## Field evidence

For measurements on real systems (a measurement window is a scheduled run on real hardware or services; a session driver is the script that runs it; a leg is one measured scenario within it):

- A session driver or run plan gets one review pass before its window: destructive steps versus evidence owed, patterns replayed on a real log, timeouts versus leg durations, conditions that void the run.
- A breakdown reconciles the sum of its parts with a logged total before posting; the remainder is labeled "unattributed". A figure a design decision rests on gets an independent recount. Posted numbers are labeled measured, arithmetic, or inferred.
- After its window, a measurement tool is not reviewed again; the run's files are. A later tooling finding blocks only if it changes an outcome on the recorded files or names a sequence the next window can produce.

## Issues and selection

Forge issues are the queue; setup, labels, and platform differences are in `docs/forge.md`. Start from the pinned queue guide, scan priority issues across the repository, then the selected issue and its milestone.

- **One current specification**: when scope, acceptance, or dependencies change, revise the issue body in place. Remove superseded instructions; never prepend a correction while the contradicted text stays actionable below it. Read the whole issue before selecting or updating it, and verify the saved result.
- **Dependencies**: a required predecessor is a `Blocked by #N` line in the requiring issue's body. A closed predecessor is not a satisfied requirement.
- **Queue guide**: the pinned issue holds priorities and navigation only; never per-merge progress.
- **Priority**: at most one priority label. `priority:urgent` (credible data-loss, security, or work-blocking risk) interrupts safely: preserve the current branch and plan first. `priority:next` follows the current slice. No label means normal scheduling, not low risk.
- **Stage**: at most one of `stage:measure` (needs a measurement; the body names it and its yardstick), `stage:design` (needs an ADR), `stage:build` (design accepted). Whoever posts the evidence moves the stage in the same step. A parked label overrides scheduling but keeps the stage.
- **Selection**: scan all open issues for urgent work; otherwise finish the current slice, then unblocked next-priority work, then normal work under the project's priorities. Ties: impact, then dependencies unlocked, then smallest useful scope. Issue numbers are not priority.
- **Tracks and milestones**: tracks are persistent labels for areas of work; milestones are finite outcomes with completion criteria and exclusions. Assign work issues, not their pull requests. A milestone does not enforce dependencies. Zero open issues alone does not close a milestone; never move unfinished work out to claim completion.
- **New findings**: the issue searcher first searches all issue bodies and comments for a duplicate or the tracking issue. A new bug never silently expands the current pull request.
- **References**: write issue numbers and commit IDs bare in issue and pull-request text and commit messages, never in code spans: forges skip code spans when linking and closing, and the merge reports success either way. Use the closing keyword only when the issue's whole scope is discharged; otherwise a plain reference.

## Landing

1. **Identity**: the slice worktree is the assigned one, on its branch, with a clean status.
2. **Sync**: merge the current target branch into the slice branch. Never rebase or squash evidence-bearing history: pinned evidence rows must stay reachable.
3. **Conflicts**: stop and report conflicted paths; do not guess.
4. **Verify** the merged candidate with the project's full verification on a clean tree. Read the counts.
5. **Push** (never force) and open the pull request (the forge fills in `.github/pull_request_template.md`).
6. **Wait** for the required check on that exact head, in the background. Never merge past a red check.
7. **Merge** with an ordinary merge pinned to the checked head commit ID, by whoever holds merge authority, requesting remote branch deletion explicitly (`docs/forge.md` § Platform differences). A moved head means re-sync, never retry with another ID.
8. **Verify**: the merge commit exists; each referenced issue's state matches the intent (do not trust the keyword); the remote branch is deleted.
9. **Primary checkout**: fast-forward only if it is on the target branch, clean, and idle; otherwise skip and say why.
10. **Clean up** (below), then report: pull request, merge commit, issue states, cleanup done and retained with reasons.

Without publication authority, stop after step 4; without merge authority, stop after step 6; report what is pending. The Claude Code `/land` command follows these steps.

## Post-merge cleanup

Routine after verified integration; no separate approval. Run from outside the target. Older or unfamiliar trees need an audit first; no bulk sweep.

- **Ownership and liveness**: session-owned; workers finished; no live session in the tree. A quiet process or clean status is not proof of a finished session.
- **History**: after verifying the merge and refreshing the target, the tree's head and every branch to delete pass `git merge-base --is-ancestor <ref> <target>`. Squash or cherry-pick equivalence is not preserved ancestry.
- **Files**: no tracked, untracked, or ignored file that is unique evidence (logs, probe snapshots, reports, plans); preserve those durably first. Unknown artifacts mean retain.
- **Consumers**: no active plan, pending pull request, handoff, or evidence depends on the directory.
- **Remove**: `git worktree remove <path>`, then `git branch -d <branch>`. Never force, never `-D`, never recursive deletion. A refusal means retain, with the reason.
- **Report** removed and retained trees, each retention with a specific reason; revisit when it clears. "Needs another decision" is not a retention reason.

## Records with different jobs

- Requirement: what the system must do.
- ADR: why a consequential approach was chosen and its binding rules. It cites no work items.
- Implementation record: which of an ADR's obligations are built, with their evidence.
- Evidence row: one probe, control, or finding at one exact tree.
- Work item: a bounded deliverable and its current readiness.
- Plan: execution state for that item, including the next step and unresolved findings.
- Test specification: independently derived tests with named faults.
- Review: independent findings and the candidate examined.
- Integration or release history: Git and forge history.

## Offline operation

For local models, provision weights and the runtime before disconnecting; provision tools, packages, and fixtures too. Verify that the chosen harness and model actually operate offline. Keep requirements, ADRs, plans, and verification code in Git. Build, test, review, and commit locally within the configured authority.

Before disconnecting, copy the selected issue body, its milestone criteria, dependencies, and priorities into the active plan, with source, retrieval time, issue version where available, and the local base commit. Treat the copy as read-only. Record discoveries in the plan as pending reconciliation; do not invent remote IDs: reserve IDs before going offline or use collision-resistant temporary IDs and reconcile them explicitly. An unavailable stronger review leaves that layer pending; it does not discard local work.

After reconnecting, fetch the target branch and issue state, search for existing issues before filing pending discoveries, reconcile scope, integrate, and rerun affected checks and review. An offline review is evidence for the revision it inspected, not approval of later changes.

## Closing without relying on memory

Closure is manual unless the project installs checks. Review the work item and each affected ADR obligation before declaring completion. Do not embed a commit's own final hash in that commit; obtain merge and release evidence from history.

From a branch commit, `git log --merges --ancestry-path --reverse <commit>..<target>` lists merges in landing order; the first that integrated a pull request is the landing merge. A `--first-parent` variant misses commits made before the branch merged its target.
