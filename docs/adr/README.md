# Architecture decisions

> **TL;DR:** An ADR holds a decision's current rules, written in layers so a reader can stop early. Each rule's owner holds its complete current text: amend in place, history in Git. Implementation state lives in a separate record per ADR.

Create a new ADR from `templates/adr.md` and its implementation record from `templates/adr-implementation-record.md` (the Claude Code `/new-adr` command does both). Number ADRs sequentially: `docs/adr/NNNN-<slug>.md`, record at `docs/adr/impl/NNNN.md`.

## Lifecycle

Decision status is a closed set: **Proposed**, **Accepted**, **Superseded by ADR-MMMM**, **Withdrawn**. Only an optional date may follow the status token; who accepted it, and which rules, go on their own header line.

- **Withdrawn** means never accepted: the premise was refuted, usually by measurement, or the decision was abandoned. Keep the body unchanged as the record of why, so the idea is not rebuilt by reflex.
- **Superseded** marks an accepted decision that a later ADR replaced as a whole. Do not repurpose it for withdrawal.

A new ADR, or an amendment that changes a rule, is drafted on its own branch and merges only once accepted: draft, review, and the decision owner's acceptance land in one pull request. Exception: when other work must build on or cite the proposed text before acceptance, merge it as Proposed and say why in the pull request. An amendment merged before acceptance lands as a new Proposed ADR naming the pins it would change; the owner's pin is edited only on acceptance.

## Amend the owner in place

Each rule (pin) has one owning ADR, and that ADR's text is the complete current rule. A later decision edits the owner's pin in place and rechecks the records that cite it. Do not append "Amendment" or "Addendum" sections: a reader would have to replay a chain of corrections to learn the current rule, and known-false text would stay in the body. When nothing of a pin survives, hollow it to a pointer naming its successor. Replacing a whole ADR is the rare case for **Superseded**.

Rewording an untouched pin to fit a new style is itself a ruling; leave it. Re-pointing a citation that names a moved rule, without changing its wording, is maintenance.

History is in Git: the commit that changed a pin leads to its merge and pull request. Record every alternative actually weighed and why it lost, including designs built and then replaced; a decision whose rejected options are missing gets relitigated.

## Read and write by layer

ADRs are read far more often than written. Each layer is complete at its depth:

1. TL;DR (first three lines): the decision, its load-bearing reason, status.
2. Header lines.
3. Each section's first line, and each pin's bold title, which states its rule as one sentence.
4. Pin bodies and the Ordering section: the binding text. A pin's ID is its obligation ID.
5. Consequences and Alternatives.
6. Evidence, after an `*Evidence:*` label. Within that pin or section, nothing binding appears after the label.

Act only on a pin's full body. Change a pin only after reading its Alternatives and evidence. Keep ADRs short; long ADRs decay.

## Implementation state

The ADR carries one header line, `- **Implementation**: record docs/adr/impl/NNNN.md`, and nothing else about delivery. The record opens with the ADR's value:

- **open**: no obligation built;
- **partial**: some built, the rest still intended;
- **partial-closed**: some built, the rest deferred or retired, and the ADR states which and why;
- **complete**: every obligation built.

The record then lists what is built (by name, with the check that proves it), what is not built, evidence, and progress of the ADR's ordered steps and deferral triggers. It holds current state only.

Why separate: ADR text changes only by ruling, while implementation state changes with every slice. Mixing them either forces a ruling for each status update or lets state sentences drift into binding text. Record edits need no ruling, but a record edit marking an ordered step or deferral trigger done unlocks later work and gets one independent review against its evidence. Moving a state sentence or a legacy implementation line verbatim from an ADR into its record is maintenance; a sentence that reads as binding stays in the ADR and goes to the architect. A sentence in a record that reads as a rule binds nothing and is a defect; move the rule to its ADR.

The change that implements an obligation updates the record in the same diff as the code, and review checks the record against code, tests, and evidence. A record may cite issues for owed or next work; ADR text may not. A missing record means unknown: verify in code. A partly delivered ADR stays accepted.

Per-obligation truth lives where it can be checked: code, tests, and evidence rows that cite the obligation IDs. A specification that reads as further along than the code misleads the next implementer.

## Citations

References inside an ADR point only at durable in-repository records: decision and obligation IDs, requirement IDs, evidence-row IDs, commit IDs, and repository paths. Never issue or pull-request numbers, forge URLs, or work-queue IDs. The direction is one-way: work items and pull requests cite the ADR, and the ADR states its own deferrals. `scripts/validate-adr-refs.py` enforces the common forms on numbered ADR files (records excluded) and runs in CI: `#N`, `GH-N`, `issue N`, `PR N`, `pull request N`, `/issues/N`, `/pull/N`, `/pulls/N`, `!N`. Other forge URLs and legacy file-queue IDs are checked by review only. An adopting project with older ADRs writes its adoption commit into `docs/adr/.adr-refs-cutoff`: lines last changed at or before it stay legacy until edited. A true false positive or an outside-repository reference is excused by a same-line `<!-- adr-refs: allow TOKEN: reason -->` naming each token. Code is anchored by name (`Type.member`, or file plus named construct); a line number appears only as `path:N@commit`.

Historical shipment evidence survives later changes. Evidence that behavior still holds can become stale when the relevant code or environment changes. Do not confuse those two claims.
