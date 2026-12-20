# Capability and review policy

> **TL;DR:** Route work by capability category, not model name. Review floors rise with how silently a defect would fail. Record the actual model and effort on every spawn. Nothing here is enforced; it is assignment guidance.

## Categories

Use categories that can be remapped as models change. Keep the exact model, version, and reasoning settings in `docs/project.md`, informed by performance on the project's tasks.

| Category | Suitable starting scope |
| --- | --- |
| Bounded | Mechanical changes with explicit scope and strong checks: collate, look up, format |
| Advanced | Multi-file implementation, routine design tradeoffs, substantial debugging; the routine default |
| Frontier | Novel architecture, verdict logic, difficult failure analysis, consequential independent review |

Frontier is the strongest routine category. Anything above it (a larger model, maximum effort) is the most expensive option and is used only by the decision owner's choice. These are routing hints, not measured intelligence scores. Quantized or local models do not inherit a category from their family name or size; unknown configurations remain unclassified. A model's own statement about its category is not qualification. Harness choice does not determine category.

## Per spawn

- State the model and effort explicitly on every spawn whose definition does not pin one; general-purpose agents otherwise inherit the coordinator's model.
- Example role defaults: issue searcher bounded; implementer advanced at medium effort, raised per spawn for verdict logic or otherwise hard slices; architect, platform expert, and reviewer frontier. Unsure means advanced.
- Bounded-category output gets a coordinator spot check.

## Review floor by change class

Effective floor = the strongest of the repository rule, the owning ADR's floor, the work item's assessment, and diff-derived triggers. Existing stricter rules prevail.

| Change class | Review floor |
| --- | --- |
| Mechanical or documentary, no altered invariant or gate | One advanced review |
| Ordinary implementation whose failures discriminating tests observe | One advanced review |
| Novel invariant or architecture, or evidence-validator logic | One frontier review |
| Silent-failure logic: data integrity, access, verdicts, persistence ordering, merge or evidence admission | Two independent frontier reviews; independent test specification before implementation |

When scope or newly affected requirements grow before integration, reassess the floor. A path-to-requirement map can flag potential impact but cannot discover all semantic effects; require an explicit impact assessment too.

Requirement citations are inputs, not classifiers: mentioning a safety requirement in a comment does not escalate a typo fix, and omitting it does not exempt a diff that changes a gate. Classify verification infrastructure too: a false-green gate has broad impact without touching the product.

## Work-item assessment

Each work item can record analysis category, implementation recommendation, minimum review category and count, reason, and the scope changes that would escalate it. Mark an initial assessment provisional; leave older items visibly unassessed rather than filling the lowest category. Split out bounded subtasks instead of claiming a lower-category implementer met a higher minimum.

## Independence and evidence

Two independent reviews means separate agents and worktrees at the same candidate, with different starting lenses and no shared findings before initial verdicts. Two passes by one reviewer do not count twice, and several agents can share blind spots. Relevant code or base changes invalidate affected reviews. A tier never compensates for a missing census, mutation, or test obligation.

If adopted later as a merge rule, use protected policy and trusted harness or CI provenance for model, version, reasoning setting, role, candidate, and outcome. A model's self-written "frontier reviewed" label is not attestation; missing provenance remains unverified. Several agents using one account do not constitute several native forge approvals. A pull request cannot weaken the policy that judges it.

## Offline

Local models may inspect, implement bounded subtasks, test, review provisionally, and commit offline. When the required category is unavailable, label the branch review-pending; do not discard work, call a hosted model silently, or claim merge readiness.

Permit documented, authorized exceptions where the project chooses; record the reason and residual risk. Do not silently downgrade requirements to make a gate pass.
