"""Publish PR-ready evidence to Jira with safe retry behavior."""

import re
from urllib.parse import urlsplit

from engineering_os.approval import ApprovalError, KEY_PATTERN, adf_plain_text


def valid_pr_url(value: str) -> bool:
    if not isinstance(value, str) or any(character.isspace() or ord(character) < 32 or ord(character) == 127 for character in value):
        return False
    try:
        url = urlsplit(value)
        return (
            url.scheme == "https"
            and url.hostname == "github.com"
            and not url.username
            and not url.password
            and not url.port
            and not url.query
            and not url.fragment
            and re.fullmatch(r"/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/pull/[1-9][0-9]*", url.path) is not None
        )
    except ValueError:
        return False


def sync_pr_feedback(jira, ticket: str, pr_url: str, verify_summary: str, review_status: str) -> list[str]:
    if not KEY_PATTERN.fullmatch(ticket):
        raise ApprovalError("invalid Jira ticket key")
    if not valid_pr_url(pr_url):
        raise ApprovalError("invalid GitHub pull request URL")
    summary = verify_summary.strip()
    if not summary or "\n" in summary or "\r" in summary:
        raise ApprovalError("verify summary must be a nonempty single line")
    status_name = review_status.strip()
    if not status_name:
        raise ApprovalError("review status is required")

    pr_text = f"PR ready for human review: {pr_url}"
    verify_text = f"Verify: {summary}"
    existing = {adf_plain_text(item.get("body")) for item in jira.comments(ticket)}
    actions = []
    if pr_text in existing:
        actions.append("PR link already present")
    else:
        jira.add_comment(ticket, pr_text)
        actions.append("posted PR link")
    if verify_text in existing:
        actions.append("verify summary already present")
    else:
        jira.add_comment(ticket, verify_text)
        actions.append("posted verify summary")

    if jira.issue_status(ticket) == status_name:
        actions.append("already in review")
    else:
        transitions = jira.transitions(ticket)
        matches = [item["id"] for item in transitions if isinstance(item.get("to"), dict) and item["to"].get("name") == status_name and isinstance(item.get("id"), str)]
        if len(matches) != 1:
            raise ApprovalError(f"Jira transition to {status_name} is unavailable or ambiguous")
        jira.transition(ticket, matches[0])
        actions.append("moved to review")

    confirmed = {adf_plain_text(item.get("body")) for item in jira.comments(ticket)}
    if pr_text not in confirmed or verify_text not in confirmed or jira.issue_status(ticket) != status_name:
        raise ApprovalError("Jira PR feedback could not be confirmed")
    return actions
