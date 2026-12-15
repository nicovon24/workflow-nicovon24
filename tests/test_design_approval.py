import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from engineering_os.approval import (
    ApprovalError,
    ApprovalTarget,
    approval_text,
    collect_comments,
    evaluate_approval,
    target_from_refs,
)
from engineering_os.jira import JiraClient


ROOT = Path(__file__).resolve().parents[1]
SHA = "a" * 40
OTHER_SHA = "b" * 40
URL = f"https://github.com/nicovon24/engineering-os-iot-demo/commit/{SHA}"
TARGET = ApprovalTarget("IOT-101", SHA, URL)


def comment(text: str, author: str = "nico-account", editor: str = "nico-account", comment_id: str = "101") -> dict:
    return {
        "id": comment_id,
        "author": {"accountId": author},
        "updateAuthor": {"accountId": editor},
        "body": {
            "type": "doc",
            "version": 1,
            "content": [{"type": "paragraph", "content": [{"type": "text", "text": text}]}],
        },
    }


class DesignRevisionTests(unittest.TestCase):
    def test_matching_branch_and_design_yield_target(self):
        target = target_from_refs("IOT-101", SHA, SHA, "https://github.com/nicovon24/engineering-os-iot-demo.git", True)
        self.assertEqual(target, TARGET)

    def test_moved_branch_and_missing_design_are_denied(self):
        with self.assertRaises(ApprovalError):
            target_from_refs("IOT-101", SHA, OTHER_SHA, "https://github.com/nicovon24/engineering-os-iot-demo.git", True)
        with self.assertRaises(ApprovalError):
            target_from_refs("IOT-101", SHA, SHA, "https://github.com/nicovon24/engineering-os-iot-demo.git", False)


class JiraCommentTests(unittest.TestCase):
    def test_exact_approval_reports_comment_id(self):
        found = evaluate_approval([comment(approval_text(TARGET))], "nico-account", TARGET)
        self.assertEqual(found, "101")

    def test_jira_inline_card_for_commit_url_is_accepted(self):
        item = comment(approval_text(TARGET))
        item["body"]["content"][0]["content"] = [
            {"type": "text", "text": "APPROVE DESIGN IOT-101 "},
            {"type": "inlineCard", "attrs": {"url": URL}},
        ]
        self.assertEqual(evaluate_approval([item], "nico-account", TARGET), "101")

    def test_other_author_editor_or_revision_cannot_approve(self):
        candidates = [
            comment(approval_text(TARGET), author="someone-else"),
            comment(approval_text(TARGET), editor="someone-else"),
            comment(approval_text(TARGET).replace(SHA, OTHER_SHA)),
            comment("I might later say: " + approval_text(TARGET)),
            comment(" " + approval_text(TARGET)),
            {"id": "2", "author": {"accountId": "nico-account"}, "body": "not ADF"},
        ]
        for candidate in candidates:
            with self.subTest(candidate=candidate):
                self.assertIsNone(evaluate_approval([candidate], "nico-account", TARGET))

    def test_later_comment_page_is_checked(self):
        pages = {
            0: {"startAt": 0, "maxResults": 1, "total": 2, "comments": [comment("Discussion", comment_id="1")]},
            1: {"startAt": 1, "maxResults": 1, "total": 2, "comments": [comment(approval_text(TARGET), comment_id="2")]},
        }
        comments = collect_comments(lambda start, size: pages[start], page_size=1)
        self.assertEqual(evaluate_approval(comments, "nico-account", TARGET), "2")

    def test_malformed_or_failed_page_denies(self):
        with self.assertRaises(ApprovalError):
            collect_comments(lambda start, size: {"comments": [], "total": 1})
        with self.assertRaises(ApprovalError):
            collect_comments(lambda start, size: (_ for _ in ()).throw(ApprovalError("HTTP 503")))


class CommandTests(unittest.TestCase):
    def test_missing_credentials_fail_closed(self):
        with patch.dict(os.environ, {"JIRA_EMAIL": "", "JIRA_API_TOKEN": "", "JIRA_APPROVER_ACCOUNT_ID": ""}):
            result = subprocess.run(
                [sys.executable, "-m", "engineering_os", "check-approval", "--ticket", "IOT-101", "--repo", str(ROOT)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("AUTHORIZED", result.stdout)


class JiraClientTests(unittest.TestCase):
    def test_comments_request_each_page(self):
        client = JiraClient("https://nicovon24.atlassian.net", "n@example.test", "synthetic-token")
        calls = []

        def fake_get(path, params=None):
            calls.append((path, params))
            if params["startAt"] == 0:
                return {"startAt": 0, "total": 2, "comments": [comment("Discussion", comment_id="1")]}
            return {"startAt": 1, "total": 2, "comments": [comment(approval_text(TARGET), comment_id="2")]}

        with patch.object(client, "get_json", side_effect=fake_get):
            found = client.comments("IOT-101")
        self.assertEqual(len(found), 2)
        self.assertEqual([item[1]["startAt"] for item in calls], [0, 1])
        self.assertEqual(calls[0][0], "/rest/api/3/issue/IOT-101/comment")

    def test_http_error_does_not_expose_token(self):
        client = JiraClient("https://nicovon24.atlassian.net", "n@example.test", "synthetic-token")
        with patch("engineering_os.jira.urlopen", side_effect=HTTPError("https://nicovon24.atlassian.net", 403, "Forbidden", {}, None)):
            with self.assertRaises(ApprovalError) as raised:
                client.whoami()
        self.assertIn("HTTP 403", str(raised.exception))
        self.assertNotIn("synthetic-token", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
