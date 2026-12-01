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

class NumericTolerance(TableDriftCheck):
    def test_identical_numbers_report_statistics(self):
        self.target.write_text('const X = 0.123456789;\n', encoding='utf-8')
        code, output = self.run_tool('const X = 0.123456789;\n', ['--check'])
        self.assertEqual(code, 0)
        self.assertIn('compared=1 unequal=0', output)
        self.assertIn('max_relative_error=0', output)
        self.assertIn('max_ulp_difference=0', output)

    def test_a_few_ulps_pass(self):
        import math
        value = 0.123456789
        shifted = value
        for _ in range(3):
            shifted = math.nextafter(shifted, math.inf)
        self.target.write_text(f'const X = {value!r};\n', encoding='utf-8')
        code, output = self.run_tool(f'const X = {shifted!r};\n', ['--check'])
        self.assertEqual(code, 0, output)
        self.assertIn('unequal=1', output)

    def test_relative_drift_fails(self):
        self.target.write_text('const X = 0.123456789;\n', encoding='utf-8')
        code, _ = self.run_tool(f'const X = {0.123456789 * (1 + 1e-9)!r};\n', ['--check'])
        self.assertEqual(code, 1)

    def test_integer_coefficients_must_be_exact(self):
        for value in (0.0, 1.0, -1.0, -2.0):
            with self.subTest(value=value):
                self.target.write_text(f'const X = {value!r};\n', encoding='utf-8')
                code, _ = self.run_tool(f'const X = {value + 1e-14!r};\n', ['--check'])
                self.assertEqual(code, 1)

    def test_decimation_integer_change_fails(self):
        self.target.write_text('const NOCT_DECIM_Q: [usize; 1] = [2];\n', encoding='utf-8')
        code, _ = self.run_tool('const NOCT_DECIM_Q: [usize; 1] = [3];\n', ['--check'])
        self.assertEqual(code, 1)

    def test_generator_parameter_change_fails(self):
        self.target.write_text(gen_tables.generate(), encoding='utf-8')
        output = io.StringIO()
        with mock.patch.object(gen_tables, 'ROOT', self.root), mock.patch.object(gen_tables, 'FS', 48100), redirect_stdout(output):
            code = gen_tables.main(['--check'])
        self.assertEqual(code, 1, output.getvalue())


if __name__ == '__main__':
    unittest.main()
