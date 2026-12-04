"""The sharpness weight table generator: its facts (the Python half of T1)
and its drift check, which must report differences without writing."""
import io
import math
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_sharpness_weights as gen


class WeightFacts(unittest.TestCase):
    """T1, generator side: the same facts the Rust tests check on the table."""

    def test_exactly_82_points_above_15_8_bark_from_158(self):
        above = [i for i in range(gen.N_BARK) if gen.bark(i) > 15.8]
        self.assertEqual(len(above), 82)
        self.assertEqual(above[0], 158)
        self.assertEqual(repr(gen.bark(157)), '15.799999999999999')

    def test_weights_up_to_15_8_bark_have_no_exp(self):
        w = gen.weights()
        for i in range(158):
            self.assertEqual(gen.to_bits(w[i]), gen.to_bits(((0.11 * 0.1) * 1.0) * gen.bark(i)), i)
        for i in range(158, gen.N_BARK):
            self.assertGreater(w[i], (0.11 * 0.1) * gen.bark(i), i)

    def test_maximum_and_sum(self):
        w = gen.weights()
        self.assertAlmostEqual(max(w), 1.4644, places=4)
        self.assertAlmostEqual(math.fsum(w), 55.791, places=3)
        self.assertEqual(max(w), w[-1])

    def test_generated_table_round_trips_its_bits(self):
        _, values = gen.split(gen.generate())
        self.assertEqual([v for _, v in values], gen.weights())


class DriftCheck(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.target = self.root / 'soneflow/src/tables_sharpness.rs'
        self.target.parent.mkdir(parents=True)
        self.table = gen.generate()

    def run_tool(self, args):
        out = io.StringIO()
        with mock.patch.object(gen, 'ROOT', self.root), redirect_stdout(out):
            code = gen.main(args)
        return code, out.getvalue()

    def stored_with(self, i, value):
        values = gen.weights()
        values[i] = value
        return gen.generate(values)

    def test_check_never_writes(self):
        original = self.table.encode()
        self.target.write_bytes(original)
        with mock.patch.object(Path, 'write_text', side_effect=AssertionError('check wrote a file')):
            code, output = self.run_tool(['--check'])
        self.assertEqual(code, 0, output)
        self.assertIn('max_relative_error=0', output)
        self.assertEqual(self.target.read_bytes(), original)

    def test_check_normalizes_crlf(self):
        original = self.table.replace('\n', '\r\n').encode()
        self.target.write_bytes(original)
        code, output = self.run_tool(['--check'])
        self.assertEqual(code, 0, output)
        self.assertEqual(self.target.read_bytes(), original)

    def test_one_ulp_difference_agrees(self):
        w = gen.weights()
        for i in (0, 157, 200, 239):
            with self.subTest(i=i):
                self.target.write_text(self.stored_with(i, math.nextafter(w[i], math.inf)), encoding='utf-8')
                code, output = self.run_tool(['--check'])
                self.assertEqual(code, 0, output)
                self.assertIn('unequal=1', output)
                self.assertRegex(output, r'max_relative_error=[1-9]')

    def test_value_beyond_tolerance_is_drift_at_its_line(self):
        w = gen.weights()
        i = 200
        self.target.write_text(self.stored_with(i, w[i] * (1 + 1e-12)), encoding='utf-8')
        code, output = self.run_tool(['--check'])
        self.assertEqual(code, 1, output)
        line = 6 + i  # five header lines, then i = 0 on line 6
        self.assertIn(f'value drift at line {line}', output)
        self.assertRegex(output, rf'max_relative_error=[1-9][^ ]* at line {line}\n')

    def test_structural_difference_is_drift_at_its_line(self):
        for old, new, line in [
            ('pub const SHARPNESS_DIN_W', 'pub const SHARPNESS_W', 5),
            ('(i = 3)', '(i = 4)', 9),
            ('#[rustfmt::skip]\n', '', 4),
        ]:
            with self.subTest(old=old):
                self.target.write_text(self.table.replace(old, new, 1), encoding='utf-8')
                code, output = self.run_tool(['--check'])
                self.assertEqual(code, 1, output)
                self.assertIn(f'structure differs at line {line}', output)

    def test_missing_or_extra_value_is_drift(self):
        lines = self.table.split('\n')
        for stored in ['\n'.join(lines[:6] + lines[7:]), '\n'.join(lines[:6] + lines[6:7] + lines[6:])]:
            with self.subTest(lines=len(stored.split('\n'))):
                self.target.write_text(stored, encoding='utf-8')
                code, output = self.run_tool(['--check'])
                self.assertEqual(code, 1, output)
                self.assertIn('structure differs at line', output)

    def test_comment_that_does_not_match_its_bits_is_drift(self):
        w = gen.weights()
        shifted = f'0x{gen.to_bits(math.nextafter(w[10], math.inf)):016x}'
        original = f'0x{gen.to_bits(w[10]):016x}'
        self.target.write_text(self.table.replace(original, shifted, 1), encoding='utf-8')
        code, output = self.run_tool(['--check'])
        self.assertEqual(code, 1, output)
        self.assertIn('structure differs at line 16', output)

    def test_missing_target_fails_without_creating_it(self):
        code, output = self.run_tool(['--check'])
        self.assertEqual(code, 1)
        self.assertIn('missing', output)
        self.assertFalse(self.target.exists())

    def test_write_mode_emits_lf(self):
        code, output = self.run_tool([])
        self.assertEqual(code, 0, output)
        written = self.target.read_bytes()
        self.assertNotIn(b'\r', written)
        self.assertEqual(written.decode(), self.table)


if __name__ == '__main__':
    unittest.main()
