# Project configuration — NOT CONFIGURED

Fill this in before implementation. Unknown configuration must not be reported as a successful check.

| Setting | Value |
| --- | --- |
| Purpose and boundaries | TODO |
| Mode | TODO: development (iteration speed; `docs/production-promotion.md` parked) or production |
| Language, toolchain, supported platforms | TODO |
| Dependencies and offline provisioning | TODO |
| Build and meaningful test commands | TODO; how to read their counts |
| Required environments / manual checks | TODO |
| Canonical verification entry point | `sh scripts/verify` — currently a failing placeholder |
| Heavy runs | TODO: may agents build and test concurrently on one host, or one at a time? |
| Forge | TODO: GitHub or Forgejo; host; owner/name |
| Forge helper (issues, pull requests, check status, merge) | TODO: `gh`, or the Forgejo API helper; credential source |
| Queue guide issue | TODO: number of the pinned issue |
| Required check | `.github/workflows/verify.yml`: GitHub `Repository checks`; Forgejo `Repository checks / Repository checks (pull_request)`, runner label TODO |
| Target integration branch | TODO |
| ADR acceptance authority | TODO: person or explicitly delegated role |
| Commit / integration / publication authority | TODO |
| Definition of shipped | TODO: integrated, released, or deployed; choose explicitly |
| Capability routing and required reviews | TODO, or explicitly omit; see `docs/model-policy.md` |
| Evidence ledger | `docs/probe-ledger/`, or explicitly omit |
| Harness hooks | TODO: which validators run as hooks, or none |

The work queue is the forge's issue tracker (`docs/forge.md`). Do not keep a second editable queue.
