---
description: Scaffold a new ADR and its implementation record from the templates, then hand off to the architect to write the content.
---

Optional args: `<slug>` or `<slug> "<title>"`.

1. **Sanity check.** If the conversation holds no actual decision to record (alternatives weighed, a choice, consequences), stop and say a concrete decision is needed first. This command scaffolds a decision; it does not invent one.
2. **Worktree.** Scaffold on the ADR's own branch in an assigned worktree, never in the primary checkout (`docs/workflow.md` § Coordinator and workers).
3. **Number.** List `docs/adr/`, take the highest four-digit prefix, add one, zero-pad to four digits → `NNNN` (none yet ⇒ `0001`). Use it verbatim.
4. **Slug and title.** Use the args; otherwise ask. Kebab-case slug matching existing ADRs; one-line title without the `ADR-NNNN:` prefix.
5. **Create.** Copy `templates/adr.md` to `docs/adr/NNNN-<slug>.md`: substitute number and title in the heading, number in the Implementation line, today's date, and the deciders. Status stays Proposed. Copy `templates/adr-implementation-record.md` to `docs/adr/impl/NNNN.md` and substitute the number. Leave section bodies as placeholders.
6. **Hand off** to the `architect` agent: the worktree, branch, and base; both paths; a one-paragraph summary of the discussion (what is being decided, alternatives raised, the user's preference, requirements and earlier ADRs in play); an instruction to write the content in place per `docs/roles/architect.md`.

Do not write the ADR content yourself: scaffolding is this command's job; the reasoning is the architect's.
