import io
import unittest
from contextlib import redirect_stdout

from reproduce import DATA, replay


class SnapshotTests(unittest.TestCase):
    def test_six_finalists(self):
        with redirect_stdout(io.StringIO()):
            results = replay(DATA / 'finalists.csv')
        self.assertEqual(results, [
            ('1.1', False), ('1.2', False), ('1.3', False),
            ('2.1', True, False, False),
            ('2.2', True, False, False),
            ('2.3', True, True, False),
        ])
