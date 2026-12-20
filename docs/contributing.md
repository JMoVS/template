# Contributing — NOT CONFIGURED

> **TL;DR:** Build, test, and open a pull request with the commands below. Some rules are enforced by CI, some only by review, and some bind agents only. This page is harness-neutral: for people and for agents outside the configured harness.

Queue: issues on the forge (`docs/forge.md`). Authority: `docs/project.md`. Never commit on or push to the integration branch; work on a branch named per `docs/workflow.md` § A bounded change.

## Build and test

- Build: TODO.
- Test: TODO. Read the count and the skips, not the word "passed": a filter matching nothing can print "passed". Baseline = zero failures; any failure is real.
- Expected durations, and the point past which a run is a hang: TODO.
- Checks needing special environments or privileged access: TODO.

## What CI checks

`.github/workflows/verify.yml` (required-check name per forge: `docs/project.md`) runs, on every pull request: the ADR citation check, its self-tests, and `sh scripts/verify`. Locally, the same three commands. TODO: what `scripts/verify` runs once configured.

## Land it

1. Merge the current integration branch into yours (never rebase: evidence rows must stay reachable); run the full local check on a clean tree.
2. Push and open a pull request; the forge fills in `.github/pull_request_template.md`.
3. Wait for the required check; on failure, read its log, fix on the branch, push again.
4. Merge, by whoever holds merge authority: ordinary merge of the checked head.

## CI-enforced rules (validator named)

- ADRs cite no issue or pull-request references in the forms `#N`, `GH-N`, `issue N`, `PR N`, `pull request N`, `/issues/N`, `/pull/N`, `/pulls/N`, `!N`: `scripts/validate-adr-refs.py --root .` (findings name file, line, token, and the expected form). Other forge URLs and legacy queue IDs: review only.
- TODO: further project rules, one line each with the check that enforces it, and the first failures a typical change hits.

## Review-expected (no validator; a reviewer will ask)

- ADRs amended in place, never by an appended amendment section; ADRs cite no issues or pull requests.
- Commits atomic, single-concern, citing requirement or ADR IDs; refactor split from behavior change. Issue numbers and commit IDs bare in text.
- A behavior change comes with a test that fails when the behavior is removed.
- Design decisions in ADRs, not source comments. No swallowed errors. No new third-party dependency without an ADR.

## Agent workflow only (a person may skip; CI never checks)

Coordinator and worktree split · model routing · dual review and reviewer mutations · census briefs · harness hooks (CI runs the same validators).
