"""R9: the candidate clusters (tools/clusters/rebuild.py) and the files it wrote."""
import json
import random
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "clusters"))
import rebuild as rb  # noqa: E402

OUT = ROOT / "docs" / "proposals" / "clusters"


def lines(name):
    with open(OUT / name, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


class Method(unittest.TestCase):
    def test_similar_pairs_equal_a_plain_comparison(self):
        rnd = random.Random(1)
        units = [(rnd.choice([1, 2, None]), frozenset(rnd.sample("abcdefghi", rnd.randint(2, 8)))) for _ in range(200)]
        plain = {(i, j) for j, (cj, sj) in enumerate(units) for i, (ci, si) in enumerate(units[:j])
                 if ci == cj is not None and min(len(si), len(sj)) >= 4 and rb.jaccard(si, sj) >= rb.THRESHOLD}
        self.assertTrue(plain)
        self.assertEqual(set(rb.similar_pairs(units)), plain)

    def test_components(self):
        self.assertEqual(rb.components([(5, 3), (1, 2), (3, 9)]), [(1, 2), (3, 5, 9)])

    def test_score_counts_a_shared_chain_once(self):
        mod = types.SimpleNamespace(fuse_unit=lambda chains: (len(chains) / 10, None, None, len(chains)))
        got = rb.score(mod, [("bukhari", [[1, 2]]), ("ahmad", [[1, 2], [3, 2]]), ("darimi", [[4, 2]])])
        self.assertEqual((got["n_chains"], got["fused"]), (3, 0.3))
        self.assertEqual(got["book_scores"], {"bukhari": 0.1, "ahmad": 0.1, "darimi": 0.1})
        self.assertAlmostEqual(got["ahmad_delta"], 0.1)
        self.assertIsNone(rb.score(mod, [("bukhari", [[1, 2]]), ("muslim", [[1, 2]])]))


class Files(unittest.TestCase):
    def test_members_are_positions_and_belong_to_one_cluster(self):
        fused = json.loads((ROOT / "data/canonical/six_books_fused_v61.json").read_text(encoding="utf-8"))["units"]
        # Ahmad too: its continuation rows are not clustered but still count as positions
        fused |= json.loads((ROOT / "data/canonical/musnad_ahmad_scored_v4.json").read_text(encoding="utf-8"))["units"]
        for name in ("clusters_candidate.jsonl", "clusters_engine_rule.jsonl"):
            seen = set()
            for c in lines(name):
                self.assertEqual(len(c["members"]), c["n_units"])
                self.assertEqual(len({m["companion"] for m in c["members"]}), 1)
                for m in c["members"]:
                    self.assertNotIn((m["book"], m["pos"]), seen)
                    seen.add((m["book"], m["pos"]))
                    if m["book"] in fused:
                        self.assertEqual(fused[m["book"]][m["pos"]]["num"], m["num"])

    def test_every_engine_rule_cluster_lies_inside_one_candidate(self):
        home = {(m["book"], m["pos"]): c["cluster"] for c in lines("clusters_candidate.jsonl") for m in c["members"]}
        for c in lines("clusters_engine_rule.jsonl"):
            self.assertEqual(len({home.get((m["book"], m["pos"])) for m in c["members"]}), 1)

    def test_stats_match_the_files(self):
        runs = json.loads((OUT / "clusters_stats.json").read_text(encoding="utf-8"))["runs"]
        for name, run in (("clusters_candidate.jsonl", "candidate"), ("clusters_engine_rule.jsonl", "by_position_engine_shortcut")):
            rows = lines(name)
            self.assertEqual(len(rows), runs[run]["clusters"])
            self.assertEqual(sum({"bukhari", "muslim"} <= set(c["books"]) for c in rows), runs[run]["bukhari_and_muslim"])
            self.assertEqual(sum(c["fused"] is not None for c in rows), runs[run]["scored"])


if __name__ == "__main__":
    unittest.main()
