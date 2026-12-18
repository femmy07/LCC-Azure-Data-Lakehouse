import csv
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from lake import build, ROOT


class Snapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.base = Path(tmp.name)
        cls.snapshot = build(output=cls.base)

    def test_bronze(self):
        for p in (ROOT/'source').glob('*.csv'):
            self.assertEqual(p.read_bytes(), (self.snapshot/'bronze'/p.name).read_bytes())

    def test_quarantine(self):
        with (self.snapshot/'quarantine.csv').open() as f:
            self.assertEqual(Counter(r['reason'] for r in csv.DictReader(f)),
                             {'duplicate':50,'unknown member':30,'invalid number':20,'invalid date':10})

    def test_annual(self):
        self.assertEqual((self.snapshot/'gold/annual.csv').read_text(), (ROOT/'baseline.csv').read_text())

    def test_replay(self):
        other = build(output=self.base)
        for p in ['gold/monthly.csv','lineage.csv','quarantine.csv']:
            self.assertEqual((self.snapshot/p).read_bytes(),(other/p).read_bytes())

    def test_schema_failure(self):
        raw = self.base/'broken'
        raw.mkdir()
        (raw/'departments.csv').write_text('wrong\n')
        with self.assertRaisesRegex(ValueError,'schema'):
            build(raw,self.base/'failed')
        self.assertFalse(list((self.base/'failed').glob('*/SUCCESS')))
