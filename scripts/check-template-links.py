#!/usr/bin/env python3
"""Template self-check: every Markdown link and backticked repository path in the template's docs resolves.

Runs in the template repository's own CI only (.github/workflows/verify.yml). Placeholder paths (NNNN, YYYY,
<...>, fictional examples) and paths the docs name on purpose without shipping them are exempt below.
Exit 0 = all resolve; 2 = a missing target or no Markdown files found. Stdlib only.

    python3 scripts/check-template-links.py [--root DIR]
"""
import argparse
import re
import sys
from pathlib import Path

LINK_RE = re.compile(r"\]\(([^)#\s]+)")
PATH_RE = re.compile(r"`((?:docs|templates|plans|scripts|\.claude|\.github)/[^`\s*<]+)`")
PLACEHOLDERS = ("NNNN", "YYYY", "EX-1")
# Named in the docs on purpose, not shipped: a project creates them.
NOT_SHIPPED = {".claude/settings.json", "docs/archive/BACKLOG.md", "docs/adr/.adr-refs-cutoff"}
SKIP_DIRS = {".git", "node_modules", "__pycache__"}


def check(root):
    files = [p for p in root.rglob("*.md") if not SKIP_DIRS.intersection(p.relative_to(root).parts)
             and ".claude/worktrees" not in p.relative_to(root).as_posix()]
    missing = []
    for p in sorted(files):
        text = p.read_text(encoding="utf-8")
        for m in LINK_RE.finditer(text):
            target = m.group(1)
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if not (p.parent / target).exists():
                missing.append((p.relative_to(root), "link", target))
        for m in PATH_RE.finditer(text):
            target = m.group(1)
            if any(x in target for x in PLACEHOLDERS) or target in NOT_SHIPPED:
                continue
            if not (root / target).exists():
                missing.append((p.relative_to(root), "path", target))
    return files, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    root = Path(ap.parse_args().root).resolve()
    files, missing = check(root)
    if not files:
        print("check-template-links: no Markdown files under %s; expected: the template checkout root" % root,
              file=sys.stderr)
        return 2
    for path, kind, target in missing:
        print("  - %s: %s %s does not exist" % (path, kind, target), file=sys.stderr)
    print("check-template-links: files=%d missing=%d" % (len(files), len(missing)),
          file=sys.stderr if missing else sys.stdout)
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
