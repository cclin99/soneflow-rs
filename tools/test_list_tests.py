"""Inventory adapters: compiler artifacts/libtest and executed pytest JUnit."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import list_tests
import contract_tests


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def artifact(self, name='library', test=True):
        return json.dumps(dict(reason='compiler-artifact', profile=dict(test=test),
                               executable='test.exe', target=dict(name=name, src_path=str(self.root / 'crate/src/lib.rs'))))

    def test_identical_cargo_arguments_and_ignored_subset(self):
        args = ['--features', 'internals', '--test', 'one', '--', '--nocapture']
        build = self.artifact(test=False) + '\n' + self.artifact() + '\n' + self.artifact()
        with patch.object(list_tests, 'run', side_effect=[build, 'mod::active: test\nmod::slow: test\n', 'mod::slow: test\n']) as run:
            rows = list_tests.rust_records(args, 'windows', 'integration', self.root)
        self.assertEqual(run.call_args_list[0].args[0], ['cargo', 'test', '--features', 'internals', '--test', 'one', '--no-run', '--message-format=json', '--', '--nocapture'])
        self.assertEqual(run.call_args_list[1].args[0], ['test.exe', '--list', '--format', 'terse'])
        self.assertEqual(run.call_args_list[2].args[0], ['test.exe', '--ignored', '--list', '--format', 'terse'])
        self.assertEqual(rows, [dict(src='crate/src/lib.rs', test='mod::' + name, ignored=ignored, platform='windows', step='integration') for name, ignored in [('active', False), ('slow', True)]])

    def test_annexb_validator_is_never_launched(self):
        with patch.object(list_tests, 'run', return_value=self.artifact('annexb_validator')) as run:
            with self.assertRaisesRegex(ValueError, 'restricted'):
                list_tests.rust_records(['--lib'], 'linux', 'lib', self.root)
        self.assertEqual(run.call_count, 1)
        with patch.object(list_tests, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'restricted'):
                list_tests.rust_records(['--test', 'annexb_validator'], 'linux', 'bad', self.root)
        run.assert_not_called()

    def test_missing_artifacts_fail(self):
        with patch.object(list_tests, 'run', return_value='{"reason":"build-finished","success":true}'):
            with self.assertRaisesRegex(ValueError, 'no test executables'):
                list_tests.rust_records(['--lib'], 'linux', 'lib', self.root)

    def test_invalid_listing_fails(self):
        with self.assertRaisesRegex(ValueError, 'unexpected'):
            list_tests.names('unexpected warning')

    def test_ignored_must_be_collected(self):
        with patch.object(list_tests, 'run', side_effect=[self.artifact(), 'active: test\n', 'absent: test\n']):
            with self.assertRaisesRegex(ValueError, 'absent'):
                list_tests.rust_records(['--lib'], 'linux', 'lib', self.root)

    def test_junit_pass_skip_and_xfail(self):
        xml = self.root / 'junit.xml'
        xml.write_text('''<testsuites><testsuite>
        <testcase classname="tests.test_smoke" name="test_active"/>
        <testcase classname="tests.test_smoke" name="test_skip"><skipped type="pytest.skip"/></testcase>
        <testcase classname="tests.test_stream" name="test_xfail"><skipped type="pytest.xfail"/></testcase>
        </testsuite></testsuites>''', encoding='utf-8')
        rows = list_tests.pytest_records(xml, 'linux', 'pytest')
        self.assertEqual([r['ignored'] for r in rows], [False, True, True])
        self.assertEqual([r['src'] for r in rows], ['soneflow-py/tests/test_smoke.py'] * 2 + ['soneflow-py/tests/test_stream.py'])
        out = self.root / 'nested/list.jsonl'
        self.assertEqual(list_tests.main(['pytest-junit', '--out', str(out), '--step', 'pytest', str(xml)]), 0)
        self.assertEqual(len(contract_tests.load_lists(out.parent)), 3)

    def test_junit_preserves_class_identity_and_parameter_case(self):
        xml = self.root / 'junit.xml'
        xml.write_text('''<testsuite>
        <testcase classname="tests.test_smoke" name="test_x"/>
        <testcase classname="tests.test_smoke" name="test_x[one]"/>
        <testcase classname="tests.test_smoke.TestA" name="test_x[two]"/>
        <testcase classname="tests.test_smoke.TestB" name="test_x[two]"/>
        <testcase classname="tests.test_smoke.TestA.TestNested" name="test_x[a[b]]"><skipped/></testcase>
        <testcase classname="tests.test_smoke.TestA" name="test_plain"/>
        </testsuite>''', encoding='utf-8')
        rows = list_tests.pytest_records(xml, 'linux', 'pytest')
        identities = [('test_x', ''), ('test_x', '[one]'),
                      ('TestA::test_x', '[two]'), ('TestB::test_x', '[two]'),
                      ('TestA::TestNested::test_x', '[a[b]]'), ('TestA::test_plain', '')]
        self.assertEqual(rows, [dict(src='soneflow-py/tests/test_smoke.py',
                                    test=name, case=case, ignored=i == 4,
                                    platform='linux', step='pytest')
                                for i, (name, case) in enumerate(identities)])
        out = self.root / 'lists/test.jsonl'
        self.assertEqual(list_tests.main(['pytest-junit', '--out', str(out),
                                         '--platform', 'linux', '--step', 'pytest', str(xml)]), 0)
        self.assertEqual(contract_tests.load_lists(out.parent), rows)

    def test_inventory_case_schema_accepts_strings_or_absence(self):
        file = self.root / 'list.jsonl'
        row = dict(src='crate/src/lib.rs', test='x', ignored=False, platform='linux', step='lib')
        for extra in ({}, {'case': ''}, {'case': '[one]'}):
            with self.subTest(extra=extra):
                file.write_text(json.dumps(dict(row, **extra)), encoding='utf-8')
                self.assertEqual(len(contract_tests.load_lists(self.root)), 1)
        for case in (None, False, 1, [], {}):
            with self.subTest(case=case):
                file.write_text(json.dumps(dict(row, case=case)), encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'schema'):
                    contract_tests.load_lists(self.root)

    def test_empty_and_unrecognized_junit_fail(self):
        xml = self.root / 'junit.xml'
        for text in ('<testsuites/>', '<testsuite><testcase classname="foreign" name="test_x"/></testsuite>'):
            xml.write_text(text, encoding='utf-8')
            with self.assertRaises(ValueError):
                list_tests.pytest_records(xml, 'linux', 'pytest')

    def test_inventory_schema_and_empty_directory_fail_closed(self):
        with self.assertRaises(ValueError):
            contract_tests.load_lists(self.root)
        file = self.root / 'bad.jsonl'
        for record in ({}, dict(src='../escape.rs', test='x', ignored=False, platform='linux', step='lib'), dict(src='crate/src/lib.rs', test='x', ignored='false', platform='linux', step='lib')):
            file.write_text(json.dumps(record), encoding='utf-8')
            with self.assertRaises(ValueError):
                contract_tests.load_lists(self.root)


if __name__ == '__main__':
    unittest.main()
