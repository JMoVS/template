# ADR-NNNN: Short title

> **TL;DR:** Decision or ruling · load-bearing why · status and date. Telegraphic, at most about 50 words, standalone: readers may stop here.

- **Status**: Proposed
- **Implementation**: record docs/adr/impl/NNNN.md
- **Date**: YYYY-MM-DD
- **Deciders**: who proposed; who accepted, and when, once accepted
- **Requirements**: REQ-..., NFR-...

*Status is one of Proposed, Accepted, Superseded by ADR-MMMM, Withdrawn. Layers, shallowest first: TL;DR · header · section first lines and pin titles · pin bodies, Ordering, obligations · Consequences, Alternatives · evidence.*

## Context

First line: the forces, one sentence. Then the situation and constraints; cite requirement IDs. Measured evidence last, after an `*Evidence:*` label.

## Decision

First line: the decision, one present-tense sentence. Then one pin per rule:

**XY-1 — The rule, one present-tense sentence.** Its complete binding text: scope, exceptions, conditions, and the observable acceptance condition that would show it built. *Evidence:* support; nothing binding follows this label within the pin.

## Ordering

Only when steps must happen in sequence: numbered steps, each with its gate. Delete otherwise.

## Consequences

First line: the main cost accepted, one sentence. What becomes true, positive and negative; new constraints and maintenance costs; impact on safety-critical requirements, stated explicitly. Deferrals, each with its reopen trigger.

## Alternatives considered

First line: the strongest rejected option and why, one sentence. Then every alternative actually weighed, two or three lines each: what it was and why it lost.

<!-- Cite only durable in-repository records: no issue, pull-request, or work-queue IDs, and never an invented future commit hash. Implementation state goes in docs/adr/impl/NNNN.md, never here. -->
