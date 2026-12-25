"""Checks that the parts stay separate, so one can be changed without hurting the others."""
import ast
import subprocess
import sys
import unittest
from pathlib import Path

from coach.__main__ import COMMANDS

HERE = Path(__file__).parent
PARTS = sorted(f.name for f in HERE.iterdir() if (f / "__init__.py").exists() and f.name != "shared")
ALONE = """
import sys
class Blocked:
    def find_spec(self, name, path=None, target=None):
        if name.startswith("coach.") and name.split(".")[1] not in ("shared", {part!r}):
            raise ImportError(name)
sys.meta_path.insert(0, Blocked())
import coach.{part}.command
"""


def imported(file):
    """Every module a file uses, written in full, like coach.shared.logs."""
    package = ("coach", *file.relative_to(HERE).parts[:-1])
    for node in ast.walk(ast.parse(file.read_text())):
        if isinstance(node, ast.Import):
            yield from (name.name for name in node.names)
        elif isinstance(node, ast.ImportFrom):
            start = ".".join(package[:len(package) - node.level + 1]) if node.level else ""
            base = ".".join(filter(None, (start, node.module)))
            yield from (f"{base}.{name.name}" for name in node.names)


class PartsTest(unittest.TestCase):
    def test_parts_never_use_each_others_code(self):
        for part in [*PARTS, "shared"]:
            for file in (HERE / part).rglob("*.py"):
                for name in imported(file):
                    words = name.split(".")
                    if words[0] == "coach":
                        self.assertIn(words[1], ("shared", part), f"{file} uses {name}")

    def test_each_part_works_when_all_others_are_missing(self):
        for part in PARTS:
            result = subprocess.run([sys.executable, "-c", ALONE.format(part=part)],
                                    cwd=HERE.parent, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, f"{part}: {result.stderr}")

    def test_every_part_has_a_note_and_every_command_belongs_to_a_part(self):
        for part in [*PARTS, "shared"]:
            self.assertTrue((HERE / part / "README.md").exists(), part)
        self.assertEqual({part for part, _ in COMMANDS.values()}, set(PARTS))


if __name__ == "__main__":
    unittest.main()
