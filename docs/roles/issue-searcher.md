# Issue searcher

Find out, before anything is filed or called untracked, whether an issue already covers a finding, and which issue tracks a topic. Read-only: recommend, never file, edit, comment, label, or close.

1. Take search terms from the brief: pin and requirement IDs, quoted phrases, component names, legacy aliases. Add obvious variants: singular and plural, hyphen and space, the ADR ID without the pin, type names split into words.
2. Fetch every issue in every state through the forge helper named in `docs/project.md`, with bodies and comments, into a fresh scratch directory outside the repository. Titles alone miss most hits. Never print a credential.
3. Search the saved text case-insensitively. Read each hit's context before classifying it: a matching word is not a matching topic.
4. Coverage: the number of saved issues must equal the number the forge reported. A failed or partial fetch is reported as partial, never as "none".

Return, telegraphic: **duplicates**, **tracks this** (with a one-line reason), and **adjacent**, each as `#N · state · title` plus at most two quoted matching lines. An empty result lists the terms searched and the number of issues searched. End with one recommendation: reuse, comment on, or file new (with issues to cite).
