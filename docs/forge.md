# Forge setup and conventions

> **TL;DR:** Issues on the forge are the work queue; Git holds ADRs, code, plans, and evidence. The template targets GitHub or Forgejo through the shared `.github/` directory. One pinned queue-guide issue holds priorities; labels, milestones, and `Blocked by` lines hold the rest.

## Setup (once, with the user's authorization: these change hosted settings)

- **Repository**: record host, owner/name, and the CLI or API helper in `docs/project.md`. GitHub: `gh`. Forgejo: its API through a small helper or `tea`/`fj`; authenticate from a credential store, never a token pasted into chat or printed.
- **Labels**: `priority:urgent`, `priority:next`; `stage:measure`, `stage:design`, `stage:build`; `state:parked`; one `track:<area>` per continuing area. Semantics: `docs/workflow.md` § Issues and selection.
- **Queue guide**: one pinned issue holding product priorities, selection rules, and links to milestone and label filters. Update it only when priorities, navigation, or rules change; never per-merge summaries, copied issue lists, or hand-kept counts. Record its number in `docs/project.md`.
- **Milestones**: finite delivery goals; the description states scope, completion criteria, and exclusions. Dates only when agreed.
- **Branch protection** on the integration branch: pull requests only; the check from `.github/workflows/verify.yml` required (its exact name: § Platform differences); branch must be up to date; applies to administrators. No direct pushes.
- **Forgejo Actions**: enable the repository's Actions unit; make sure a runner is available; set the workflow's `runs-on` to a label that runner offers, on an image with `python3` and `git` (the default image carries only Node.js). With no matching runner the job waits forever instead of failing.
- **Templates**: `.github/ISSUE_TEMPLATE/work.md` and `.github/pull_request_template.md` are read by both forges. They are reminders, not enforced proof of completion.

## Platform differences

| Topic | GitHub | Forgejo |
| --- | --- | --- |
| Template and workflow directory | `.github/` | Templates from `.forgejo`, `.gitea`, `.github`, or `docs`; workflows from `.forgejo/workflows`, or `.github/workflows` only when that is absent |
| Required-check name | `Repository checks` (the job name) | `Repository checks / Repository checks (pull_request)` (workflow name / job name (event)): renaming either breaks protection |
| Actions | GitHub Actions | Forgejo Actions: similar syntax, not designed to be compatible; runner labels are per instance |
| Closing keywords | `Closes`/`Fixes`/`Resolves #N` in the PR description or a commit message; only for pull requests into the default branch | Same defaults (admin-configurable); closes only if the merger may close the issue |
| Issue dependencies | Native relationships; still write `Blocked by #N` in the body, the portable form | Native (enabled by default); still write `Blocked by #N` in the body |
| Branch deletion on merge | Repository setting (auto-delete head branches), or `git push origin --delete <branch>` after the merge; avoid `gh pr merge -d`, which also deletes the local branch a worktree may hold | Pass `delete_branch_after_merge: true` explicitly; the UI default does not apply to API requests |
| Re-running a job | CLI or UI | Web UI only before v17 (v17 adds a re-run API) |

References written in code spans do not link on either forge and do not close on Forgejo (GitHub's docs are silent on closing), and the merge reports success either way: write issue numbers and commit IDs bare, and verify issue state after merging.

Forge numbers do not survive a migration and issue text is revised in place: ADRs never cite them (`docs/adr/README.md` § Citations).

## Migrating an existing file queue

With the user's authorization (it creates hosted issues), migrate the active items once, keeping old IDs as aliases in the new issue bodies (never reused). Freeze the old file as `docs/archive/BACKLOG.md`, a read-only snapshot for offline context and old referents; never edit it as a queue again.

## Offline

The forge is unavailable offline; work continues from a cached issue copy in the active plan (`docs/workflow.md` § Offline operation). No background synchronization and no second editable queue.
