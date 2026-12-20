@AGENTS.md

Read `docs/project.md` for project-specific commands and authority. Load the relevant role instructions when delegating. Agent configuration lives in `.claude/agents/`, commands in `.claude/commands/`; harness notes in `docs/harnesses.md`. The wrappers do not enforce model-tier or merge policy.

- Pass worktree isolation on every implementer and reviewer spawn, even though their definitions set it, and assign a worktree to any other spawn that writes files; state model and effort on spawns that do not pin one.
- Run long waits (test suites, required checks, subagents) in the background; act when they finish.
