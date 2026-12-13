import unittest
from experiment import audit, verdict, generate, features, ROOT, select, np


class TestAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db, cls.truth = generate()
        cls.rows = audit(cls.db)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_grain(self):
        self.assertEqual(len(set(r['study'] for r in self.rows)), 2400)

    def test_incomplete(self):
        self.check_kind('missing', 'incomplete')

    def check_kind(self, kind, expected):
        group = [r for r in self.rows if self.truth[r['study']] == kind]
        self.assertTrue(group)
        for r in group:
            self.assertEqual(verdict(r), expected)

    def test_protocol(self):
        for kind in ('budget','split'):
            self.check_kind(kind,'incomparable')

    def test_claims(self):
        self.check_kind('peak','arithmetic')
        self.check_kind('universal','counterexample')
        self.check_kind('clean','consistent')

    def test_rounding(self):
        r = dict(self.rows[1928])
        r['reported'] = r['gain']+.005
        self.assertEqual(verdict(r),'consistent')
        r['reported'] += .00001
        self.assertEqual(verdict(r),'arithmetic')

    def test_selection(self):
        self.check_kind('selection','consistent')
        found = {r[0] for r in self.db.execute((ROOT/'provenance.sql').read_text())}
        self.assertEqual(found,{i for i,k in self.truth.items() if k=='selection'})

    def test_counterfactual(self):
        # Alter only the decision log. The published evidence is identical.
        self.db.execute('SAVEPOINT example')
        try:
            self.db.execute("UPDATE trials SET metric_source='validation' WHERE study=1928")
            self.assertEqual(features(audit(self.db)[1928]),features(self.rows[1928]))
            self.assertNotIn(1928,{r[0] for r in self.db.execute((ROOT/'provenance.sql').read_text())})
        finally:
            self.db.execute('ROLLBACK TO example')
            self.db.execute('RELEASE example')

    def test_ties(self):
        self.assertEqual(list(select(np.ones(3),np.array([9,7,8]),2)),[1,2])
