import json
import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "skills" / "ink-jimeng"
sys.path.insert(0, str(root / "scripts"))
from ink import compile_plan, command


class TestInk(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((root / "examples/moon.json").read_text(encoding="utf-8-sig"))
        self.nodes = compile_plan(self.plan)
        self.refs = dict(K0="node_a", K1="node_b", K2="node_c")

    def test_continuity(self):
        for key, expected in [("K0", []), ("K1", ["a"]), ("K2", ["b"]),
                              ("V0", ["a", "b"]), ("V1", ["b", "c"])]:
            cmd = command(self.nodes[key], self.refs)
            self.assertEqual([cmd[i+1] for i, flag in enumerate(cmd) if flag == "--ref"],
                             ["node:node_" + x for x in expected])
            self.assertIn("--dry-run", cmd)
            self.assertIn("--resolution", cmd)
            self.assertNotIn("--run", cmd)

    def test_draft(self):
        cmd = command(self.nodes["V1"], self.refs, "00000000-0000-4000-8000-000000000001")
        self.assertIn("--project-id", cmd)
        self.assertNotIn("--dry-run", cmd)
        self.assertNotIn("--run", cmd)

    def test_missing(self):
        with self.assertRaises(KeyError):
            command(self.nodes["V0"], {})
        self.plan["frames"].pop()
        with self.assertRaises(ValueError):
            compile_plan(self.plan)

    def test_duplicate(self):
        self.refs["K1"] = self.refs["K0"]
        with self.assertRaises(ValueError):
            command(self.nodes["V0"], self.refs)
