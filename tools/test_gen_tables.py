"""Table drift checks must report differences without rewriting the target."""
import io
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_tables


class TableDriftCheck(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.target = self.root / 'soneflow/src/tables_noct.rs'
        self.target.parent.mkdir(parents=True)

    def run_tool(self, generated, args):
        out = io.StringIO()
        with mock.patch.object(gen_tables, 'ROOT', self.root), \
                mock.patch.object(gen_tables, 'generate', return_value=generated, create=True), \
                redirect_stdout(out):
            code = gen_tables.main(args)
        return code, out.getvalue()

    def test_check_normalizes_crlf_and_never_writes(self):
        original = b'first\r\nsecond\r\n'
        self.target.write_bytes(original)
        with mock.patch.object(Path, 'write_text', side_effect=AssertionError('check wrote a file')):
            code, output = self.run_tool('first\nsecond\n', ['--check'])
        self.assertEqual(code, 0, output)
        self.assertEqual(self.target.read_bytes(), original)

    def test_check_reports_first_differing_line(self):
        original = b'first\nold\nthird\n'
        self.target.write_bytes(original)
        code, output = self.run_tool('first\nnew\nchanged\n', ['--check'])
        self.assertEqual(code, 1)
        self.assertIn('line 2', output)
        self.assertIn('old', output)
        self.assertIn('new', output)
        self.assertEqual(self.target.read_bytes(), original)

    def test_check_reports_extra_line_and_missing_final_newline(self):
        for original in [b'first\n', b'first\nsecond']:
            with self.subTest(original=original):
                self.target.write_bytes(original)
                code, output = self.run_tool('first\nsecond\n', ['--check'])
                self.assertEqual(code, 1)
                self.assertIn('line 2', output)
                self.assertEqual(self.target.read_bytes(), original)

    def test_check_missing_target_fails_without_creating_it(self):
        code, output = self.run_tool('first\n', ['--check'])
        self.assertEqual(code, 1)
        self.assertIn('missing', output)
        self.assertFalse(self.target.exists())

    def test_write_mode_emits_lf_even_on_windows(self):
        code, output = self.run_tool('first\r\nsecond\r\n', [])
        self.assertEqual(code, 0, output)
        self.assertEqual(self.target.read_bytes(), b'first\nsecond\n')


if __name__ == '__main__':
    unittest.main()
