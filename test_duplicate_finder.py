import tempfile
import unittest
from pathlib import Path

from duplicate_finder import find_duplicates, format_size


class FindDuplicatesTest(unittest.TestCase):
    def test_finds_same_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("hello", encoding="utf-8")
            (root / "sub").mkdir()
            (root / "sub" / "b.txt").write_text("hello", encoding="utf-8")
            (root / "c.txt").write_text("different", encoding="utf-8")

            groups = find_duplicates(root)
            self.assertEqual(len(groups), 1)
            self.assertEqual(len(groups[0]["files"]), 2)
            self.assertEqual(groups[0]["wasted_bytes"], 5)

    def test_no_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("one", encoding="utf-8")
            (root / "b.txt").write_text("two!", encoding="utf-8")
            self.assertEqual(find_duplicates(root), [])


class FormatSizeTest(unittest.TestCase):
    def test_units(self):
        self.assertEqual(format_size(512), "512 B")
        self.assertEqual(format_size(2048), "2.0 KB")
        self.assertEqual(format_size(5 * 1024 * 1024), "5.0 MB")


if __name__ == "__main__":
    unittest.main()
