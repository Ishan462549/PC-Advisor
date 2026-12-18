import unittest
from advisor import catalogue, recommend, parse, check, cost, WEIGHTS

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.options = catalogue()

    def test_limits(self):
        for use in WEIGHTS:
            for limit in [40000, 65000, 100000, 150000]:
                parts = recommend(self.options, use, limit)
                self.assertLessEqual(cost(parts), limit)
                self.assertIsNone(check(parts))
        self.assertIsNone(recommend(self.options, 'gaming', 5000))

    def test_incompatible(self):
        for index, change in [(1,dict(socket='wrong')), (2,dict(ram='wrong')), (5,dict(watts=50))]:
            parts = list(self.options[0])
            parts[index] = parts[index]._replace(**change)
            self.assertTrue(check(parts))

    def test_chat(self):
        self.assertEqual(parse('study under ₹40,000'), ('study',40000))
        self.assertEqual(parse('gaming 65k'), ('gaming',65000))
        self.assertEqual(parse('editing 1 lakh'), ('editing',100000))
