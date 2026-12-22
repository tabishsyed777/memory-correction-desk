import tempfile
import unittest
from pathlib import Path
from desk import Conflict, Desk
from demo import replay


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "test.db"
        self.d = Desk(self.path)

    def test_replay(self):
        self.assertEqual(replay(self.path), 0)

    def test_conflict(self):
        self.d.correct("a", "city", "Pune", 0)
        with self.assertRaises(Conflict):
            Desk(self.path).correct("a", "city", "Delhi", 0)
        self.assertEqual(len(self.d.history("a")), 1)

    def test_isolation(self):
        self.d.correct("a", "city", "Pune", 0)
        self.assertEqual(self.d.answer("b", "1", "city"), "Please confirm city")
        self.assertFalse(self.d.history("b"))

    def test_retirement(self):
        self.d.correct("a", "city", "Pune", 0)
        self.d.answer("a", "1", "city")
        Desk(self.path).correct("a", "city", None, 1)
        self.assertEqual(self.d.answer("a", "2", "city"), "Please confirm city")
        self.assertEqual([r[4] for r in self.d.history("a")], ["1", "2"])

    def test_blank(self):
        with self.assertRaises(ValueError):
            self.d.correct("a", "city", "  ", 0)
