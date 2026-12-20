# Test specification — Outcome title (WORK-ID)

> **TL;DR:** Number of vectors and checks, by group · what gates what · findings against the ADR or brief.

Independent of the implementer: derived from ADR pins, requirements, specifications, and captured data, never from the implementation or the implementer's tests. Spec only, no production code.

Base commit: ... Sources read: ADR pins, requirement IDs, captures, references.
Existing tests for this behavior (lookup output): ...

## Scope and phases

What gates what; what is out of scope or must be run by a person.

## Shared fixtures and required seams

Each fixture or injected seam the tests need, and why a seam is needed when externally observable output is not enough.

## Findings

Where the ADR, the brief, or the code disagree, or a requested mutation would not fail under the ADR's rule. Each with a proposed resolution.

## Vectors

| ID | Pin | Setup and input | Expected observable result | (a) Named fault | (b) Level | (c) End-to-end run shown failing here (evidence row) | (d) Duplicates / supersedes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | XY-1 | ... | ... | the mutation that must make this fail | wire / file / interface / seam + reason | none / row ID ⇒ regression only | none |

## Mutation list

The named faults as a replayable list: site, exact anchor, mutation, test expected to fail.
