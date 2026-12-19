"""Regression checks for false greens in the sharpness mutation runner."""
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from tools import check_sharpness_controls as guard


class ControlTests(unittest.TestCase):
    def test_searches_each_cargo_library_directory_once(self):
        for split in (False, True):
            def directory(name):
                return Path("build", name, "out") if split else Path("deps")

            artifacts = [{"executable": str(directory("soneflow") / "tests")}]
            libraries = ("rayon", "thiserror", "criterion", "hound", "either")
            for name in libraries:
                artifacts.append({"target": {"name": name}, "filenames": [
                    str(directory(name) / f"lib{name}.rlib")]})
            artifacts.append({"filenames": ["macros/libderive.so", "unrelated/build-script"]})
            output = "\n".join(map(json.dumps, artifacts))
            with self.subTest(split=split), patch.object(guard.subprocess, "run") as run:
                run.return_value = subprocess.CompletedProcess([], 0, output)
                _, args = guard.build()
                paths = [args[i+1] for i, arg in enumerate(args) if arg == "-L"]
                expected = {f"dependency={directory(name)}" for name in libraries}
                self.assertCountEqual(paths, expected | {"dependency=macros"})

    def test_mutation_needs_exactly_one_site(self):
        for source in ("", "xx"):
            with self.assertRaises(ValueError):
                guard.change(source, "x", "y")

    def test_the_output_switch_cannot_be_reversed(self):
        short = "T9 recorder: error\nRerun with SONEFLOW_T9_FULL=1"
        full = "T9 recorder: error\nactual: [SharpnessRecord]\nexpected: [SharpnessRecord]"
        guard.check_diagnostic(short, False)
        guard.check_diagnostic(full, True)
        for text, mode in [(full, False), (short, True), (short + "x" * 512, False)]:
            with self.assertRaises(RuntimeError):
                guard.check_diagnostic(text, mode)

    def test_exact_name_count_status_and_reason_are_required(self):
        name = guard.T7
        marker = "T7 schedule mismatch"
        ok = f"test {name} ... ok\n1 passed; 0 failed; 0 ignored; 0 measured;"
        caught = f"test {name} ... FAILED\n{marker}\n0 passed; 1 failed; 0 ignored; 0 measured;"
        with patch.object(guard.subprocess, "run") as run, patch("builtins.print"):
            def check(code, output, reason):
                run.return_value = subprocess.CompletedProcess([], code, output)
                guard.check(Path("fake"), [name], reason)

            check(0, ok, None)
            check(101, caught, marker)
            for code, output, reason in [
                (0, "running 0 tests", None),
                (0, ok.replace("0 ignored", "1 ignored"), None),
                (0, ok.replace(name, "unrelated"), None),
                (0, ok + "\n" + ok, None),
                (0, ok, marker),
                (101, caught.replace(marker, "other panic"), marker),
                (101, "error: could not compile", marker),
                (0, caught, marker),
            ]:
                with self.subTest(output=output), self.assertRaises(RuntimeError):
                    check(code, output, reason)
