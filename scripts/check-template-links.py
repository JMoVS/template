#!/usr/bin/env python3
"""Template self-check: inline and reference-style Markdown links, and backticked repository paths, resolve.

Runs in the template repository's own CI only (.github/workflows/verify.yml). Placeholder paths (NNNN, YYYY,
<...>, fictional examples) and paths the docs name on purpose without shipping them are exempt below.
Not checked: anchors, `§ Section` references, HTML links. Paths with a placeholder segment (NNNN, YYYYMMDD-..., EX-1) are
exempt, so a typo inside one goes unnoticed. Exit 0 = all resolve; 2 = a missing target, a target
outside the root, or no Markdown files found. Stdlib only.

    python3 scripts/check-template-links.py [--root DIR]
"""
import argparse
import re
import sys
from pathlib import Path

LINK_RE = re.compile(r"\]\(<?([^)#\s>]+)")
REF_RE = re.compile(r"^\s*\[[^\]]+\]:\s*<?([^\s#>]+)", re.MULTILINE)
PATH_RE = re.compile(r"`((?:docs|templates|plans|scripts|examples|\.claude|\.github)/[^`\s*<]+|[A-Z][A-Z0-9_-]*\.md)`")
LINE_SUFFIX_RE = re.compile(r":\d+(?:@\w+)?$")
PLACEHOLDER_RE = re.compile(r"(?:^|/)(?:NNNN|YYYYMMDD-[^/]*|EX-1)(?:[./-]|$)")
# Named in the docs on purpose, not shipped: a project creates them.
NOT_SHIPPED = {".claude/settings.json", "docs/archive/BACKLOG.md", "docs/adr/.adr-refs-cutoff"}
SKIP_DIRS = {".git", "node_modules", "__pycache__"}


def check(root):
    files = [p for p in root.rglob("*.md") if not SKIP_DIRS.intersection(p.relative_to(root).parts)
             and ".claude/worktrees" not in p.relative_to(root).as_posix()]
    missing = []
    for p in sorted(files):
        text = p.read_text(encoding="utf-8")
        rel = p.relative_to(root)
        targets = [("link", m.group(1)) for m in LINK_RE.finditer(text)]
        targets += [("link", m.group(1)) for m in REF_RE.finditer(text)]
        for kind, target in targets:
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            base = root if target.startswith("/") else p.parent
            resolved = (base / target.lstrip("/")).resolve()
            if root not in resolved.parents and resolved != root:
                missing.append((rel, kind, target + " (outside the root)"))
            elif not resolved.exists():
                missing.append((rel, kind, target))
        for m in PATH_RE.finditer(text):
            target = LINE_SUFFIX_RE.sub("", m.group(1))
            if PLACEHOLDER_RE.search(target) or target in NOT_SHIPPED:
                continue
            if not (root / target).exists():
                missing.append((rel, "path", target))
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
