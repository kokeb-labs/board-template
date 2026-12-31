"""The template turned into a board, in a copy: open board and board of a product."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless((ROOT / "tools" / "setup.py").is_file(), "already set up: this is a board, not the template")
class SetupTest(unittest.TestCase):
    def make(self, *extra: str) -> Path:
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        root = folder / "board-demo-io"
        shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__", "build", "node_modules"))
        run = subprocess.run([sys.executable, str(root / "tools" / "setup.py"), "--non-interactive", "--org", "org",
                              "--repo", "board-demo-io", "--title", "Demo IO", *extra],
                             capture_output=True, text=True)
        self.assertEqual(0, run.returncode, run.stdout + run.stderr)
        self.assertNotIn("{{", (root / "README.md").read_text(encoding="utf-8"))
        return root

    def test_open_board(self):
        board = yaml.safe_load((self.make() / "board.yml").read_text(encoding="utf-8"))
        self.assertEqual(["public"], board["allowed_classifications"])
        self.assertIn("Evaluation and development kit", board["intended_use"])

    def test_board_of_a_product(self):
        root = self.make("--product", "org/demo-io")
        board = yaml.safe_load((root / "board.yml").read_text(encoding="utf-8"))
        self.assertEqual("org/demo-io", board["product"])
        self.assertEqual(["public", "internal"], board["allowed_classifications"])
        text = (root / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("open board", text.lower())
        self.assertNotIn("Nothing here has been built", text)


if __name__ == "__main__":
    unittest.main()
