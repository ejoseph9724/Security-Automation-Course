"""Run isolated tests with python -m unittest -v."""
import tempfile
import unittest
from pathlib import Path
from file_integrity_monitor import scan, compare


class MonitorTests(unittest.TestCase):
    def test_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'modify.txt').write_text('original')
            (root / 'delete.txt').write_text('remove me')
            (root / 'stable.txt').write_text('unchanged')
            baseline = scan(root)
            self.assertEqual(compare(baseline, scan(root)),
                             {'added': [], 'deleted': [], 'modified': []})
            (root / 'modify.txt').write_text('changed')
            (root / 'delete.txt').unlink()
            (root / 'new.txt').write_text('new')
            self.assertEqual(compare(baseline, scan(root)),
                             {'added': ['new.txt'], 'deleted': ['delete.txt'],
                              'modified': ['modify.txt']})

    def test_missing_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                scan(Path(directory) / 'missing')


if __name__ == '__main__':
    unittest.main()
