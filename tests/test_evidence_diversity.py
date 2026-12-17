import unittest

from engram.swarm.selectors import Candidate, EvidenceDiversitySelector, MajoritySelector


def row(i, cluster, evidence=(), quality=0):
    return Candidate(i, cluster, quality=quality, invariants=frozenset(evidence))


class EvidenceDiversityTests(unittest.TestCase):
    def test_duplicate_evidence(self):
        rows = [row(i, "a", ["x"]) for i in range(13)]
        rows += [row(i + 13, "b", [str(i)]) for i in range(4)]
        self.assertEqual(MajoritySelector().select(rows).winner, 0)
        result = EvidenceDiversitySelector().select(rows)
        self.assertEqual(result.winner, 13)
        self.assertAlmostEqual(result.ranking[0][1], 0.8)

    def test_missing_evidence_neutral(self):
        rows = [row(0, "a"), row(1, "b"), row(2, "b")]
        self.assertEqual(EvidenceDiversitySelector().select(rows),
                         MajoritySelector().select(rows))

    def test_quality(self):
        rows = [row(0, "a", ["x"], -1), row(1, "b", ["y"], 1)]
        self.assertEqual(EvidenceDiversitySelector().select(rows).winner, 1)

    def test_order_invariance(self):
        rows = [row(0, "a", ["x"]), row(1, "b", ["x", "y"])]
        selector = EvidenceDiversitySelector()
        self.assertEqual(selector.select(rows), selector.select(reversed(rows)))
