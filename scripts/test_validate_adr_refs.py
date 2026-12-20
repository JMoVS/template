#!/usr/bin/env python3
"""Regression tests for validate-adr-refs.py against throwaway git repositories.

Fixture: a repo whose first commit (the cutoff) holds docs/adr/0000-legacy.md. With the cutoff, lines
committed at or before it are legacy; every later line (committed, staged, uncommitted, untracked) is
checked. Each test names the fault (mutation of the validator) that must make it fail.

Run from the checkout root:  python3 -m unittest scripts/test_validate_adr_refs.py -v
Run against a mutant:        python3 scripts/test_validate_adr_refs.py --validator /path/to/mutant.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_VALIDATOR = SCRIPT_DIR / "validate-adr-refs.py"
VALIDATOR = DEFAULT_VALIDATOR
LEGACY_NAME = "0000-legacy.md"
LEGACY_TEXT = "# ADR\n\nLegacy line citing GH-8 and #50.\n"
DEFAULT = object()  # run_validator: use the fixture's own cutoff commit


def clean_env() -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
    return env


class Repo:
    """A throwaway git repository; first commit (self.cutoff) holds docs/adr/0000-legacy.md."""

    template: "Repo | None" = None

    def __init__(self, fresh: bool = False):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve() / "repo"
        self.adr_dir = self.root / "docs" / "adr"
        if not fresh:
            if Repo.template is None:
                Repo.template = Repo(fresh=True)
            shutil.copytree(Repo.template.root, self.root, symlinks=True)
            self.cutoff = Repo.template.cutoff
            return
        self.adr_dir.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "user.name", "Fixture")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", os.devnull)
        self.write(LEGACY_NAME, LEGACY_TEXT)
        self.cutoff = self.commit("cutoff")

    def close(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", os.fspath(self.root), *args], check=True,
                              capture_output=True, text=True, env=clean_env()).stdout

    def write(self, name: str, text: str, base: str = "docs/adr") -> None:
        path = self.root / base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, message: str = "change") -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD").strip()


class ValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repos: list[Repo] = []

    def tearDown(self) -> None:
        for repo in self.repos:
            repo.close()

    def repo(self) -> Repo:
        r = Repo()
        self.repos.append(r)
        return r

    def run_validator(self, repo: Repo, cutoff=DEFAULT, env=None, root=None):
        cmd = [sys.executable, os.fspath(VALIDATOR), "--root", os.fspath(root or repo.root)]
        if cutoff is DEFAULT:
            cutoff = repo.cutoff
        if cutoff is not None:
            cmd += ["--cutoff", cutoff]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False,
                              env=env if env is not None else clean_env())

    def assert_clean(self, result) -> None:
        self.assertEqual(result.returncode, 0, msg=(result.stdout, result.stderr))

    def assert_flags(self, result, text: str) -> None:
        self.assertEqual(result.returncode, 2, msg=(result.stdout, result.stderr))
        self.assertIn(text, result.stderr, msg=result.stderr)

    def assert_fails_with(self, result, text: str) -> None:
        self.assertEqual(result.returncode, 2, msg=(result.stdout, result.stderr))
        self.assertIn(text, result.stderr, msg=result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def committed(self, text: str, name: str = "0001-new.md", cutoff=DEFAULT):
        r = self.repo()
        r.write(name, text)
        r.commit()
        return self.run_validator(r, cutoff=cutoff)

    def flagcheck(self, text: str, token: str) -> None:
        self.assert_flags(self.committed(text), token)

    def cleancheck(self, text: str) -> None:
        self.assert_clean(self.committed(text))

    # ---- flagged shapes (post-cutoff lines). Fault for each: its FLAG_PATTERNS entry removed ----

    def test_flags_gh_n(self) -> None:
        self.flagcheck("# ADR\n\nSee GH-8 for background.\n", "GH-8")

    def test_flags_gh_n_case_insensitive(self) -> None:
        # Fault: the GH-N pattern loses re.IGNORECASE.
        self.flagcheck("# ADR\n\nSee gh-8 for background.\n", "gh-8")

    def test_flags_standalone_hash_digits(self) -> None:
        self.flagcheck("# ADR\n\nFixed in #148.\n", "#148")

    def test_flags_hash_digits_parens(self) -> None:
        self.flagcheck("# ADR\n\nMerged (#27).\n", "#27")

    def test_flags_line_start_hash_digits(self) -> None:
        self.flagcheck("# ADR\n\n#12 tracks the follow-up.\n", "#12")

    def test_flags_pr_no_space_hash(self) -> None:
        self.flagcheck("# ADR\n\nSee PR#150 for background.\n", "#150")

    def test_flags_owner_repo_hash(self) -> None:
        self.flagcheck("# ADR\n\nSee owner/repo#148 for background.\n", "#148")

    def test_flags_issue_word(self) -> None:
        self.flagcheck("# ADR\n\nSee issue 42 for background.\n", "issue 42")

    def test_flags_issues_word(self) -> None:
        self.flagcheck("# ADR\n\nSee issues 42 for background.\n", "issues 42")

    def test_flags_pr_word(self) -> None:
        self.flagcheck("# ADR\n\nSee PR 150 for background.\n", "PR 150")

    def test_flags_prs_word(self) -> None:
        self.flagcheck("# ADR\n\nSee PRs 150 for background.\n", "PRs 150")

    def test_flags_pr_hyphen_digits(self) -> None:
        self.flagcheck("# ADR\n\nSee PR-150 for background.\n", "PR-150")

    def test_flags_pull_request_word(self) -> None:
        self.flagcheck("# ADR\n\nSee pull request 150 for background.\n", "pull request 150")

    def test_flags_pull_request_hyphenated(self) -> None:
        self.flagcheck("# ADR\n\nSee pull-request 150 for background.\n", "pull-request 150")

    def test_flags_issues_url(self) -> None:
        self.flagcheck("# ADR\n\nSee https://forge.example/o/r/issues/148.\n", "/issues/148")

    def test_flags_pulls_url(self) -> None:
        self.flagcheck("# ADR\n\nSee https://forge.example/o/r/pulls/150.\n", "/pulls/150")

    def test_flags_pull_url(self) -> None:
        self.flagcheck("# ADR\n\nSee https://forge.example/o/r/pull/150.\n", "/pull/150")

    def test_flags_merge_request_bang(self) -> None:
        self.flagcheck("# ADR\n\nSee !123 for background.\n", "!123")

    def test_flags_merge_request_bang_start_and_paren(self) -> None:
        self.flagcheck("# ADR\n\n!123 tracks it.\n", "!123")
        self.flagcheck("# ADR\n\nMerged (!27).\n", "!27")

    def test_finding_names_path_line_token_and_expected_form(self) -> None:
        # Fault: finding drops file:line, the token, or the expected-form hint.
        result = self.committed("# ADR\n\nline three\nline four\nSee GH-8 here.\n")
        self.assert_flags(result, "docs/adr/0001-new.md:5: GH-8; expected: a durable in-repo record")
        self.assertIn('<!-- adr-refs: allow GH-8: REASON -->', result.stderr)

    # ---- never-flag shapes ----

    def test_never_flags_code_and_colour_hashes(self) -> None:
        # Fault: the `#N` pattern drops its \b (matches #1 of #1a2b3c) or loses the digit requirement.
        for text in ("```swift\n#if DEBUG\n#endif\n```", "Uses `#selector(foo)`.", "Colour #1a2b3c here.",
                     "Colour #fff here."):
            with self.subTest(text=text):
                self.cleancheck("# ADR\n\n" + text + "\n")

    def test_never_flags_html_entity(self) -> None:
        # Fault: the `(?<!&)` exclusion removed from the #N pattern.
        self.cleancheck("# ADR\n\nRenders as &#123; in the doc.\n")

    def test_never_flags_url_fragments(self) -> None:
        self.cleancheck("# ADR\n\nSee https://example.com/doc#L42 and https://example.com/d#section-3.\n")

    def test_never_flags_durable_records(self) -> None:
        # Fault: a pattern broad enough to match REQ-2, ADR-0059, commit ids, hex literals or list numbers.
        self.cleancheck("# ADR\n\nCites REQ-2, ADR-0059, 0x1234 and 1b2f9d0aa1b2c3d4e5f60718293a4b5c6d7e8f90.\n"
                        "\n1. First step.\n2. Second step.\n## 3. Foo\n")

    def test_never_flags_bang_mid_word(self) -> None:
        # Fault: the `!N` lookbehind removed (matches inside Bang!42).
        self.cleancheck("# ADR\n\nBang!42 is not a citation.\n")

    def test_never_flags_non_adr_path(self) -> None:
        # Fault: the scan root widened beyond docs/adr/.
        r = self.repo()
        (r.root / "notes.md").write_text("See issue #12.\n", encoding="utf-8")
        r.commit()
        self.assert_clean(self.run_validator(r))

    def test_source_project_tokens_are_not_flagged(self) -> None:
        # Fault: a work-queue pattern (WL-N / forgejo N) reintroduced; the template has no such token.
        self.cleancheck("# ADR\n\nSee WL-8 and forgejo 148.\n")

    # ---- legacy lines and cutoff ----

    def test_legacy_line_with_citation_passes(self) -> None:
        # Fault: cutoff ignored (legacy lines flagged).
        r = self.repo()
        r.write(LEGACY_NAME, LEGACY_TEXT + "\nA later line, no citation.\n")
        r.commit()
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertIn("newLines=2", result.stdout)

    def test_legacy_line_from_an_earlier_ancestor_passes(self) -> None:
        # Fault: legacy set is only the cutoff commit itself, not its ancestors.
        r = self.repo()
        r.write(LEGACY_NAME, LEGACY_TEXT + "Second.\n")
        cutoff = r.commit("new cutoff")
        r.write(LEGACY_NAME, LEGACY_TEXT + "Second.\nThird.\n")
        r.commit()
        result = self.run_validator(r, cutoff=cutoff)
        self.assert_clean(result)
        self.assertIn("newLines=1", result.stdout)

    def test_legacy_line_edited_after_cutoff_fails(self) -> None:
        # Fault: legacy decided per file instead of per line (blame ignored).
        r = self.repo()
        r.write(LEGACY_NAME, LEGACY_TEXT.replace("citing GH-8", "still citing GH-8"))
        r.commit()
        result = self.run_validator(r)
        self.assert_flags(result, "docs/adr/0000-legacy.md:3: GH-8")
        self.assertIn("docs/adr/0000-legacy.md:3: #50", result.stderr)
        self.assertIn("flagged=2", result.stderr)

    def test_new_line_after_cutoff_fails(self) -> None:
        r = self.repo()
        r.write(LEGACY_NAME, LEGACY_TEXT + "New line citing GH-9.\n")
        r.commit()
        result = self.run_validator(r)
        self.assert_flags(result, "docs/adr/0000-legacy.md:4: GH-9")
        self.assertIn("flagged=1", result.stderr)

    def test_legacy_line_below_inserted_lines_keeps_its_mapping(self) -> None:
        # Fault: blame lines mapped by position from the top rather than by blame group.
        r = self.repo()
        r.write(LEGACY_NAME, "Inserted one.\nInserted two.\n" + LEGACY_TEXT + "Now GH-9.\n")
        r.commit()
        result = self.run_validator(r)
        self.assert_flags(result, "docs/adr/0000-legacy.md:6: GH-9")
        self.assertIn("flagged=1", result.stderr)
        self.assertIn("newLines=3", result.stderr)

    def test_uncommitted_line_fails(self) -> None:
        r = self.repo()
        r.write(LEGACY_NAME, LEGACY_TEXT + "Uncommitted GH-9.\n")
        self.assert_flags(self.run_validator(r), "docs/adr/0000-legacy.md:4: GH-9")

    def test_untracked_new_adr_fails(self) -> None:
        # Fault: untracked files treated as legacy.
        r = self.repo()
        r.write("0001-new.md", "# ADR\n\nSee GH-9.\n")
        result = self.run_validator(r)
        self.assert_flags(result, "docs/adr/0001-new.md:3: GH-9")
        self.assertIn("newLines=3", result.stderr)

    def test_staged_new_adr_fails(self) -> None:
        r = self.repo()
        r.write("0001-new.md", "# ADR\n\nSee GH-9.\n")
        r.git("add", "docs/adr/0001-new.md")
        self.assert_flags(self.run_validator(r), "docs/adr/0001-new.md:3: GH-9")

    def test_committed_rename_keeps_legacy_lines_legacy(self) -> None:
        r = self.repo()
        r.git("mv", "docs/adr/" + LEGACY_NAME, "docs/adr/0009-renamed.md")
        r.commit("rename")
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertIn("newLines=0", result.stdout)

    def test_index_removed_adr_still_blames_against_head(self) -> None:
        # Fault: tracked set built from the index only (removed-from-index file treated as untracked).
        r = self.repo()
        r.git("rm", "-q", "--cached", "docs/adr/" + LEGACY_NAME)
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertIn("newLines=0", result.stdout)

    def test_same_token_twice_on_one_line_counts_two(self) -> None:
        result = self.committed("# ADR\n\nSee #50 and again #50.\n")
        self.assert_flags(result, "docs/adr/0001-new.md:3: #50")
        self.assertIn("flagged=2", result.stderr)

    def test_content_shaped_like_a_blame_header_is_not_a_header(self) -> None:
        # Fault: blame parse matches content lines (they start with a tab) as headers.
        r = self.repo()
        r.write(LEGACY_NAME, LEGACY_TEXT + "%s 1 99\n" % ("a" * 40))
        r.commit()
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertIn("newLines=1", result.stdout)

    def test_no_cutoff_checks_every_line(self) -> None:
        # Fault: absent cutoff treated as "everything legacy" (or a default cutoff invented).
        r = self.repo()
        result = self.run_validator(r, cutoff=None)
        self.assert_flags(result, "docs/adr/0000-legacy.md:3: GH-8")
        self.assertIn("docs/adr/0000-legacy.md:3: #50", result.stderr)
        self.assertIn("newLines=3", result.stderr)
        self.assertIn("cutoff=none", result.stderr)

    def test_cutoff_file_is_read(self) -> None:
        # Fault: docs/adr/.adr-refs-cutoff never read (legacy lines flagged).
        r = self.repo()
        r.write(".adr-refs-cutoff", r.cutoff + "\n")
        r.write(LEGACY_NAME, LEGACY_TEXT + "New GH-9.\n")
        r.commit()
        result = self.run_validator(r, cutoff=None)
        self.assert_flags(result, "docs/adr/0000-legacy.md:4: GH-9")
        self.assertIn("flagged=1", result.stderr)
        self.assertIn("cutoff=" + r.cutoff, result.stderr)

    def test_cli_cutoff_overrides_cutoff_file(self) -> None:
        # Fault: file wins over --cutoff. The file holds an unresolvable id; a valid CLI cutoff must pass.
        r = self.repo()
        r.write(".adr-refs-cutoff", "1" * 40 + "\n")
        r.commit()
        self.assert_clean(self.run_validator(r))

    def test_cutoff_file_unresolvable_fails_loud(self) -> None:
        # Fault: unresolvable configured cutoff silently falls back to checking everything or passing.
        r = self.repo()
        r.write(".adr-refs-cutoff", "1" * 40 + "\n")
        r.commit()
        self.assert_fails_with(self.run_validator(r, cutoff=None),
                               "cutoff 1111111111111111111111111111111111111111 is not a commit")

    def test_empty_cutoff_file_fails_loud(self) -> None:
        # Fault: an empty cutoff file is treated as no cutoff.
        r = self.repo()
        r.write(".adr-refs-cutoff", "\n")
        r.commit()
        self.assert_fails_with(self.run_validator(r, cutoff=None), ".adr-refs-cutoff is empty")

    def test_unresolvable_cli_cutoff_fails_loud(self) -> None:
        r = self.repo()
        self.assert_fails_with(self.run_validator(r, cutoff="1" * 40), "is not a commit")

    def test_unresolvable_cutoff_fails_even_with_zero_adrs(self) -> None:
        # Fault: cutoff resolved lazily, only when a file needs blame.
        r = self.repo()
        r.git("rm", "-q", "docs/adr/" + LEGACY_NAME)
        (r.adr_dir).mkdir(parents=True, exist_ok=True)
        self.assert_fails_with(self.run_validator(r, cutoff="1" * 40), "is not a commit")

    # ---- git handling ----

    def test_blame_failure_fails_loud(self) -> None:
        r = self.repo()
        r.write(LEGACY_NAME, LEGACY_TEXT + "More.\n")
        r.commit()
        blob = r.git("rev-parse", "%s:docs/adr/%s" % (r.cutoff, LEGACY_NAME)).strip()
        (r.root / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
        result = self.run_validator(r)
        self.assert_fails_with(result, "failed (exit")
        self.assertIn("validate-adr-refs FAILED: git blame --porcelain", result.stderr)

    def test_repo_textconv_is_not_applied(self) -> None:
        # Fault: --no-textconv dropped; a repo textconv filter changes the blamed text.
        r = self.repo()
        r.git("config", "diff.dup.textconv", "sed p")
        (r.root / ".gitattributes").write_text("*.md diff=dup\n", encoding="utf-8")
        r.commit()
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertIn("newLines=0", result.stdout)

    def test_blame_with_fewer_lines_than_the_file_fails_loud(self) -> None:
        # Fault: the blame/file line-count check dropped.
        r = self.repo()
        r.git("config", "filter.drop.clean", "sed 1d")
        (r.root / ".gitattributes").write_text("*.md filter=drop\n", encoding="utf-8")
        r.commit()
        self.assert_fails_with(self.run_validator(r), "blame maps 2 line(s), the file has 3")

    def test_blame_with_more_lines_than_the_file_fails_loud(self) -> None:
        # Fault: the line-count check compares only `<=`.
        r = self.repo()
        r.git("config", "filter.dup.clean", "sed p")
        (r.root / ".gitattributes").write_text("*.md filter=dup\n", encoding="utf-8")
        r.commit()
        self.assert_fails_with(self.run_validator(r), "blame maps 6 line(s), the file has 3")

    def test_repo_blame_ignore_revs_config_is_overridden(self) -> None:
        # Fault: --no-ignore-revs-file dropped.
        r = self.repo()
        r.write(LEGACY_NAME, LEGACY_TEXT.replace("#50.", "#50. Now GH-9."))
        post = r.commit()
        (r.root / "ignore-revs").write_text(post + "\n", encoding="utf-8")
        r.git("config", "blame.ignoreRevsFile", "ignore-revs")
        self.assert_flags(self.run_validator(r), "docs/adr/0000-legacy.md:3: GH-9")

    def test_inherited_git_environment_is_scrubbed(self) -> None:
        # Fault: GIT_* variables from the caller pass through to git.
        r = self.repo()
        r.write(LEGACY_NAME, LEGACY_TEXT + "New GH-9.\n")
        r.commit()
        other = self.repo()
        env = clean_env()
        env.update(GIT_DIR=os.fspath(other.root / ".git"), GIT_WORK_TREE=os.fspath(other.root))
        self.assert_flags(self.run_validator(r, env=env), "docs/adr/0000-legacy.md:4: GH-9")

    def test_symlinked_adr_fails_loud(self) -> None:
        # Fault: symlinked ADR followed or skipped.
        r = self.repo()
        (r.root / "notes").mkdir()
        (r.root / "notes" / "target.txt").write_text("one\n", encoding="utf-8")
        (r.adr_dir / "0001-link.md").symlink_to("../../notes/target.txt")
        r.commit()
        self.assert_fails_with(self.run_validator(r), "docs/adr/0001-link.md is a symlink")

    def test_dangling_symlinked_adr_fails_loud(self) -> None:
        r = self.repo()
        (r.adr_dir / "0001-link.md").symlink_to("../../notes/missing.txt")
        r.commit()
        self.assert_fails_with(self.run_validator(r), "docs/adr/0001-link.md is a symlink")

    def test_outside_git_work_tree_fails_loud(self) -> None:
        # Fault: a non-git root passes (or tracebacks).
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            (root / "docs" / "adr").mkdir(parents=True)
            cmd = [sys.executable, os.fspath(VALIDATOR), "--root", os.fspath(root)]
            env = clean_env()
            env["GIT_CEILING_DIRECTORIES"] = os.fspath(root.parent)
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env)
            self.assert_fails_with(result, "validate-adr-refs FAILED")

    def test_root_below_top_level_fails_loud(self) -> None:
        r = self.repo()
        (r.root / "nested" / "docs" / "adr").mkdir(parents=True)
        (r.root / "nested" / "docs" / "adr" / "0001-x.md").write_text("# ADR\n", encoding="utf-8")
        r.commit()
        self.assert_fails_with(self.run_validator(r, root=r.root / "nested"),
                               "--root must be the checkout top level")

    # ---- merge traversal ----

    MERGE_BASE_TEXT = "# ADR\n\nLine one.\n"

    def test_merged_side_branch_cite_before_cutoff_stays_legacy(self) -> None:
        # Fault: legacy = first-parent ancestors only (rev-list --first-parent).
        r = self.repo()
        r.write(LEGACY_NAME, self.MERGE_BASE_TEXT)
        r.commit("base")
        r.git("checkout", "-q", "-b", "side")
        r.write(LEGACY_NAME, self.MERGE_BASE_TEXT + "Side legacy cite #99.\n")
        r.commit("side cite")
        r.git("checkout", "-q", "main")
        r.write("0001-b.md", "# B\n")
        r.commit("main work")
        r.git("merge", "-q", "--no-edit", "side")
        cutoff = r.git("rev-parse", "HEAD").strip()
        r.write("0002-c.md", "# C\n")
        r.commit("after cutoff")
        result = self.run_validator(r, cutoff=cutoff)
        self.assert_clean(result)
        self.assertIn("newLines=1", result.stdout)

    # ---- the allow marker ----

    def marker_result(self, line: str):
        return self.committed("# ADR\n\n" + line + "\n")

    def assert_marker_error(self, line: str, message: str) -> None:
        result = self.marker_result(line)
        self.assertEqual(result.returncode, 2, msg=(result.stdout, result.stderr))
        self.assertIn("docs/adr/0001-new.md:3: " + message, result.stderr)

    def test_marker_with_token_and_reason_passes(self) -> None:
        # Fault: allow-marker ignored.
        result = self.marker_result("See !7 upstream. <!-- adr-refs: allow !7: upstream tracker -->")
        self.assert_clean(result)
        self.assertIn("allowed=1", result.stdout)

    def test_marker_lists_several_tokens(self) -> None:
        result = self.marker_result(
            "See !7, #9 and issue 42 upstream. <!-- adr-refs: allow !7, #9 issue 42: upstream tracker -->")
        self.assert_clean(result)
        self.assertIn("allowed=3", result.stdout)

    def test_marker_excuses_every_occurrence_of_a_listed_token(self) -> None:
        result = self.marker_result("See !7 and !7 again. <!-- adr-refs: allow !7: upstream tracker -->")
        self.assert_clean(result)
        self.assertIn("allowed=2", result.stdout)

    def test_marker_excuses_only_listed_tokens(self) -> None:
        # Fault: a marker excuses every token on the line.
        result = self.marker_result("See !7 and #9. <!-- adr-refs: allow !7: upstream tracker -->")
        self.assert_flags(result, "docs/adr/0001-new.md:3: #9")
        self.assertIn("allowed=1", result.stderr)

    def test_marker_reason_citation_is_flagged(self) -> None:
        # Fault: the marker's reason text is not scanned.
        result = self.marker_result("See !7. <!-- adr-refs: allow !7: upstream, tracked in #157 -->")
        self.assert_flags(result, "docs/adr/0001-new.md:3: #157")

    def test_marker_reason_repeating_a_listed_token_is_allowed(self) -> None:
        result = self.marker_result("See !7. <!-- adr-refs: allow !7: upstream !7 tracker -->")
        self.assert_clean(result)
        self.assertIn("allowed=2", result.stdout)

    def test_marker_without_reason_fails(self) -> None:
        # Fault: empty reason accepted.
        self.assert_marker_error("See !7 upstream. <!-- adr-refs: allow !7: -->", "marker needs a reason")

    def test_marker_blank_reason_fails(self) -> None:
        self.assert_marker_error("See !7 upstream. <!-- adr-refs: allow !7:   -->", "marker needs a reason")

    def test_marker_without_token_fails(self) -> None:
        self.assert_marker_error("See !7 upstream. <!-- adr-refs: allow: upstream tracker -->",
                                 "marker lists no token")

    def test_marker_stray_word_is_named(self) -> None:
        self.assert_marker_error("See !7 upstream. <!-- adr-refs: allow !7 upstream: tracker -->",
                                 "marker token list carries `upstream`, which is not a citation token")

    def test_marker_glued_prefix_names_the_key_form(self) -> None:
        self.assert_marker_error(
            "See apple/swift#1234 upstream. <!-- adr-refs: allow apple/swift#1234: upstream bug -->",
            "marker token list carries `apple/swift#1234`; expected: key `#1234`")

    def test_marker_listing_absent_token_fails(self) -> None:
        # Fault: a marker may list tokens the line does not carry.
        self.assert_marker_error("See !7 upstream. <!-- adr-refs: allow !7 #9: upstream tracker -->",
                                 "marker lists #9, which this line does not carry")

    def test_malformed_marker_fails(self) -> None:
        self.assert_marker_error("See !7 upstream. <!-- adr-refs: allowed !7: upstream tracker -->",
                                 "malformed marker")

    def test_second_marker_on_line_is_validated(self) -> None:
        self.assert_marker_error(
            "See !7 and #9. <!-- adr-refs: allow !7: upstream --> <!-- adr-refs: allow #9: -->",
            "marker needs a reason")

    def test_marker_on_different_line_does_not_cover(self) -> None:
        # Fault: a marker covers the whole file or neighbouring lines.
        result = self.committed("# ADR\n\nSee !7 for background.\n\nUpstream !7. <!-- adr-refs: allow !7: x -->\n")
        self.assert_flags(result, "docs/adr/0001-new.md:3: !7")

    def test_marker_on_line_above_does_not_cover(self) -> None:
        result = self.committed("# ADR\n\nUpstream !7. <!-- adr-refs: allow !7: above -->\nSee !7 again.\n")
        self.assert_flags(result, "docs/adr/0001-new.md:4: !7")
        self.assertIn("allowed=1", result.stderr)

    def test_expected_marker_form_clears_a_finding(self) -> None:
        # Fault: the printed allow form is one the validator itself rejects.
        import re
        bad = self.marker_result("See apple/swift#1234 upstream.")
        self.assertEqual(bad.returncode, 2, msg=bad.stderr)
        form = re.search(r'same line carries "(<!--.*?-->)"', bad.stderr).group(1)
        self.assertEqual(form, "<!-- adr-refs: allow #1234: REASON -->")
        self.assert_clean(self.marker_result("See apple/swift#1234 upstream. " + form.replace("REASON", "upstream bug")))

    # ---- which files are scanned ----

    def test_non_utf8_fails_loud(self) -> None:
        r = self.repo()
        (r.adr_dir / "0001-bad.md").write_bytes(b"# ADR\n\xff\xfe not valid utf-8\n")
        r.commit()
        self.assert_fails_with(self.run_validator(r), "docs/adr/0001-bad.md is not valid UTF-8")

    def test_nul_byte_fails_loud(self) -> None:
        r = self.repo()
        (r.adr_dir / "0001-nul.md").write_bytes(b"# ADR\n\x00 NUL\n")
        r.commit()
        self.assert_fails_with(self.run_validator(r), "docs/adr/0001-nul.md carries a NUL byte")

    def test_readme_is_not_scanned(self) -> None:
        # Fault: numbered-file filter dropped (every .md under docs/adr/ scanned).
        r = self.repo()
        r.write("README.md", "# ADRs\n\nNever write issue #12 or PR 3 here.\n")
        r.write("template.md", "# Template\n\nSee GH-1.\n")
        r.commit()
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertIn("adrs=1", result.stdout)

    def test_name_filter_requires_four_digits_and_hyphen(self) -> None:
        # Fault: filter loosened to `^\d+` or drops the hyphen.
        r = self.repo()
        for name in ("001-short.md", "00001-long.md", "0001.md", "0001x-name.md", "a0001-name.md"):
            r.write(name, "# ADR\n\nSee GH-1.\n")
        r.commit()
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertIn("adrs=1", result.stdout)

    def test_scans_adr_subdirectories(self) -> None:
        # Fault: recursion dropped (glob instead of rglob), or every subdirectory skipped.
        r = self.repo()
        r.write("sub/0002-x.md", "# ADR\n\nSee GH-8.\n")
        r.commit()
        result = self.run_validator(r)
        self.assert_flags(result, "docs/adr/sub/0002-x.md:3: GH-8")
        self.assertIn("adrs=2", result.stderr)

    def test_scans_markdown_suffixes_case_insensitive(self) -> None:
        # Fault: suffix match case-sensitive or `.markdown` dropped.
        for name in ("0002-a.markdown", "0002-a.MD", "0002-a.Markdown"):
            with self.subTest(name=name):
                self.assert_flags(self.committed("# ADR\n\nSee GH-8.\n", name=name),
                                  "docs/adr/%s:3: GH-8" % name)

    def test_ignores_non_markdown_files(self) -> None:
        r = self.repo()
        r.write("0002-notes.txt", "See GH-8.\n")
        r.commit()
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertIn("adrs=1", result.stdout)

    def test_cutoff_file_is_not_scanned_as_an_adr(self) -> None:
        r = self.repo()
        r.write(".adr-refs-cutoff", r.cutoff + "\n")
        r.commit()
        self.assertIn("adrs=1", self.run_validator(r).stdout)

    # ---- zero ADRs ----

    def test_zero_adrs_with_directory_present_passes(self) -> None:
        # Fault: zero ADR files treated as a failure (the source project's "refusing an empty pass").
        r = self.repo()
        r.git("rm", "-q", "docs/adr/" + LEGACY_NAME)
        r.write("README.md", "# ADRs\n")
        r.commit()
        result = self.run_validator(r, cutoff=None)
        self.assert_clean(result)
        self.assertIn("adrs=0", result.stdout)

    def test_missing_adr_directory_fails_loud(self) -> None:
        # Fault: missing docs/adr/ passes as "zero ADRs".
        r = self.repo()
        r.git("rm", "-q", "-r", "docs/adr")
        r.write("keep.txt", "x\n", base="docs")
        r.commit()
        self.assertFalse(r.adr_dir.exists())
        self.assert_fails_with(self.run_validator(r, cutoff=None), "missing required directory: docs/adr")

    # ---- implementation records ----

    RECORD_LINE = "# Implementation record\n\nOwed: #158 and PR 563 own the work.\n"

    def test_a_record_line_holding_an_issue_number_passes(self) -> None:
        # Fault: record-dir skip dropped (docs/adr/impl/ scanned and flagged).
        r = self.repo()
        r.write("impl/0001-x.md", self.RECORD_LINE)
        r.commit()
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertIn("adrs=1", result.stdout)

    def test_the_same_line_elsewhere_fails(self) -> None:
        # Fault: every subdirectory skipped (`other/`), or the skip is a prefix match without the
        # separator (`impl-old/`, a nested `sub/impl/`).
        for name in ("0001-x.md", "other/0001-x.md", "impl-old/0001-x.md", "sub/impl/0001-x.md"):
            with self.subTest(name=name):
                r = self.repo()
                r.write(name, self.RECORD_LINE)
                r.commit()
                result = self.run_validator(r)
                self.assert_flags(result, "docs/adr/%s:3: #158" % name)
                self.assertIn("docs/adr/%s:3: PR 563" % name, result.stderr)

    def test_an_adr_beside_a_record_is_still_scanned(self) -> None:
        # Fault: the record skip also skips the ADRs beside it.
        r = self.repo()
        r.write("impl/0001-x.md", self.RECORD_LINE)
        r.write("0001-x.md", "# ADR\n\nSee GH-8.\n")
        r.commit()
        result = self.run_validator(r)
        self.assert_flags(result, "docs/adr/0001-x.md:3: GH-8")
        self.assertNotIn("impl/0001-x.md", result.stderr)

    # ---- output shape ----

    def test_clean_run_reports_one_summary_line(self) -> None:
        r = self.repo()
        result = self.run_validator(r)
        self.assert_clean(result)
        self.assertEqual(result.stdout.strip(),
                         "validate-adr-refs: adrs=1 flagged=0 allowed=0 newLines=0 cutoff=" + r.cutoff)


def _consume_validator_argument(argv: list[str]) -> Path:
    if "--validator" not in argv:
        return DEFAULT_VALIDATOR
    index = argv.index("--validator")
    if index + 1 >= len(argv):
        raise SystemExit("--validator requires a path")
    value = Path(argv[index + 1]).expanduser().resolve()
    del argv[index:index + 2]
    return value


if __name__ == "__main__":
    VALIDATOR = _consume_validator_argument(sys.argv)
    unittest.main(verbosity=2)
