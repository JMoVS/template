# Engineering with agents: a project starter

A small, language-neutral scaffold for projects developed over many sessions with different coding agents. It combines a few roles with durable requirements, architecture decisions and their implementation records, a single work queue, and mutation-backed evidence of completion.

Start small: an implementer and an independent reviewer are often enough. Add an architect when a consequential decision is unresolved, and a platform expert when an uncertain fact could change the design.

## Start here

1. Give your agent [START-HERE.md](START-HERE.md) to adopt this in a fresh or existing project. It contains a paste-ready prompt and the adaptation procedure.
2. Set up the forge per [docs/forge.md](docs/forge.md): labels, queue-guide issue, branch protection, and on Forgejo a runner.
3. File the first issue, configuring this starter, and work it like any other: fill in [project configuration](docs/project.md), [contributing](docs/contributing.md), and [requirements](docs/requirements.md); adapt [AGENTS.md](AGENTS.md) (who accepts decisions, who authorizes integration); configure real checks in [scripts/verify](scripts/verify), which deliberately fails, keeping CI red, until configured; delete optional parts not adopted. Deleting `docs/adr/` means deleting the ADR steps in `.github/workflows/verify.yml` too, or CI fails. For an existing repo, merge the useful parts into its established records using the adoption guide and preserve its verification.
4. Choose a license before publishing this as a reusable public template.

Use this as a normal repository with a working tree. Git's `--bare` repository mode is a different thing and is unnecessary here. The starter contains no application code or chosen license.

## The parts

| Part | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Shared working contract |
| [Contributing](docs/contributing.md) | Harness-neutral path for people and other tools: build, test, CI, which rules bind whom |
| [Roles](docs/roles/README.md) | Architect, platform expert, implementer, reviewer, issue searcher |
| [Forge](docs/forge.md) | Issues as the queue; GitHub or Forgejo setup and differences |
| [Workflow](docs/workflow.md) | Coordinator and workers, review, tests, issues, landing, cleanup, offline work |
| [ADRs](docs/adr/README.md) | Decision lifecycle, amend in place, read by layer, implementation records, citations |
| [Probe ledger](docs/probe-ledger/README.md) | One evidence row per probe, control, or finding, pinned to a tree |
| [Templates](templates/README.md) | Copyable records, test specification, and delegation brief |
| [Model policy](docs/model-policy.md) | Optional capability routing and review floors |
| [Production promotion](docs/production-promotion.md) | Optional parked process for leaving development mode |
| [Harness adapters](docs/harnesses.md) | Claude Code wrappers, commands, hooks; other harnesses |
| [Automation roadmap](docs/automation-roadmap.md) | Proposed checks, explicitly unimplemented |

The structure is distilled from a long-running agent-developed project and generalized. The generalized templates are a starting design, not a claim that every coding agent follows them reliably. This package supplies instructions and examples; it ships one validator (ADR citations, run in CI), plus `scripts/check-template-links.py`, which checks this template's own docs and runs only in this repository; adopters may delete it. It does not implement other validators, hooks, backlog synchronization, model attestation, or merge gates.

For sharing, start with the adoption guide and worked example. Use this repository as a template for fresh projects, or point an agent at START-HERE.md to adapt the workflow to an existing project. The workflow assumes a forge, GitHub or Forgejo, whose issues are the work queue.
