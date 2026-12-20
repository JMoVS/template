---
description: Land a slice branch: sync by merge, verify, push, open the pull request, wait for the required check, merge pinned to the checked head, verify, clean up.
---

Args: `<branch> <issue refs…>`, or `<pull request number>` for an existing one. Missing ⇒ ask. `<worktree>` = the assigned slice worktree, `<primary>` = the primary checkout. Authority must already be in the brief: no publication authority ⇒ stop after step 4; no merge authority ⇒ stop after step 6; report integration or merge pending.

Rules live in `docs/workflow.md` § Landing and § Post-merge cleanup; forge commands in `docs/project.md`. Nothing here merges, commits, edits, or switches branches in `<primary>`; its only writes are the fast-forward (step 9) and worktree and branch removal (step 10). Use absolute paths (`git -C <worktree> …`), one simple command per call.

1. **Identity.** `git -C <worktree> rev-parse --show-toplevel` prints exactly `<worktree>`; the worktree list shows it on `<branch>`; status is clean. Otherwise stop. Given a pull request number: read its head branch from the forge, and its worktree from the worktree list; none ⇒ ask.
2. **Sync.** Fetch, then `git -C <worktree> merge --no-ff origin/<target>`. Never rebase or cherry-pick: evidence rows must stay reachable.
3. **Conflicts.** List unmerged paths. Any conflict ⇒ stop, report paths, leave the merge in progress.
4. **Verify** the merged candidate with the project's full verification, explicit root and base, output outside the checkout. Read counts, not the word. Red ⇒ fix on the branch, back to step 2.
5. **Push** (never force); rejected ⇒ back to step 2. **Open** the pull request with a body following `.github/pull_request_template.md`: bare issue references, closing keyword only for a fully discharged issue, attribution as the session specifies.
6. **Wait** for the project's required check on that head, in the background; act when it finishes. Never sleep-poll in the foreground.
7. **Failure.** Read the check's log before re-running anything; fix on the branch, back to step 2. Never merge past red.
8. **Merge**, as its own call: ordinary merge pinned to the head commit whose check passed, requesting remote branch deletion per `docs/forge.md` § Platform differences, never in a way that deletes the local branch the worktree holds. Mismatch ⇒ re-sync, never retry with another commit.
9. **Verify and fast-forward.** Merged, merge commit recorded; each issue's state matches the intent; remote branch gone (else report cleanup pending). `<primary>` on the target branch, clean, idle ⇒ `git -C <primary> merge --ff-only origin/<target>`; otherwise skip and say why.
10. **Clean up** per § Post-merge cleanup, from outside the target: `git -C <primary> worktree remove <worktree>`, then, only after step 9 fast-forwarded, `git -C <primary> branch -d <branch>`. Never force. Uncertain ⇒ retain with reason.
11. **Report**, telegraphic: pull request · merge commit · issue states · remote branch · primary fast-forwarded or skipped · trees removed or retained with reason.
