# Roles

The coordinator keeps one coherent task, runs the mechanical checks, and integrates results. These are roles, not permanent model identities or mandatory stages for every edit.

| Role | Use when | Handoff |
| --- | --- | --- |
| [Architect](architect.md) | A consequential choice has competing designs | Proposed ADR with falsifiable obligations |
| [Platform expert](platform-expert.md) | An unknown external behavior could change the design | Sourced facts, experiment, uncertainty, as a note |
| [Implementer](implementer.md) | Scope and design are sufficiently settled | Candidate changes, probe list, and evidence |
| [Reviewer](reviewer.md) | A candidate needs independent challenge | Graded findings, mutations, coverage limits |
| [Issue searcher](issue-searcher.md) | Before filing an issue or calling something untracked | Duplicates, tracking issue, adjacent issues |

Give independent reviewers requirements and the candidate, but avoid seeding their first pass with the implementer's conclusions or each other's findings. Independence comes from the brief, not the model tier. Different starting lenses help; neither reviewer is forbidden the other's ground.

Keep each rule in one place. Agent definitions point at these role files and the shared contract instead of restating rules; restated copies drift.
