"""Tests de tool/announce.py : python3 tests/test_announce.py"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tool"))
import announce  # noqa: E402


def git(folder, *arguments):
    return subprocess.run(
        ["git", "-C", str(folder), *arguments],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


class Announce(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        self.remote, self.clone, self.other = base / "r", base / "c", base / "o"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.remote)], check=True)
        for folder in (self.clone, self.other):
            subprocess.run(["git", "clone", "-q", str(self.remote), str(folder)], check=True, capture_output=True)
            git(folder, "config", "user.name", "Test")
            git(folder, "config", "user.email", "test@example.org")
        latest = self.clone / "site" / "latest"
        latest.mkdir(parents=True)
        (latest / "notium.txt").write_text("2.9.0\n")
        git(self.clone, "add", ".")
        git(self.clone, "commit", "-q", "-m", "Départ")
        git(self.clone, "push", "-q", "origin", "HEAD:main")

    def published(self, product="notium"):
        return git(self.remote, "show", f"main:site/latest/{product}.txt")

    def test_version_numbers(self):
        self.assertEqual(announce.parse("2.10.0"), (2, 10, 0))
        for wrong in ("", "2.1", "v2.1.0", "2.1.0-dev", "2.1.0 ", "<html>", "2.1.0\n"):
            self.assertIsNone(announce.parse(wrong), wrong)

    def test_newer_version_is_pushed(self):
        self.assertTrue(announce.push(self.clone, "notium", "2.10.0"))
        self.assertEqual(self.published(), "2.10.0")

    # CA-8.5-12
    def test_older_or_same_version_changes_nothing(self):
        before = git(self.remote, "rev-parse", "main")
        self.assertFalse(announce.push(self.clone, "notium", "2.8.9"))
        self.assertFalse(announce.push(self.clone, "notium", "2.9.0"))
        self.assertEqual(git(self.remote, "rev-parse", "main"), before)

    def test_first_version_of_a_product(self):
        self.assertTrue(announce.push(self.clone, "notium-bg", "1.2.0"))
        self.assertEqual(self.published("notium-bg"), "1.2.0")

    def test_site_changed_meanwhile(self):
        git(self.other, "pull", "-q", "origin", "main")
        (self.other / "autre.txt").write_text("autre\n")
        git(self.other, "add", ".")
        git(self.other, "commit", "-q", "-m", "Autre")
        git(self.other, "push", "-q", "origin", "HEAD:main")
        self.assertTrue(announce.push(self.clone, "notium", "3.0.0"))
        self.assertEqual(self.published(), "3.0.0")
        self.assertEqual(git(self.remote, "show", "main:autre.txt"), "autre")

    def test_wait_online(self):
        announce.wait_online("notium", "2.1.0", read=lambda _: (2, 1, 0), wait=0)
        announce.wait_online("notium", "2.1.0", read=lambda _: (2, 2, 0), wait=0)
        with self.assertRaises(SystemExit):
            announce.wait_online("notium", "2.1.0", read=lambda _: (2, 0, 0), wait=0)

        def unreachable(_):
            raise OSError("panne")

        with self.assertRaises(SystemExit):
            announce.wait_online("notium", "2.1.0", read=unreachable, wait=0)

    def test_wrong_arguments(self):
        for arguments in ([], ["notium"], ["autre", "2.1.0"], ["notium", "2.1"]):
            with self.assertRaises(SystemExit):
                announce.main(arguments)


if __name__ == "__main__":
    unittest.main()
