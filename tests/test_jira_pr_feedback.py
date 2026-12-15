import io
import json
import os
import sys
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch
from urllib.error import HTTPError

from engineering_os.approval import ApprovalError, adf_plain_text
from engineering_os.feedback import sync_pr_feedback
from engineering_os.jira import JiraClient
from engineering_os.__main__ import main


PR_URL = "https://github.com/nicovon24/engineering-os-iot-demo/pull/2"
SUMMARY = "9 tests passed; active alarm output matches KAN-1."
REVIEW_STATUS = "En revisión"


def comment(text: str) -> dict:
    return {"id": "100", "body": {"type": "doc", "version": 1, "content": [
        {"type": "paragraph", "content": [{"type": "text", "text": text}]},
    ]}}


class FakeJira:
    def __init__(self):
        self.posted = []
        self.status = "En curso"
        self.transition_ids = []
        self.fail_summary_once = False
        self.comment_reads = 0

    def comments(self, ticket: str) -> list[dict]:
        self.comment_reads += 1
        return [comment(text) for text in self.posted]

    def add_comment(self, ticket: str, text: str) -> str:
        if self.fail_summary_once and text.startswith("Verify: "):
            self.fail_summary_once = False
            raise ApprovalError("Jira request failed: HTTP 503")
        self.posted.append(text)
        return str(len(self.posted))

    def issue_status(self, ticket: str) -> str:
        return self.status

    def transitions(self, ticket: str) -> list[dict]:
        return [{"id": "31", "to": {"name": REVIEW_STATUS}}]

    def transition(self, ticket: str, transition_id: str) -> None:
        self.transition_ids.append(transition_id)
        self.status = REVIEW_STATUS


class FeedbackTests(unittest.TestCase):
    def test_first_run_posts_two_comments_and_transitions(self):
        jira = FakeJira()
        result = sync_pr_feedback(jira, "KAN-1", PR_URL, SUMMARY, REVIEW_STATUS)
        self.assertEqual(jira.posted, [f"PR ready for human review: {PR_URL}", f"Verify: {SUMMARY}"])
        self.assertEqual(jira.transition_ids, ["31"])
        self.assertEqual(jira.status, REVIEW_STATUS)
        self.assertEqual(result, ["posted PR link", "posted verify summary", "moved to review"])
        self.assertGreaterEqual(jira.comment_reads, 2)

    def test_repeated_run_makes_no_writes(self):
        jira = FakeJira()
        sync_pr_feedback(jira, "KAN-1", PR_URL, SUMMARY, REVIEW_STATUS)
        result = sync_pr_feedback(jira, "KAN-1", PR_URL, SUMMARY, REVIEW_STATUS)
        self.assertEqual(len(jira.posted), 2)
        self.assertEqual(jira.transition_ids, ["31"])
        self.assertEqual(result, ["PR link already present", "verify summary already present", "already in review"])

    def test_partial_failure_retries_only_missing_summary(self):
        jira = FakeJira()
        jira.fail_summary_once = True
        with self.assertRaisesRegex(ApprovalError, "503"):
            sync_pr_feedback(jira, "KAN-1", PR_URL, SUMMARY, REVIEW_STATUS)
        self.assertEqual(jira.posted, [f"PR ready for human review: {PR_URL}"])
        self.assertEqual(jira.transition_ids, [])
        result = sync_pr_feedback(jira, "KAN-1", PR_URL, SUMMARY, REVIEW_STATUS)
        self.assertEqual(len(jira.posted), 2)
        self.assertEqual(result, ["PR link already present", "posted verify summary", "moved to review"])

    def test_unavailable_transition_fails_without_claiming_success(self):
        jira = FakeJira()
        jira.transitions = lambda ticket: []
        with self.assertRaisesRegex(ApprovalError, "transition"):
            sync_pr_feedback(jira, "KAN-1", PR_URL, SUMMARY, REVIEW_STATUS)
        self.assertEqual(jira.status, "En curso")

    def test_transition_committed_before_timeout_is_not_repeated(self):
        jira = FakeJira()
        transition = jira.transition

        def commit_then_timeout(ticket, transition_id):
            transition(ticket, transition_id)
            raise ApprovalError("Jira request failed: network error")

        jira.transition = commit_then_timeout
        with self.assertRaisesRegex(ApprovalError, "network error"):
            sync_pr_feedback(jira, "KAN-1", PR_URL, SUMMARY, REVIEW_STATUS)
        jira.transition = transition
        result = sync_pr_feedback(jira, "KAN-1", PR_URL, SUMMARY, REVIEW_STATUS)
        self.assertEqual(jira.transition_ids, ["31"])
        self.assertEqual(result, ["PR link already present", "verify summary already present", "already in review"])

    def test_invalid_inputs_fail_before_jira_access(self):
        jira = FakeJira()
        for url, summary in (("https://example.test/pull/2", SUMMARY), ("https://github.com:bad/nicovon24/repo/pull/2", SUMMARY), ("https://github.com/nicovon24/repo/pull/\n2", SUMMARY), (PR_URL, " ")):
            with self.subTest(url=url, summary=summary), self.assertRaises(ApprovalError):
                sync_pr_feedback(jira, "KAN-1", url, summary, REVIEW_STATUS)
        self.assertEqual(jira.comment_reads, 0)
        self.assertEqual(jira.posted, [])


class JiraWriteClientTests(unittest.TestCase):
    def test_comment_payload_and_empty_transition_response(self):
        class Response:
            def __init__(self, body):
                self.body = body

            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def read(self):
                return self.body

        client = JiraClient("https://nicovon24.atlassian.net", "n@example.test", "synthetic-token")
        with patch("engineering_os.jira.urlopen", side_effect=[Response(b'{"id":"100"}'), Response(b"")]) as send:
            self.assertEqual(client.add_comment("KAN-1", "PR ready"), "100")
            client.transition("KAN-1", "31")
        comment_request, transition_request = [call.args[0] for call in send.call_args_list]
        self.assertEqual(comment_request.get_method(), "POST")
        self.assertEqual(json.loads(comment_request.data)["body"]["content"][0]["content"][0]["text"], "PR ready")
        self.assertEqual(transition_request.get_method(), "POST")
        self.assertEqual(json.loads(transition_request.data), {"transition": {"id": "31"}})

    def test_http_error_hides_token(self):
        client = JiraClient("https://nicovon24.atlassian.net", "n@example.test", "synthetic-token")
        with patch("engineering_os.jira.urlopen", side_effect=HTTPError(client.site_url, 403, "Forbidden", {}, None)):
            with self.assertRaises(ApprovalError) as raised:
                client.add_comment("KAN-1", "PR ready")
        self.assertIn("HTTP 403", str(raised.exception))
        self.assertNotIn("synthetic-token", str(raised.exception))


class FeedbackCommandTests(unittest.TestCase):
    def test_invalid_pr_url_never_calls_jira(self):
        with patch.dict(os.environ, {"JIRA_EMAIL": "n@example.test", "JIRA_API_TOKEN": "synthetic-token"}), patch("engineering_os.__main__.JiraClient") as jira_class:
            stderr = io.StringIO()
            with patch.object(sys, "argv", ["engineering_os", "jira-pr-ready", "--ticket", "KAN-1", "--pr-url", "https://example.test/pr/2", "--verify-summary", SUMMARY, "--review-status", REVIEW_STATUS]), redirect_stderr(stderr):
                code = main()
        self.assertNotEqual(code, 0)
        self.assertIn("DENIED", stderr.getvalue())
        jira_class.return_value.comments.assert_not_called()


if __name__ == "__main__":
    unittest.main()
