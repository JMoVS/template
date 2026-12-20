# Harness adapters

Keep shared rules in `AGENTS.md` and role prompts in `docs/roles/`. Test instruction loading in the exact harness and version you use. Keep each rule in one place: adapters point at the shared files instead of restating them.

## Claude Code

- The root `CLAUDE.md` imports `AGENTS.md` with the documented `@path` syntax and adds Claude-specific lines only.
- Role wrappers in `.claude/agents/` tell each subagent to read the shared contract and its role file. Implementer and reviewer request worktree isolation in frontmatter; still pass isolation on each spawn, including named agents. The issue searcher pins a small model and read-only tools; the others use `model: inherit`. Select real models per `docs/model-policy.md` and state them on each spawn. Inheritance is not capability enforcement.
- Do not put `memory:` in agent definitions: durable learnings go to notes or ADRs, continuity comes from resuming the agent.
- Commands in `.claude/commands/`: `/new-adr` scaffolds an ADR and its record, `/probe` runs one mutation-probe cycle, `/land` runs the landing sequence. Agents without the Skill tool follow the files by hand.
- Hooks in `.claude/settings.json` (none shipped). A PostToolUse hook on Edit, Write, and Bash can run the project's record validators on each change (for example `validate-adr-refs.py` after edits under `docs/adr/`). Take the root from the `cwd` in the hook's input JSON (`git -C "$cwd" rev-parse --show-toplevel`), never `$CLAUDE_PROJECT_DIR`: that stays at the session's start directory when the agent works in a worktree, so the hook would check the untouched primary checkout and always pass; a PreToolUse hook on Bash can refuse unsafe commands. A hook's findings reach the model only via stderr with exit code 2; stdout is debug-log only. A hook run with an empty payload proves nothing. Other harnesses run the same validators by hand.
- Long waits (test runs, required checks) run in the background and re-invoke the agent on exit. Never a loop polling the process table by pattern: it matches its own command line and never ends.

Reference: [memory imports](https://code.claude.com/docs/en/memory), [subagents](https://code.claude.com/docs/en/sub-agents), [hooks](https://code.claude.com/docs/en/hooks).

## Other harnesses

Codex uses `AGENTS.md` according to its discovery and scope rules; the Claude wrappers do not configure Codex agents. Supply the shared role prompt and delegation brief explicitly when delegating there. Reference: [AGENTS.md guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

For other harnesses and local-model runtimes, configure an entry point that reads the shared contract, project configuration, and assigned role; people and unconfigured harnesses start at `docs/contributing.md`. This package includes no tested adapters for them. Do not assume every tool recognizes the same filenames, imports, permissions, or isolation settings.

## Sandboxes

- A refused command is not necessarily a denied permission: some harnesses refuse what they cannot parse (heredocs, compound forms). Reword to a simple form first; call it a permission boundary only once a simple form is refused too.
- Inside a sandbox, host-state reads can fail false-empty rather than with an error. Never diagnose from an empty read; ask the user.
- Adapter prompts constrain intended behavior; actual filesystem isolation, tool permissions, and review identity depend on the harness. Smoke-test those before giving agents concurrent modifying work.
