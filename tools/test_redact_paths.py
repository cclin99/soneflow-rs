"""BDD tests for tools/redact_paths.py (directory mode covers every file)."""

import contextlib
import io
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import redact_paths  # noqa: E402

# Built from parts so this file never matches the patterns it tests.
DRIVE_USER = "C:" + "\\" + "Us" + "ers" + "\\" + "someone"
REPO_PATH = "D:" + "\\" + "ISO532"


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = redact_paths.main(list(args))
    return code, out.getvalue(), err.getvalue()


class DirectoryModeBehavior(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, str):
            path.write_text(data, encoding="utf-8", newline="")
        else:
            path.write_bytes(data)
        return path

    def test_text_files_with_any_suffix_are_redacted(self):
        """Given text files whose suffixes were never listed, when a directory is redacted, then each one is."""
        names = ["arch/lcov.info", "probe.rs", "commands.jsonl", ".gitattributes", "DONE", "a.diff"]
        for name in names:
            self.write(name, f"SF:{REPO_PATH}\\iso532\\src\\lib.rs {DRIVE_USER}\\x\n")
        code, out, _ = run(str(self.root))
        self.assertEqual(code, 0)
        self.assertIn(f"{len(names)} file(s) changed", out)
        for name in names:
            text = (self.root / name).read_text(encoding="utf-8")
            self.assertEqual(text, "SF:<REPO>\\iso532\\src\\lib.rs <USER_HOME>\\x\n", name)

    def test_check_sees_paths_in_files_with_unlisted_suffixes(self):
        """Given a path left in lcov.info, when --check runs on the directory, then it is reported, not 'clean'."""
        self.write("report.md", "nothing here\n")
        self.write("arch/lcov.info", f"SF:{REPO_PATH}\\iso532\\src\\lib.rs\n")
        code, out, _ = run("--check", str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("lcov.info: 1 identifying path(s) remain", out)
        self.assertNotIn("clean", out)

    def test_binary_and_non_utf8_files_are_left_alone_and_reported(self):
        """Given a binary and a non-UTF-8 file, when redacting, then neither changes and both are listed as skipped."""
        binary = self.write("img.png", b"\x89PNG\r\n\x1a\n\x00\x00" + REPO_PATH.encode())
        latin1 = self.write("old.txt", ("caf\xe9 " + REPO_PATH).encode("latin-1"))
        before = (binary.read_bytes(), latin1.read_bytes())
        code, out, err = run(str(self.root))
        self.assertEqual(code, 0)
        self.assertEqual((binary.read_bytes(), latin1.read_bytes()), before)
        self.assertIn("img.png: not UTF-8, skipped (inspect manually)", err)
        self.assertIn("old.txt: not UTF-8, skipped (inspect manually)", err)
        self.assertIn("0 file(s) changed, 2 skipped (inspect manually)", out)

    def test_check_is_not_clean_while_files_are_skipped(self):
        """Given only a skipped file, when --check runs, then it does not print a bare 'clean'."""
        self.write("img.png", b"\x89PNG\x00\xff")
        code, out, _ = run("--check", str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("0 identifying path(s) remain; 1 file(s) skipped (inspect manually)", out)
        self.assertNotIn("\nclean", "\n" + out)

    def test_strict_fails_on_skipped_files(self):
        """Given a skipped file, when --strict is set, then the exit code is 2 (redaction and --check alike)."""
        self.write("img.png", b"\x89PNG\x00\xff")
        self.assertEqual(run("--strict", str(self.root))[0], 2)
        self.assertEqual(run("--check", "--strict", str(self.root))[0], 2)

    def test_clean_directory_prints_clean(self):
        """Given only redacted text, when --check runs, then it prints 'clean' and exits 0."""
        self.write("report.md", "<REPO>\\iso532\n")
        self.write("arch/lcov.info", "SF:<REPO>\\iso532\\src\\lib.rs\n")
        code, out, _ = run("--check", "--strict", str(self.root))
        self.assertEqual(code, 0)
        self.assertEqual(out.strip().splitlines()[-1], "clean")

    def test_build_and_vcs_directories_are_still_skipped(self):
        """Given target/ and .git/ inside the folder, when redacting, then files there are not touched."""
        inside = self.write("target/debug/x.d", f"{REPO_PATH}\\target\n")
        self.write(".git/config", f"{REPO_PATH}\n")
        code, out, _ = run(str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("0 file(s) changed", out)
        self.assertIn(REPO_PATH, inside.read_text(encoding="utf-8"))

    def test_text_with_nul_bytes_is_still_text(self):
        """Given a log cut off mid-write (NUL bytes, valid UTF-8), when redacting, then it is processed as text."""
        f = self.write("perf/killed.log", "run\x00\x00 " + REPO_PATH + "\\x\n")
        code, _, err = run(str(self.root))
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(f.read_text(encoding="utf-8"), "run\x00\x00 <REPO>\\x\n")

    def test_second_pass_changes_nothing(self):
        """Given a redacted folder, when the tool runs again, then no file changes."""
        self.write("probe.rs", f"// {DRIVE_USER}\\scratch\n")
        run(str(self.root))
        code, out, _ = run(str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("0 file(s) changed", out)

    def test_file_mode_is_unchanged(self):
        """Given a single file named on the command line, when redacting, then it is processed as before."""
        f = self.write("notes", f"{REPO_PATH}\\x\n")
        code, out, _ = run(str(f))
        self.assertEqual(code, 0)
        self.assertEqual(f.read_text(encoding="utf-8"), "<REPO>\\x\n")



class RuleCoverage(unittest.TestCase):
    """Spellings the 0.2.0 parking lot found uncovered (lowercase profile, renamed working copies)."""

    def assertRedacts(self, before, after):
        self.assertEqual(redact_paths.redact_text(before)[0], after, before)

    def test_lowercase_user_profile_is_redacted(self):
        """Given a profile path printed in lower case, when redacted, then it becomes <USER_HOME>."""
        users = "us" + "ers"
        self.assertRedacts("c:\\" + users + r"\someone\x", r"<USER_HOME>\x")
        self.assertRedacts("C:/" + users + "/someone/x", "<USER_HOME>/x")
        self.assertRedacts("/c/" + users + "/someone/x", "<USER_HOME>/x")
        self.assertRedacts("c:\\" + users + r"\someone\documents\codex\a", r"<AUDIT_HOME>\a")

    def test_current_working_copy_name_is_redacted(self):
        """Given the iso532-1 working copy in every separator spelling, when redacted, then it becomes <REPO>."""
        name = "iso" + "532-1"
        self.assertRedacts("D:\\" + name + r"\soneflow\src", r"<REPO>\soneflow\src")
        self.assertRedacts("d:/" + name + "/soneflow", "<REPO>/soneflow")
        self.assertRedacts("D:\\\\" + name + r"\x", r"<REPO>\x")
        self.assertRedacts("cd /d/" + name + " && ls", "cd <REPO> && ls")

    def test_renamed_working_copies_are_redacted(self):
        """Given a clone named after the old or the new GitHub repo, when redacted, then it becomes <REPO>."""
        for name in ("sone" + "flow-rs", "iso" + "532-1-rs"):
            self.assertRedacts("D:\\" + name + r"\x", r"<REPO>\x")
            self.assertRedacts("/d/" + name + "/x", "<REPO>/x")

    def test_urls_and_bare_names_are_left_alone(self):
        """Given repository names in URLs and prose, when redacted, then nothing changes."""
        for text in ("https://github.com/cclin99/soneflow-rs/actions/runs/1",
                     "the old repo iso532-1-rs is archived",
                     "soneflow-rs/src/lib.rs"):
            self.assertRedacts(text, text)

    def test_wsl_drive_mounts_are_redacted(self):
        """Given WSL spellings (/mnt/<drive>/...), when redacted, then they get the placeholders of /<drive>/..."""
        mnt = "/m" + "nt"
        users = "Us" + "ers"
        self.assertRedacts(mnt + "/c/" + users + "/someone/x", "<USER_HOME>/x")
        self.assertRedacts("cd " + mnt + "/d/iso" + "532-1/soneflow && ls", "cd <REPO>/soneflow && ls")
        self.assertRedacts(mnt + "/d/iso" + "532-rs-panel/x", "<PANEL_REPO>/x")

    def test_sibling_work_directories_are_redacted(self):
        """Given a drive-root directory whose name only starts with a repository name, then it becomes <WORK_DIR>."""
        archive = "ISO" + "532-research-archive"
        audit = "sone" + "flow-astra-0.2.1"
        self.assertRedacts("D:\\" + archive + r"\x", r"<WORK_DIR>\x")
        self.assertRedacts("D:\\\\" + archive + r"\\x", r"<WORK_DIR>\\x")
        self.assertRedacts("d:/" + audit + "/repo/docs", "<WORK_DIR>/repo/docs")
        self.assertRedacts("ls /d/" + archive + "/x", "ls <WORK_DIR>/x")
        self.assertRedacts("/m" + "nt/d/" + audit + "/repo", "<WORK_DIR>/repo")
        self.assertRedacts('"D:\\' + audit + '"', '"<WORK_DIR>"')

    def test_working_copy_subdirectories_keep_their_names(self):
        """Given crate directories inside the working copy, when redacted, then only the working copy prefix changes."""
        name = "iso" + "532-1"
        self.assertRedacts("D:\\" + name + r"\soneflow-ffi\include", r"<REPO>\soneflow-ffi\include")
        self.assertRedacts("/d/" + name + "/soneflow-py/tests", "<REPO>/soneflow-py/tests")

    def test_relative_paths_and_hosts_are_left_alone(self):
        """Given crate-relative paths, diff prefixes and host names, when redacted, then nothing changes."""
        for text in ("soneflow-ffi/include/soneflow.h",
                     "--- a/soneflow/src/lib.rs",
                     "+++ b/soneflow-ffi/src/lib.rs",
                     "https://soneflow.example/x",
                     "scheme:/soneflow/x",
                     "/home/runner/work/soneflow-rs/soneflow-rs/soneflow",
                     "/m" + "nt/data/soneflow"):
            self.assertRedacts(text, text)


class EncodingAndSkippedCoverage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def assertUtf16RoundTrip(self, encoding, bom):
        path = self.root / "encoded.log"
        original = "start\r\n" + DRIVE_USER + "\\file\r\n"
        before = bom + original.encode(encoding)
        path.write_bytes(before)
        code, out, err = run("--check", "--strict", str(path))
        self.assertEqual(code, 1)
        self.assertIn("encoded.log: 1 identifying path(s) remain", out)
        self.assertEqual(err, "")
        self.assertEqual(path.read_bytes(), before)
        code, out, err = run(str(path))
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("1 file(s) changed", out)
        expected = "start\r\n<USER_HOME>\\file\r\n"
        self.assertEqual(path.read_bytes(), bom + expected.encode(encoding))
        self.assertEqual(run("--check", "--strict", str(path)), (0, "clean\n", ""))
        self.assertIn("0 file(s) changed", run(str(path))[1])

    def test_utf16_le_without_bom(self):
        self.assertUtf16RoundTrip("utf-16-le", b"")

    def test_utf16_be_without_bom(self):
        self.assertUtf16RoundTrip("utf-16-be", b"")

    def test_utf16_le_with_bom(self):
        self.assertUtf16RoundTrip("utf-16-le", b"\xff\xfe")

    def test_utf16_be_with_bom(self):
        self.assertUtf16RoundTrip("utf-16-be", b"\xfe\xff")

    def test_sparse_nul_utf8_keeps_encoding(self):
        # Regression protection, intentionally green at the baseline (fix1).
        for suffix in ("", "!"):
            with self.subTest(suffix=suffix):
                path = self.root / "interrupted.log"
                path.write_bytes(("run\x00\x00 " + REPO_PATH + "\\x\n" + suffix).encode("utf-8"))
                self.assertEqual(run(str(path))[0::2], (0, ""))
                self.assertEqual(path.read_bytes(), ("run\x00\x00 <REPO>\\x\n" + suffix).encode("utf-8"))

    def test_utf8_bom_is_preserved(self):
        path = self.root / "utf8.log"
        path.write_bytes(b"\xef\xbb\xbf" + DRIVE_USER.encode())
        self.assertEqual(run(str(path))[0], 0)
        self.assertEqual(path.read_bytes(), b"\xef\xbb\xbf<USER_HOME>")

    def test_skipped_directories_are_reported_and_strict_fails(self):
        for directory in sorted(redact_paths.SKIP_DIRS):
            path = self.root / directory / "nested" / "evidence.log"
            path.parent.mkdir(parents=True)
            path.write_text(DRIVE_USER, encoding="utf-8")
        code, out, err = run("--check", "--strict", str(self.root))
        self.assertEqual(code, 2)
        self.assertIn(str(len(redact_paths.SKIP_DIRS)) + " file(s) skipped", out)
        for directory in redact_paths.SKIP_DIRS:
            path = self.root / directory / "nested" / "evidence.log"
            self.assertIn(str(path), err)
            self.assertIn("SKIP_DIRS", err)
            self.assertEqual(path.read_text(encoding="utf-8"), DRIVE_USER)
        self.assertEqual(run("--strict", str(self.root))[0], 2)

    def test_skipped_directory_as_input_is_reported(self):
        path = self.root / "target" / "evidence.log"
        path.parent.mkdir()
        path.write_text("nothing identifying", encoding="utf-8")
        self.assertEqual(run("--check", "--strict", str(path.parent))[0], 2)

    def test_remaining_paths_take_priority_over_skips(self):
        path = self.root / "target" / "evidence.log"
        path.parent.mkdir()
        path.write_text(DRIVE_USER, encoding="utf-8")
        (self.root / "visible.log").write_text(DRIVE_USER, encoding="utf-8")
        code, out, err = run("--check", "--strict", str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("1 file(s) skipped", out)
        self.assertIn(str(path), err)

    def test_undecodable_files_are_skipped(self):
        for index, data in enumerate((b"\xff\xfe\x00", b"\xfe\xff\x00", b"\xa4\xa4\xa4\xe5")):
            path = self.root / str(index)
            path.write_bytes(data)
            code, out, err = run("--check", "--strict", str(path))
            self.assertEqual(code, 2)
            self.assertIn("skipped", err)
            self.assertIn(str(path), err)
            self.assertEqual(path.read_bytes(), data)


class ExtendedRuleCoverage(unittest.TestCase):
    def assertRedacts(self, before, after):
        actual, count = redact_paths.redact_text(before)
        self.assertEqual(actual, after)
        self.assertEqual(count, int(before != after))
        self.assertEqual(redact_paths.redact_text(actual), (after, 0))

    def test_quadruple_backslash_separators(self):
        sep = "\\" * 4
        self.assertRedacts("C:" + sep + "Us" + "ers" + sep + "someone" + sep + "x", "<USER_HOME>" + sep + "x")
        self.assertRedacts("D:" + sep + "sone" + "flow-rs" + sep + "x", "<REPO>" + sep + "x")

    def test_unc_share(self):
        for width in (1, 2, 4):
            sep = "\\" * width
            self.assertRedacts(sep * 2 + "workstation" + sep + "private share" + sep + "x", "<UNC_SHARE>" + sep + "x")

    def test_driveless_windows_home(self):
        for width in (1, 2, 4):
            sep = "\\" * width
            self.assertRedacts("HOMEPATH=" + sep + "Us" + "ers" + sep + "someone" + sep + "x", "HOMEPATH=<USER_HOME>" + sep + "x")

    def test_encoded_file_url(self):
        for colon in ("%3A", "%3a"):
            self.assertRedacts("file:///C" + colon + "/Us" + "ers/someone/x", "file:///<USER_HOME>/x")

    def test_spaced_name_with_separator(self):
        self.assertRedacts("C:/Us" + "ers/Alice Smith/x", "<USER_HOME>/x")
        self.assertRedacts('"C:\\Us' + 'ers\\Alice Smith\\x"', '"<USER_HOME>\\x"')

    def test_spaced_name_in_prose(self):
        before = "profile C:/Us" + "ers/Alice Smith was used\nnext line"
        self.assertRedacts(before, "profile <USER_HOME>\nnext line")

    def test_spaced_name_keeps_specific_placeholders(self):
        prefix = "C:/Us" + "ers/Alice Smith"
        self.assertRedacts(prefix + "/Documents/Codex/x", "<AUDIT_HOME>/x")
        self.assertRedacts(prefix + "/.cache/codex-runtimes/runtime/dependencies/python/python.exe", "<AUDIT_PYTHON>")

    def test_hyphen_encoded_home(self):
        self.assertRedacts("C--Us" + "ers-someone-project", "<USER_HOME>-project")
        self.assertRedacts("C--Us" + "ers-Alice Smith-project", "<USER_HOME>-project")

    def test_posix_homes(self):
        for parent in ("ho" + "me", "Us" + "ers"):
            self.assertRedacts("/" + parent + "/someone/x", "<USER_HOME>/x")
            self.assertRedacts("/" + parent + "/Alice Smith/x", "<USER_HOME>/x")

    def test_runner_is_exempt(self):
        for parent in ("ho" + "me", "Us" + "ers"):
            text = "/" + parent + "/runner/work/project"
            self.assertRedacts(text, text)
            self.assertRedacts("/" + parent + "/runner-other/x", "<USER_HOME>/x")

    def test_drive_letter_requires_word_boundary(self):
        for name in ("sone" + "flow-rs", "iso" + "532-panel", "Us" + "ers/someone"):
            text = "repo:/" + name
            self.assertRedacts(text, text)

    def test_urls_and_regex_escapes_are_preserved(self):
        for text in ("https://api.github.com/us" + "ers/someone",
                     "https://example.test/ho" + "me/someone",
                     "https://example.test/Us" + "ers/someone",
                     '{"pattern": "' + "\\" * 2 + "d+" + "\\" * 2 + 's*"}',
                     "Markdown `" + "\\" + "d`",
                     "repo:/sone" + "flow-rs"):
            with self.subTest(text=text):
                self.assertRedacts(text, text)
        # fix2 retracts the blanket URL exemption added in fix1.
        self.assertRedacts("https://example.test/C:/Us" + "ers/someone",
                           "https://example.test/<USER_HOME>")

    def test_device_prefix_is_not_unc(self):
        for width in (1, 2, 4):
            sep = "\\" * width
            prefix = sep * 2 + "?" + sep
            self.assertRedacts(prefix + "D:" + sep + "ISO" + "532" + sep + "x", prefix + "<REPO>" + sep + "x")


class UrlPathRegressionCoverage(unittest.TestCase):
    def assertHomeRedacted(self, text, expected):
        actual, count = redact_paths.redact_text(text)
        self.assertNotIn("someone", actual)
        self.assertIn("<USER_HOME>", actual)
        self.assertEqual(actual, expected)
        self.assertEqual(count, 1)
        self.assertEqual(redact_paths.redact_text(actual), (expected, 0))

    def test_csv_path_after_url(self):
        self.assertHomeRedacted("https://github.com/x/y," + DRIVE_USER + r"\a.txt",
                                "https://github.com/x/y,<USER_HOME>" + r"\a.txt")

    def test_path_after_markdown_link(self):
        self.assertHomeRedacted("[x](https://github.com/x)" + DRIVE_USER + r"\a",
                                "[x](https://github.com/x)<USER_HOME>" + r"\a")

    def test_semicolon_path_after_url(self):
        self.assertHomeRedacted("url=https://h/x;path=" + DRIVE_USER + r"\a",
                                "url=https://h/x;path=<USER_HOME>" + r"\a")

    def test_drive_path_inside_localhost_url(self):
        self.assertHomeRedacted("http://localhost:8000/" + DRIVE_USER.replace("\\", "/") + "/x",
                                "http://localhost:8000/<USER_HOME>/x")

    def test_drive_path_inside_https_url(self):
        self.assertHomeRedacted("https://example.test/" + DRIVE_USER.replace("\\", "/") + "/x",
                                "https://example.test/<USER_HOME>/x")

    def test_legacy_redaction_corpus_keeps_identifiers_removed(self):
        # Explicit expectations for representative inputs redacted by ec65778;
        # no historical implementation is imported or executed.
        users = "Us" + "ers"
        name = "iso" + "532-1"
        cases = [
            ("https://github.com/x/y," + DRIVE_USER + r"\a.txt",
             "https://github.com/x/y,<USER_HOME>" + r"\a.txt"),
            ("[x](https://github.com/x)" + DRIVE_USER + r"\a",
             "[x](https://github.com/x)<USER_HOME>" + r"\a"),
            ("url=https://h/x;path=" + DRIVE_USER + r"\a",
             "url=https://h/x;path=<USER_HOME>" + r"\a"),
            ("http://localhost:8000/" + DRIVE_USER.replace("\\", "/") + "/x",
             "http://localhost:8000/<USER_HOME>/x"),
            ("https://example.test/" + DRIVE_USER.replace("\\", "/") + "/x",
             "https://example.test/<USER_HOME>/x"),
            (DRIVE_USER + r"\x", r"<USER_HOME>\x"),
            (REPO_PATH + r"\x", r"<REPO>\x"),
            ("/d/" + name + "/x", "<REPO>/x"),
            ("SF:" + REPO_PATH + r"\iso532\src\lib.rs " + DRIVE_USER + "\\x\n",
             "SF:<REPO>" + r"\iso532\src\lib.rs <USER_HOME>" + "\\x\n"),
            ("run\x00\x00 " + REPO_PATH + "\\x\n", "run\x00\x00 <REPO>\\x\n"),
            ("c:/" + users.lower() + "/someone/x", "<USER_HOME>/x"),
            ("/c/" + users + "/someone/x", "<USER_HOME>/x"),
            ("/m" + "nt/c/" + users + "/someone/x", "<USER_HOME>/x"),
            (DRIVE_USER + r"\documents\codex\a", r"<AUDIT_HOME>\a"),
            (DRIVE_USER + r"\.cache\codex-runtimes\runtime\dependencies\python\python.exe",
             "<AUDIT_PYTHON>"),
            ("D:" + "\\" * 2 + name + r"\soneflow\src", r"<REPO>\soneflow\src"),
            ("cd /m" + "nt/d/" + name + "/soneflow && ls", "cd <REPO>/soneflow && ls"),
            ("/m" + "nt/d/iso" + "532-rs-panel/x", "<PANEL_REPO>/x"),
            ("D:\\sone" + "flow-rs/x", "<REPO>/x"),
            ("/d/iso" + "532-1-rs/x", "<REPO>/x"),
            ("D:\\ISO" + "532-research-archive/x", "<WORK_DIR>/x"),
            ("d:/sone" + "flow-astra-0.2.1/repo", "<WORK_DIR>/repo"),
            ("D:\\" + name + r"\soneflow-ffi\include", r"<REPO>\soneflow-ffi\include"),
            ("/d/" + name + "/soneflow-py/tests", "<REPO>/soneflow-py/tests"),
        ]
        for before, expected in cases:
            with self.subTest(text=before):
                actual, count = redact_paths.redact_text(before)
                self.assertNotIn("someone", actual)
                self.assertNotIn(REPO_PATH, actual)
                self.assertNotIn("/d/" + name, actual)
                self.assertEqual(actual, expected)
                self.assertGreater(count, 0)
                self.assertEqual(redact_paths.redact_text(actual), (expected, 0))


class PlaceholderBoundaryCoverage(unittest.TestCase):
    def placeholder_cases(self):
        for placeholder in ("<REPO>", "<WORK_DIR>", "<USER_HOME>",
                            "<AUDIT_HOME>", "<PANEL_REPO>", "<UNC_SHARE>"):
            for separator in ("\\", "/"):
                for width in (1, 2, 4):
                    sep = separator * width
                    for parts in (("repo", "soneflow", "src", "core", "mod.rs"),
                                  ("Us" + "ers", "someone", "x"),
                                  ("ho" + "me", "someone", "x")):
                        yield placeholder + sep + sep.join(parts)

    def test_placeholder_suffixes_are_unchanged(self):
        for text in self.placeholder_cases():
            with self.subTest(text=text):
                self.assertEqual(redact_paths.redact_text(text), (text, 0))

    def test_check_accepts_placeholder_suffixes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "placeholders.log"
            text = "\n".join(self.placeholder_cases()) + "\n"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(run("--check", "--strict", str(path)), (0, "clean\n", ""))
            self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_path_components_do_not_start_rooted_paths(self):
        for prefix in ("relative", "nested.", "nested-", "folder/", "folder\\"):
            for width in (1, 2, 4):
                sep = "\\" * width
                for tail in (sep + "host" + sep + "share" + sep + "x",
                             sep + "Us" + "ers" + sep + "someone" + sep + "x",
                             "/ho" + "me/someone/x", "/Us" + "ers/someone/x"):
                    text = prefix + tail
                    with self.subTest(text=text):
                        self.assertEqual(redact_paths.redact_text(text), (text, 0))

    def test_real_unc_prefixes_still_redact(self):
        for prefix in ("", " ", '"', "'", "="):
            for width in (1, 2, 4):
                sep = "\\" * width
                text = prefix + sep * 2 + "workstation" + sep + "share" + sep + "x"
                with self.subTest(text=text):
                    self.assertEqual(redact_paths.redact_text(text),
                                     (prefix + "<UNC_SHARE>" + sep + "x", 1))

    def test_placeholder_does_not_exempt_other_paths_on_same_line(self):
        text = "<REPO>" + "\\" * 2 + "repo" + "\\" * 2 + "src"
        for path, expected in ((DRIVE_USER + "\\x", "<USER_HOME>\\x"),
                               ("\\" * 2 + "host\\share\\x", "<UNC_SHARE>\\x"),
                               ("/ho" + "me/someone/x", "<USER_HOME>/x")):
            with self.subTest(path=path):
                self.assertEqual(redact_paths.redact_text(text + " path=" + path),
                                 (text + " path=" + expected, 1))

    def test_all_existing_redacted_inputs_are_idempotent(self):
        # Capture every actual input from the existing tests, including main()
        # calls, generated ExtendedRuleCoverage cases and the entire URL corpus.
        # Run their unchanged assertions too; do not maintain a partial copy.
        original = redact_paths.redact_text
        changed = []

        def capture(text):
            result = original(text)
            if result[1]:
                changed.append((text, result[0]))
            return result

        suite = unittest.TestSuite(
            unittest.defaultTestLoader.loadTestsFromTestCase(cls)
            for cls in (DirectoryModeBehavior, RuleCoverage, EncodingAndSkippedCoverage,
                        ExtendedRuleCoverage, UrlPathRegressionCoverage))
        result = unittest.TestResult()
        with patch.object(redact_paths, "redact_text", side_effect=capture):
            suite.run(result)
        self.assertTrue(result.wasSuccessful(), result.failures + result.errors)
        self.assertTrue(changed)
        for before, first in changed:
            with self.subTest(text=before):
                self.assertEqual(original(first), (first, 0))

    def test_long_escaped_path_is_idempotent(self):
        for width in (1, 2, 4):
            sep = "\\" * width
            for root in ("D:" + sep + "sone" + "flow-audit",
                         "C:" + sep + "Us" + "ers" + sep + "someone"):
                text = root + sep + sep.join(("repo", "soneflow", "src", "core", "mod.rs"))
                with self.subTest(text=text):
                    first, count = redact_paths.redact_text(text)
                    self.assertGreater(count, 0)
                    self.assertEqual(redact_paths.redact_text(first), (first, 0))


class EscapeShapeCoverage(unittest.TestCase):
    def brief_cases(self):
        for width in (1, 2):
            sep = "\\" * width
            yield '"b\'/* soneflow C ABI v1 ' + sep + "xe2" + sep + "x80" + sep + "x94 batch'\""
            yield '"a' + sep + "n" + sep + 'tb"'
            yield '"line' + sep + "r" + sep + 'nnext"'
            yield '"caf' + sep + "u00e9" + sep + 'u00e8"'
            yield '"' + sep + "x00" + sep + 'x01"'

    def test_brief_json_and_plain_escapes_are_unchanged(self):
        for text in self.brief_cases():
            with self.subTest(text=text):
                self.assertEqual(redact_paths.redact_text(text), (text, 0))

    def test_check_accepts_brief_escapes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "escapes.log"
            text = "\n".join(self.brief_cases()) + "\n"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(run("--check", "--strict", str(path)), (0, "clean\n", ""))
            self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_both_escape_shapes_are_preserved(self):
        hosts = (*"nrtbfvae0", "xe2", "xAF", "u00e9", "U0001F600")
        shares = (*"nrtbfvae0", '"', "'", "\\", "x80", "u00e8", "U0001F601")
        for width in (1, 2, 4):
            sep = "\\" * width
            for host in hosts:
                for share in shares:
                    text = sep * 2 + host + sep + share + "tail" + sep + "x"
                    with self.subTest(text=text):
                        self.assertEqual(redact_paths.redact_text(text), (text, 0))

    def test_one_sided_escape_and_ordinary_unc_still_redact(self):
        pairs = [(host, "data") for host in
                 (*"nrtbfvae0", "xe2", "u00e9", "U0001F600")]
        pairs += [("fileserver", share) for share in
                  (*"nrtbfvae0", "x80", "u00e8", "U0001F601")]
        pairs += [("workstation", "share")]
        for prefix in ("", " ", '"', "'", "="):
            for width in (1, 2, 4):
                sep = "\\" * width
                for host, share in pairs:
                    text = prefix + sep * 2 + host + sep + share + sep + "x"
                    with self.subTest(text=text):
                        expected = prefix + "<UNC_SHARE>" + sep + "x"
                        self.assertEqual(redact_paths.redact_text(text), (expected, 1))
                        self.assertEqual(redact_paths.redact_text(expected), (expected, 0))

    def test_escape_host_requires_full_match_and_exact_case(self):
        for host, share in (("xe2host", "x80"), ("nt", "n"), ("q", "n"),
                            ("xE", "x80"), ("xGG", "n"), ("X00", "n"),
                            ("u000", "n"), ("u00000", "n"), ("U0000", "n"),
                            ("U000000000", "n"), ("xe2", "X80"),
                            ("xe2", "x8"), ("xe2", "xGG"), ("xe2", "q")):
            sep = "\\"
            text = sep * 2 + host + sep + share + sep + "x"
            with self.subTest(text=text):
                self.assertEqual(redact_paths.redact_text(text), ("<UNC_SHARE>" + sep + "x", 1))

    def test_escape_exception_does_not_exempt_other_paths_on_same_line(self):
        escaped = "\\" * 2 + "xe2" + "\\" * 2 + "x80"
        path = "\\" * 2 + "xe2" + "\\" + "data" + "\\" + "x"
        text = escaped + " path=" + path
        self.assertEqual(redact_paths.redact_text(text),
                         (escaped + " path=<UNC_SHARE>\\x", 1))


class StrictConfigurationCoverage(unittest.TestCase):
    def test_ci_uses_strict(self):
        text = (TOOLS.parent / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("python tools/redact_paths.py --check --strict docs", text)

    def test_both_release_checklists_use_strict(self):
        for suffix in (".md", ".zh-TW.md"):
            text = (TOOLS.parent / "docs" / ("RELEASE-CHECKLIST" + suffix)).read_text(encoding="utf-8")
            self.assertIn("python tools/redact_paths.py --check --strict docs", text)


if __name__ == "__main__":
    unittest.main()
