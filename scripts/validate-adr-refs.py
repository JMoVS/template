#!/usr/bin/env python3
"""ADR citation check: ADR text never cites issue or pull-request numbers, forge URLs, or work-queue IDs.

An ADR cites only durable in-repository records (see docs/adr/README.md, section Citations).
Usage: python3 scripts/validate-adr-refs.py --root <checkout top level> [--cutoff REV]

Scanned: files under docs/adr/ (recursive) named NNNN-*.md or NNNN-*.markdown (four digits, suffix
case-insensitive), except docs/adr/impl/ (implementation records may cite issues). README.md and other
non-numbered files are not scanned.

Flagged tokens: #N, issue(s) N, PR(s) N, pull request N, GH-N, /issues/N, /pull/N, /pulls/N, !N
(merge request). `&#N;` HTML entities are not flagged.

Legacy lines: with a cutoff (--cutoff REV, else the first line of docs/adr/.adr-refs-cutoff), a line whose
`git blame` commit is the cutoff or one of its ancestors is legacy and ignored until edited. Without a
cutoff every line is checked. Uncommitted and untracked lines are never legacy.

Exception: a same-line `<!-- adr-refs: allow TOKEN[ TOKEN...]: REASON -->` naming each excused token.
Use it only for a reference to something outside this repository, or a false positive.

Exit 0: pass. Exit 2: findings or any failure (unresolvable cutoff, git failure, blame/file line-count
mismatch, non-UTF-8 or NUL byte, symlinked ADR, outside a git work tree, missing docs/adr/): never a pass.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


class ValidationFailure(Exception):
    pass


ADR_DIR = "docs/adr"
RECORD_PREFIX = ADR_DIR + "/impl/"  # implementation records: exempt
CUTOFF_FILE = ADR_DIR + "/.adr-refs-cutoff"
ADR_NAME_RE = re.compile(r"^\d{4}-.*\.(md|markdown)$", re.IGNORECASE)
GIT_TIMEOUT_SECONDS = 120
# --no-ignore-revs-file: a repo-configured ignore-revs file would otherwise hide edits.
BLAME_ARGS = ("blame", "--porcelain", "--no-textconv", "--no-ignore-revs-file", "--diff-algorithm=myers")
BLAME_HEADER_RE = re.compile(rb"([0-9a-f]{40}) (\d+) (\d+)(?: \d+)?")
FLAG_PATTERNS = (
    re.compile(r"\bGH-\d+\b", re.IGNORECASE),
    re.compile(r"(?<!&)#(\d+)\b"),
    re.compile(r"\b(?:issues?|pull(?:[\s-]request)?|prs?)[\s-]+\d+\b", re.IGNORECASE),
    re.compile(r"/(?:issues|pulls|pull)/\d+\b"),
    re.compile(r"(?<![^\s(])!\d+\b"),
)
MARKER_RE = re.compile(r"<!--\s*adr-refs\b(.*?)-->")
MARKER_BODY_RE = re.compile(r"\A\s*:\s*allow\b([^:]*):(.*)\Z", re.DOTALL)
ALLOW_FORM = "<!-- adr-refs: allow %s: REASON -->"


def finding_expected(token):
    return ('expected: a durable in-repo record (decision, requirement or evidence ID, commit ID, repository '
            'path) in place of "%s"; outside-repo reference or false positive only: same line carries "%s"'
            % (token, ALLOW_FORM % token))


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    try:
        p = subprocess.run(["git", "-C", os.fspath(root), "-c", "core.autocrlf=false", *args],
                           capture_output=True, env=env, timeout=GIT_TIMEOUT_SECONDS, check=False)
    except subprocess.TimeoutExpired as exc:
        raise ValidationFailure("git %s timed out; expected: git answering within %d s"
                                % (" ".join(args), GIT_TIMEOUT_SECONDS)) from exc
    except OSError as exc:
        raise ValidationFailure("cannot run git: %s; expected: a git executable on PATH" % exc) from exc
    if p.returncode != 0:
        raise ValidationFailure("git %s failed (exit %d): %s; expected: --root a readable git work tree "
                                "(full history when a cutoff is used) where this command succeeds"
                                % (" ".join(args), p.returncode, p.stderr.decode("utf-8", "replace").strip()))
    return p.stdout


def configured_cutoff(root, cli_value):
    """CLI value, else the first non-blank line of CUTOFF_FILE, else None (check every line)."""
    if cli_value is not None:
        return cli_value
    path = root / CUTOFF_FILE
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip():
            return line.strip()
    raise ValidationFailure("%s is empty; expected: one commit id, or delete the file" % CUTOFF_FILE)


def legacy_commits(root, cutoff):
    """The cutoff commit and all its ancestors; an unresolvable cutoff exits 2."""
    try:
        sha = git(root, "rev-parse", "--verify", "--end-of-options", cutoff + "^{commit}").strip()
    except ValidationFailure as exc:
        raise ValidationFailure("cutoff %s is not a commit in this repository (missing history or shallow "
                                "clone?): %s; expected: a full-history clone containing that commit, or a "
                                "valid --cutoff / %s" % (cutoff, exc, CUTOFF_FILE)) from exc
    return {s.decode("ascii") for s in git(root, "rev-list", "--end-of-options", sha.decode("ascii")).split()}


def tracked_paths(root):
    paths = set(git(root, "ls-files", "-z", "--cached", "--", ADR_DIR).split(b"\0"))
    paths |= set(git(root, "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", ADR_DIR).split(b"\0"))
    return paths


def blame_shas(root, rel, line_count):
    """[commit of line 1 .. N] from porcelain group headers (content lines start with a tab)."""
    out = git(root, *BLAME_ARGS, "--", rel)
    by_line = {}
    for raw in out.split(b"\n"):
        m = BLAME_HEADER_RE.fullmatch(raw)
        if m is not None:
            by_line[int(m.group(3))] = m.group(1).decode("ascii")
    if set(by_line) != set(range(1, line_count + 1)):
        raise ValidationFailure("%s: blame maps %d line(s), the file has %d; expected: blame mapping exactly "
                                "lines 1..%d (rerun if the file changed during the run)"
                                % (rel, len(by_line), line_count, line_count))
    return [by_line[n] for n in range(1, line_count + 1)]


def read_lines(path, rel):
    data = path.read_bytes()
    if b"\0" in data:
        raise ValidationFailure("%s carries a NUL byte; expected: a text file with no NUL byte" % rel)
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValidationFailure("%s is not valid UTF-8: %s; expected: strict UTF-8 text" % (rel, exc)) from exc
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    return lines


def find_flags(text):
    """[(start, end, matched_text)] sorted, de-duplicated by exact span."""
    spans = {}
    for pattern in FLAG_PATTERNS:
        for m in pattern.finditer(text):
            spans[(m.start(), m.end())] = m.group(0)
    return [(s, e, spans[(s, e)]) for s, e in sorted(spans)]


def parse_markers(where, line):
    """(line with markers blanked, tokens in marker reasons, listed tokens, errors); every marker checked."""
    listed, reason_hits, errors, blanked = set(), [], [], line
    for m in MARKER_RE.finditer(line):
        blanked = blanked[:m.start()] + " " * (m.end() - m.start()) + blanked[m.end():]
        body = MARKER_BODY_RE.match(m.group(1))
        if body is None:
            errors.append("%s: malformed marker; expected: %s" % (where, ALLOW_FORM % "TOKEN"))
            continue
        token_text, reason = body.group(1), body.group(2)
        tokens = find_flags(token_text)
        if not tokens:
            errors.append("%s: marker lists no token; expected: each excused token before the closing colon: %s"
                          % (where, ALLOW_FORM % "#1234"))
        masked = token_text
        for s, e, _t in tokens:
            masked = masked[:s] + re.sub(r"[\s,]", "x", masked[s:e]) + masked[e:]
        for w in re.finditer(r"[^\s,]+", masked):
            word = token_text[w.start():w.end()]
            keys = [t for s, e, t in tokens if w.start() <= s and e <= w.end()]
            if keys == [word]:
                continue
            if keys:
                errors.append("%s: marker token list carries `%s`; expected: key %s"
                              % (where, word, " ".join("`%s`" % k for k in keys)))
            else:
                errors.append("%s: marker token list carries `%s`, which is not a citation token; expected: "
                              "each token in the form a finding prints (e.g. `#1234`)" % (where, word))
        if not reason.strip():
            errors.append("%s: marker needs a reason; expected: non-empty text after the closing colon: %s"
                          % (where, ALLOW_FORM % "TOKEN"))
        listed.update(t for _s, _e, t in tokens)
        reason_hits.extend(t for _s, _e, t in find_flags(reason))
    return blanked, reason_hits, listed, errors


def scan_file(rel, lines, legacy_flags):
    """(findings, allowed count, marker errors); legacy_flags[i] is True when line i+1 is legacy."""
    findings, allowed, marker_errors = [], 0, []
    for lineno, line in enumerate(lines, 1):
        where = "%s:%d" % (rel, lineno)
        blanked, reason_hits, listed, errors = parse_markers(where, line)
        marker_errors.extend(errors)
        body_hits = [t for _s, _e, t in find_flags(blanked)]
        for token in sorted(listed - set(body_hits)):
            marker_errors.append("%s: marker lists %s, which this line does not carry; expected: only tokens "
                                 "the line carries outside the marker" % (where, token))
        if legacy_flags[lineno - 1]:
            continue
        for token in body_hits + reason_hits:
            if token in listed:
                allowed += 1
            else:
                findings.append("%s: %s; %s" % (where, token, finding_expected(token)))
    return findings, allowed, marker_errors


def adr_files(root, adr_dir):
    return sorted(f for f in adr_dir.rglob("*")
                  if ADR_NAME_RE.match(f.name) and (f.is_symlink() or f.is_file())
                  and not f.relative_to(root).as_posix().startswith(RECORD_PREFIX))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Fail when an ADR cites issue/PR numbers, forge URLs or work-queue IDs.")
    ap.add_argument("--root", required=True, help="checkout top level")
    ap.add_argument("--cutoff", default=None,
                    help="commit id: lines blamed to it or its ancestors are legacy (default: %s, else none)"
                    % CUTOFF_FILE)
    ns = ap.parse_args(sys.argv[1:] if argv is None else argv)
    root = Path(ns.root).expanduser().resolve()
    top = git(root, "rev-parse", "--show-toplevel").decode("utf-8", "surrogateescape").rstrip("\n")
    if Path(top).resolve() != root:
        raise ValidationFailure("--root must be the checkout top level (%s); expected: --root %s" % (top, top))
    adr_dir = root / ADR_DIR
    if not adr_dir.is_dir():
        raise ValidationFailure("missing required directory: %s; expected: the directory %s under --root"
                                % (ADR_DIR, ADR_DIR))
    cutoff = configured_cutoff(root, ns.cutoff)
    legacy = legacy_commits(root, cutoff) if cutoff is not None else set()
    files = adr_files(root, adr_dir)
    tracked = tracked_paths(root) if files else set()

    findings, marker_findings, allowed_total, new_lines = [], [], 0, 0
    for path in files:
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            raise ValidationFailure("%s is a symlink; an ADR must be a regular file; expected: %s as a regular "
                                    "file, not a link" % (rel, rel))
        lines = read_lines(path, rel)
        if os.fsencode(rel) in tracked:
            legacy_flags = [sha in legacy for sha in blame_shas(root, rel, len(lines))]
        else:
            legacy_flags = [False] * len(lines)
        new_lines += legacy_flags.count(False)
        file_findings, allowed, marker_errors = scan_file(rel, lines, legacy_flags)
        findings.extend(file_findings)
        allowed_total += allowed
        marker_findings.extend(marker_errors)

    failures = findings + marker_findings
    summary = ("validate-adr-refs: adrs=%d flagged=%d allowed=%d newLines=%d cutoff=%s"
               % (len(files), len(findings), allowed_total, new_lines, cutoff or "none"))
    if failures:
        print(summary, file=sys.stderr)
        for f in failures:
            print("  - %s" % f, file=sys.stderr)
        return 2
    print(summary)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValidationFailure, OSError) as exc:
        print("validate-adr-refs FAILED: %s" % exc, file=sys.stderr)
        sys.exit(2)
