from unittest import TestCase
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from datetime import date
from qa.holdout32 import provenance,freeze,PAIRS,reject_known

class Holdout(TestCase):
    def test_scope(self):
        groups={r:'photo' if int(r[4:])<=10 else 'illustration' for r,_ in PAIRS}
        rows=[dict(role=r,view=v,type=groups[r],source='fixture',usage_scope='unit',retention_until='2028-01-01',mask_annotator='A',independent_reviewer='B') for r,v in PAIRS]
        today=date(2026,12,29)
        provenance(rows,groups,today)
        for bad in [dict(usage_scope=' '),dict(retention_until='2025-01-01'),dict(independent_reviewer=' a '),dict(type='x')]:
            with self.assertRaises(ValueError):provenance([dict(rows[0],**bad)]+rows[1:],groups,today)
        with self.assertRaises(ValueError):provenance(rows[1:],groups,today)
        with self.assertRaises(ValueError):provenance(rows+rows[:1],groups,today)

    def test_reject_known(self):
        seen=set()
        reject_known('a',seen,{'b'})
        for value in ['a','b']:
            with self.assertRaises(ValueError):reject_known(value,seen,{'b'})

    def test_cannot_replace(self):
        with TemporaryDirectory() as d,patch('qa.holdout32.inspect',return_value='A') as f:
            with self.assertRaises(ValueError):freeze(d)
            self.assertEqual(freeze(d,True),freeze(d))
            with self.assertRaises(FileExistsError):freeze(d,True)
            f.return_value='B'
            with self.assertRaises(ValueError):freeze(d)
