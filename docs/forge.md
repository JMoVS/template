# Forge setup and conventions

> **TL;DR:** Issues on the forge are the work queue; Git holds ADRs, code, plans, and evidence. The template targets GitHub or Forgejo through the shared `.github/` directory. One pinned queue-guide issue holds priorities; labels, milestones, and `Blocked by` lines hold the rest.

## Setup (once, with the user's authorization: these change hosted settings)

- **Repository**: record host, owner/name, and the CLI or API helper in `docs/project.md`. GitHub: `gh`. Forgejo: its API through a small helper or `tea`/`fj`; authenticate from a credential store, never a token pasted into chat or printed.
- **Labels**: `priority:urgent`, `priority:next`; `stage:measure`, `stage:design`, `stage:build`; `state:parked`; one `track:<area>` per continuing area. Semantics: `docs/workflow.md` § Issues and selection.
- **Queue guide**: one pinned issue holding product priorities, selection rules, and links to milestone and label filters. Update it only when priorities, navigation, or rules change; never per-merge summaries, copied issue lists, or hand-kept counts. Record its number in `docs/project.md`.
- **Milestones**: finite delivery goals; the description states scope, completion criteria, and exclusions. Dates only when agreed.
- **Branch protection** on the integration branch: pull requests only; the `Repository checks` job (`.github/workflows/verify.yml`) required; branch must be up to date; applies to administrators. No direct pushes.
- **Templates**: `.github/ISSUE_TEMPLATE/work.md` and `.github/pull_request_template.md` are read by both forges. They are reminders, not enforced proof of completion.

## Platform differences

| Topic | GitHub | Forgejo |
| --- | --- | --- |
| Template and workflow directory | `.github/` | `.forgejo/` first; falls back to `.github/` (workflows only when `.forgejo/workflows` is absent) |
| Actions | GitHub Actions | Forgejo Actions: similar syntax, not designed to be compatible; runner labels are per instance |
| Closing keywords | `Closes`/`Fixes`/`Resolves #N` in the PR description or a commit message | Same defaults (admin-configurable); closes only if the merger may close the issue |
| Issue dependencies | Native relationships exist; still write `Blocked by #N` in the body, the portable form | `Blocked by #N` in the body |
| Branch deletion on API merge | Repository setting | Pass `delete_branch_after_merge: true` explicitly; the UI default does not apply to API requests |
| Re-running a job | CLI or UI | Web UI only on some versions; check yours before scripting a re-run |

References written in code spans neither link nor close on either forge, and the merge reports success either way: write issue numbers and commit IDs bare, and verify issue state after merging.

Forge numbers do not survive a migration and issue text is revised in place: ADRs never cite them (`docs/adr/README.md` § Citations).

## Migrating an existing file queue

Migrate the active items once, keeping old IDs as aliases in the new issue bodies (never reused). Freeze the old file as `docs/archive/BACKLOG.md`, a read-only snapshot for offline context and old referents; never edit it as a queue again.

## Offline

The forge is unavailable offline; work continues from a cached issue copy in the active plan (`docs/workflow.md` § Offline operation). No background synchronization and no second editable queue.
