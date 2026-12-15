import unittest
from unittest.mock import patch

from engineering_os.approval import ApprovalError, ApprovalTarget, start_apply


TARGET = ApprovalTarget("KAN-1", "a" * 40, "https://github.com/nicovon24/engineering-os-iot-demo/commit/" + "a" * 40)


class FakeJira:
    def __init__(self, approved=True):
        self.approved = approved
        self.status = "Por hacer"
        self.writes = []

    def comments(self, ticket):
        if not self.approved:
            return []
        return [{"id": "10001", "author": {"accountId": "nico"}, "updateAuthor": {"accountId": "nico"}, "body": {"type": "doc", "version": 1, "content": [{"type": "paragraph", "content": [{"type": "text", "text": "APPROVE DESIGN KAN-1 " + TARGET.commit_url}]}]}}]

    def issue_status(self, ticket):
        return self.status

    def transitions(self, ticket):
        return [{"id": "21", "to": {"name": "En curso"}}]

    def transition(self, ticket, transition_id):
        self.writes.append(transition_id)
        self.status = "En curso"


class StartApplyTests(unittest.TestCase):
    @patch("engineering_os.approval.resolve_design_target", return_value=TARGET)
    def test_authorized_run_transitions_once_and_retry_is_read_only(self, _):
        jira = FakeJira()
        self.assertEqual(start_apply(jira, "KAN-1", "repo", "nico", "En curso"), (TARGET, "10001", "moved to En curso"))
        self.assertEqual(start_apply(jira, "KAN-1", "repo", "nico", "En curso"), (TARGET, "10001", "already in En curso"))
        self.assertEqual(jira.writes, ["21"])

    @patch("engineering_os.approval.resolve_design_target", return_value=TARGET)
    def test_denied_approval_never_transitions(self, _):
        jira = FakeJira(approved=False)
        with self.assertRaisesRegex(ApprovalError, "no exact Jira approval"):
            start_apply(jira, "KAN-1", "repo", "nico", "En curso")
        self.assertEqual(jira.writes, [])

    @patch("engineering_os.approval.resolve_design_target", return_value=TARGET)
    def test_unavailable_transition_fails_closed(self, _):
        jira = FakeJira()
        jira.transitions = lambda ticket: []
        with self.assertRaisesRegex(ApprovalError, "unavailable"):
            start_apply(jira, "KAN-1", "repo", "nico", "En curso")
        self.assertEqual(jira.writes, [])

    @patch("engineering_os.approval.resolve_design_target", return_value=TARGET)
    def test_unconfirmed_transition_fails_closed(self, _):
        jira = FakeJira()
        jira.transition = lambda ticket, transition_id: jira.writes.append(transition_id)
        with self.assertRaisesRegex(ApprovalError, "could not be confirmed"):
            start_apply(jira, "KAN-1", "repo", "nico", "En curso")

    @patch("engineering_os.approval.resolve_design_target", return_value=TARGET)
    def test_transition_commits_then_timeout_retry_skips_write(self, _):
        jira = FakeJira()
        transition = jira.transition

        def committed_timeout(ticket, transition_id):
            transition(ticket, transition_id)
            raise ApprovalError("Jira request failed: network error")

        jira.transition = committed_timeout
        with self.assertRaisesRegex(ApprovalError, "network error"):
            start_apply(jira, "KAN-1", "repo", "nico", "En curso")
        jira.transition = transition
        self.assertEqual(start_apply(jira, "KAN-1", "repo", "nico", "En curso"), (TARGET, "10001", "already in En curso"))
        self.assertEqual(jira.writes, ["21"])


if __name__ == "__main__":
    unittest.main()
