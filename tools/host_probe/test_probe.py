import unittest
import probe


class TestProbe(unittest.TestCase):
    def test_schedule_has_each_task_twice_in_adjacent_pairs(self):
        for cycle in range(24):
            names = probe.schedule(cycle)
            self.assertCountEqual(names[::2], probe.TASKS)
            self.assertEqual(names[::2], names[1::2])

    def test_duplicate_or_misordered_rows_are_rejected(self):
        rows = [{"cycle": i, "task": task, "wall_ms": 100, "cpu_ms": 90,
                 "other_cores": 0} for i in range(24) for task in probe.schedule(i)]
        self.assertFalse(probe.summarize(rows)["new_simd"]["noisy"])
        for invalid in (rows[:-1], rows + rows[:1], rows[::-1]):
            with self.assertRaises(ValueError):
                probe.summarize(invalid)

    def test_exact_noisy_count_and_ties(self):
        self.assertTrue(probe.noisy([4]*6+[0]*18))
        self.assertFalse(probe.noisy([4]*5+[0]*19))
        self.assertIsNone(probe.rho([3, 3], [1, 2]))
        self.assertAlmostEqual(probe.rho([1, 1, 3], [9, 9, 2]), -1)


if __name__ == "__main__":
    unittest.main()
