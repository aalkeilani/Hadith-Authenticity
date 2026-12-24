"""C3: the static scan behind docs/PROVENANCE.md, on small invented scripts, and
the stored map against a fresh scan when the engine folder is present."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import provenance_map as P  # noqa: E402
import provenance_replay as R  # noqa: E402
from engine_io import scan  # noqa: E402

STORED = ROOT / "docs" / "proposals" / "provenance_map.json"


def files(source, mode):
    return {f["file"] for f in scan(source)["files"] if mode in f["mode"]}


class TestScan(unittest.TestCase):
    def test_modes(self):
        source = "a = open('in.json')\nb = open('out.json', 'w')\nc = open('log.txt', mode='a')\n"
        self.assertEqual(files(source, "r"), {"in.json"})
        self.assertEqual(files(source, "w"), {"out.json", "log.txt"})

    def test_names_built_from_loops_and_parameters(self):
        source = (
            "BOOKS = ['a', 'b']\n"
            "for x in BOOKS:\n    open(f'units_{x}.json')\n"
            "def load(name):\n    return open(name)\n"
            "load('one.json')\nload('two.json')\n")
        self.assertEqual(files(source, "r"),
                         {"units_a.json", "units_b.json", "one.json", "two.json"})

    def test_an_unknown_name_is_reported_not_lost(self):
        found = scan("import sys\nopen(sys.argv[1])\n")["files"]
        self.assertEqual([(f["file"], f["source"]) for f in found], [("?", "sys.argv[1]")])

    def test_scope(self):
        source = (
            "open('top.json')\n"
            "def used():\n    open('used.json')\n"
            "def main():\n    open('late.json')\n"
            "used()\n"
            "if __name__ == '__main__':\n    main()\n")
        scope = {f["file"]: f["scope"] for f in scan(source)["files"]}
        self.assertEqual(scope, {"top.json": "module", "used.json": "module", "late.json": "main"})

    def test_loaded_scripts(self):
        source = ("import importlib.util, helper\n"
                  "importlib.util.spec_from_file_location('f', 'fusion.py')\n")
        found = {s["script"] for s in scan(source, ["helper.py", "fusion.py", "other.py"])["scripts"]}
        self.assertEqual(found, {"helper.py", "fusion.py"})


class TestDifferences(unittest.TestCase):
    def test_float_noise_is_not_a_difference(self):
        self.assertEqual(R.differences({"a": 1.0}, {"a": 1.0 + 1e-15})[:2], (0, 0))

    def test_real_differences_are_counted(self):
        self.assertEqual(R.differences({"a": 1.0, "b": "x"}, {"a": 1.5, "b": "y"}), (1, 1, 0.5))
        self.assertEqual(R.differences([1], [1, 2])[1], 1)

    def test_run_time_is_ignored(self):
        self.assertEqual(R.differences({"seconds": 1}, {"seconds": 9}), (0, 0, 0.0))


@unittest.skipUnless((ROOT / "engine").exists(), "sparse checkout without engine/")
class TestStoredMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fresh = P.build()

    def test_the_stored_map_is_current(self):
        self.assertEqual(json.loads(STORED.read_text(encoding="utf-8")),
                         json.loads(json.dumps(self.fresh)))

    def test_the_document_tables_are_current(self):
        text = P.DOC.read_text(encoding="utf-8")
        for folder in P.FOLDERS:
            self.assertIn(P.table(self.fresh, folder), text)

    def test_known_writers(self):
        made_by = {n: [w["script"] for w in self.fresh["files"][n]["writers"]]
                   for n in self.fresh["targets"]}
        self.assertEqual(made_by["layer3_edges_ent20h.jsonl"], ["layer3_build_ent20h.py"])
        self.assertEqual(made_by["six_books_fused_v61.json"], ["fusion_v49e10.py", "fusion_v49e11.py"])
        self.assertEqual([n for n, w in made_by.items() if not w], ["pass2_delta_pair_rank5b.jsonl"])


if __name__ == "__main__":
    unittest.main()
