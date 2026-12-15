import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stderr, redirect_stdout

from engineering_os.approval import ApprovalError
from engineering_os.ticket import IssueFormatError, ticket_from_issue
from engineering_os.__main__ import main


def paragraph(text: str) -> dict:
    return {"type": "paragraph", "content": [{"type": "text", "text": text}]}


def issue() -> dict:
    return {
        "key": "KAN-1",
        "fields": {
            "summary": "NicoTest-01: Active alarms by device",
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    paragraph("Demo. Resultado esperado: an operator can see which devices need attention."),
                    paragraph("Criterios de aceptación:"),
                    {"type": "orderedList", "content": [
                        {"type": "listItem", "content": [paragraph("Show device name, alarm type, severity, and start time.")]},
                        {"type": "listItem", "content": [paragraph("A resolved alarm disappears unless another remains active.")]},
                    ]},
                    paragraph("Restricciones: synthetic offline data only."),
                ],
            },
        },
    }


class TicketParserTests(unittest.TestCase):
    def test_complete_adf_becomes_traceable_ticket(self):
        ticket = ticket_from_issue(issue(), "https://nicovon24.atlassian.net", "KAN-1")
        self.assertEqual(ticket["key"], "KAN-1")
        self.assertEqual(ticket["url"], "https://nicovon24.atlassian.net/browse/KAN-1")
        self.assertEqual(ticket["outcome"], "an operator can see which devices need attention.")
        self.assertEqual(len(ticket["acceptance_criteria"]), 2)
        self.assertEqual(ticket["constraints"], ["synthetic offline data only."])

    def test_missing_outcome_and_criteria_reject_before_design(self):
        for missing in ("outcome", "criteria"):
            with self.subTest(missing=missing):
                source = issue()
                blocks = source["fields"]["description"]["content"]
                if missing == "outcome":
                    blocks.pop(0)
                else:
                    blocks[2] = paragraph("No list was provided")
                with self.assertRaisesRegex(IssueFormatError, missing):
                    ticket_from_issue(source, "https://nicovon24.atlassian.net", "KAN-1")

    def test_unreadable_criterion_and_mismatched_key_reject(self):
        source = issue()
        source["fields"]["description"]["content"][2]["content"][0]["content"] = [{"type": "mediaSingle"}]
        with self.assertRaises(IssueFormatError):
            ticket_from_issue(source, "https://nicovon24.atlassian.net", "KAN-1")
        with self.assertRaisesRegex(IssueFormatError, "key"):
            ticket_from_issue(issue(), "https://nicovon24.atlassian.net", "KAN-2")


class JiraDesignCommandTests(unittest.TestCase):
    def run_command(self, output: Path, jira_issue: dict | Exception, *extra: str) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, {"JIRA_EMAIL": "synthetic@example.test", "JIRA_API_TOKEN": "synthetic-token"}), patch("engineering_os.__main__.JiraClient") as jira_class:
            if isinstance(jira_issue, Exception):
                jira_class.return_value.issue.side_effect = jira_issue
            else:
                jira_class.return_value.issue.return_value = jira_issue
            jira_class.return_value.site_url = "https://nicovon24.atlassian.net"
            with patch.object(sys, "argv", ["engineering_os", "jira-design", "--key", "KAN-1", "--out", str(output), *extra]), redirect_stdout(stdout), redirect_stderr(stderr):
                code = main()
        return code, stdout.getvalue(), stderr.getvalue()

    def test_complete_live_issue_creates_draft_and_preserves_existing(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "design.md"
            code, _, stderr = self.run_command(output, issue())
            self.assertEqual(code, 0, stderr)
            self.assertIn("KAN-1", output.read_text(encoding="utf-8"))
            self.assertIn("Show device name", output.read_text(encoding="utf-8"))
            output.write_text("human edit", encoding="utf-8")
            code, _, _ = self.run_command(output, issue())
            self.assertNotEqual(code, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "human edit")
            code, _, stderr = self.run_command(output, issue(), "--replace")
            self.assertEqual(code, 0, stderr)
            self.assertIn("KAN-1", output.read_text(encoding="utf-8"))

    def test_incomplete_or_unavailable_issue_creates_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "design.md"
            incomplete = issue()
            incomplete["fields"]["description"]["content"].pop(0)
            code, _, stderr = self.run_command(output, incomplete)
            self.assertNotEqual(code, 0)
            self.assertIn("outcome", stderr)
            self.assertFalse(output.exists())
            code, _, stderr = self.run_command(output, ApprovalError("Jira request failed: HTTP 404"))
            self.assertNotEqual(code, 0)
            self.assertIn("HTTP 404", stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
