#!/usr/bin/env python3
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "seedstick.py"


def run(args, home, check=True):
    env = os.environ.copy()
    env["SEEDSTICK_HOME"] = str(home)
    completed = subprocess.run(
        [sys.executable, str(SEED), *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
    )
    if check and completed.returncode != 0:
        raise AssertionError(completed.stdout + completed.stderr)
    return completed


class SeedstickTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "state"
        self.home.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def test_verify_grow_learn_run(self):
        verified = run(["verify"], self.home)
        self.assertIn("seed ok", verified.stdout)
        grown = run(["grow"], self.home)
        self.assertIn("grown", grown.stdout)
        run(["learn", "hello"], self.home)
        ran = run(["run", "hello"], self.home)
        self.assertIn("hello from skill", ran.stdout)
        status = run(["status"], self.home)
        self.assertIn("network: isolated", status.stdout)

    def test_run_before_learn_fails(self):
        run(["grow"], self.home)
        failed = run(["run", "hello"], self.home, check=False)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("not installed", failed.stderr)

    def test_replicate_requires_token_and_copies_seed(self):
        run(["grow"], self.home)
        denied = run(["replicate", "--to", str(Path(self.tmp.name) / "copy"), "--confirm", "nope"], self.home, check=False)
        self.assertNotEqual(denied.returncode, 0)
        token = run(["replicate-token"], self.home).stdout.splitlines()[0].strip()
        destination = Path(self.tmp.name) / "copy"
        copied = run(["replicate", "--to", str(destination), "--confirm", token], self.home)
        self.assertIn("replicated", copied.stdout)
        self.assertTrue((destination / "seedstick.py").is_file())
        self.assertTrue((destination / "genome.json").is_file())
        again = run(["replicate", "--to", str(Path(self.tmp.name) / "copy2"), "--confirm", token], self.home, check=False)
        self.assertNotEqual(again.returncode, 0)

    def test_replicate_refuses_seed_directory(self):
        run(["grow"], self.home)
        token = run(["replicate-token"], self.home).stdout.splitlines()[0].strip()
        failed = run(["replicate", "--to", str(ROOT / "nested"), "--confirm", token], self.home, check=False)
        self.assertNotEqual(failed.returncode, 0)

    def test_tamper_is_detected(self):
        target = ROOT / "skills" / "hello" / "run.py"
        original = target.read_text(encoding="utf-8")
        try:
            target.write_text(original + "\n# tamper\n", encoding="utf-8")
            failed = run(["verify"], self.home, check=False)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("hash mismatch", failed.stderr)
        finally:
            target.write_text(original, encoding="utf-8")
        run(["verify"], self.home)

    def test_genome_lists_seed_program(self):
        genome = json.loads((ROOT / "genome.json").read_text(encoding="utf-8"))
        self.assertIn("seedstick.py", genome["files"])
        self.assertEqual(genome["network"], "isolated")


if __name__ == "__main__":
    unittest.main()
