import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class DesignCommandTests(unittest.TestCase):
    def run_design(self, ticket: Path, output: Path, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "engineering_os", "design", "--ticket", str(ticket), "--out", str(output), *extra],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

    def test_valid_ticket_creates_traceable_draft(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "design.md"
            result = self.run_design(ROOT / "examples/iot-ticket.json", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            draft = output.read_text(encoding="utf-8")
            self.assertIn("IOT-101", draft)
            self.assertIn("https://jira.example.test/browse/IOT-101", draft)
            self.assertIn("An operator can see", draft)
            self.assertIn("When an alarm resolves", draft)
            self.assertIn("DRAFT", draft)
            self.assertIn("Human refinement required", draft)

    def test_incomplete_ticket_creates_no_design(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "design.md"
            result = self.run_design(ROOT / "examples/iot-ticket-incomplete.json", output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("outcome", result.stderr)
            self.assertIn("acceptance_criteria", result.stderr)
            self.assertFalse(output.exists())

    def test_existing_design_is_preserved_without_replace(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "design.md"
            output.write_text("human work\n", encoding="utf-8")
            result = self.run_design(ROOT / "examples/iot-ticket.json", output)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "human work\n")

    def test_explicit_replace_updates_existing_design(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "design.md"
            output.write_text("old draft\n", encoding="utf-8")
            result = self.run_design(ROOT / "examples/iot-ticket.json", output, "--replace")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("IOT-101", output.read_text(encoding="utf-8"))

    def test_blank_acceptance_items_do_not_count(self):
        with tempfile.TemporaryDirectory() as directory:
            ticket = Path(directory) / "ticket.json"
            source = json.loads((ROOT / "examples/iot-ticket.json").read_text(encoding="utf-8"))
            source["acceptance_criteria"] = ["   "]
            ticket.write_text(json.dumps(source), encoding="utf-8")
            output = Path(directory) / "design.md"
            result = self.run_design(ticket, output)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output.exists())

    def test_other_required_fields_are_validated(self):
        for field, invalid in (("key", "bad key"), ("url", "https://"), ("summary", " ")):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                ticket = Path(directory) / "ticket.json"
                source = json.loads((ROOT / "examples/iot-ticket.json").read_text(encoding="utf-8"))
                source[field] = invalid
                ticket.write_text(json.dumps(source), encoding="utf-8")
                output = Path(directory) / "design.md"
                result = self.run_design(ticket, output)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(field, result.stderr)
                self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
