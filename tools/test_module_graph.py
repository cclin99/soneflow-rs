"""Regression fixtures for the shared Rust test-code classifier."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import module_graph as mg


class TestItemBoundaries(unittest.TestCase):
    def test_b7_generic_return_body_is_not_a_dependency(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td)
            (src / 'lib.rs').write_text('mod product; mod forbidden;', encoding='utf-8')
            (src / 'forbidden.rs').write_text('pub fn call() {}', encoding='utf-8')
            (src / 'product.rs').write_text(
                '#[cfg(test)]\nfn helper() -> Result<(), E> { crate::forbidden::call(); Ok(()) }\n',
                encoding='utf-8')
            _, graph, _ = mg.analyse(src)
            self.assertEqual(graph[('product',)], set())

    def test_b7_nested_generics_and_following_product(self):
        text = '#[cfg(test)]\nfn helper<T: Into<Result<(), E>>>() -> Result<Vec<T>, E> { TEST(); }\nfn product() { PRODUCT(); }'
        result = mg.blank_test_items(text)
        self.assertNotIn('TEST', result)
        self.assertIn('PRODUCT', result)

    def test_comparison_statement_does_not_swallow_following_product(self):
        text = '#[cfg(test)] let check = a < b;\nPRODUCT();'
        self.assertIn('PRODUCT', mg.blank_test_items(text))


if __name__ == '__main__':
    unittest.main()
