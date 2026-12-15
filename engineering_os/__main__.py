"""Run the local ticket-to-design workflow."""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from engineering_os.approval import ApprovalError, approval_text, evaluate_approval, resolve_design_target, start_apply
from engineering_os.feedback import sync_pr_feedback
from engineering_os.jira import JiraClient
from engineering_os.ticket import IssueFormatError, ticket_from_issue


KEY_PATTERN = re.compile(r"^[A-Z][A-Z0-9]+-[1-9][0-9]*$")


def nonempty_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def valid_https_url(value: object) -> bool:
    if not nonempty_text(value):
        return False
    try:
        parts = urlsplit(value)
        return parts.scheme == "https" and bool(parts.hostname)
    except ValueError:
        return False


def validate_ticket(ticket: object) -> list[str]:
    if not isinstance(ticket, dict):
        return ["ticket must be a JSON object"]

    errors = []
    key = ticket.get("key")
    if not nonempty_text(key) or not KEY_PATTERN.fullmatch(key):
        errors.append("key must be a Jira-style key such as IOT-101")
    url = ticket.get("url")
    if not valid_https_url(url):
        errors.append("url must be an HTTPS link")
    for field in ("summary", "outcome"):
        if not nonempty_text(ticket.get(field)):
            errors.append(f"{field} is required")
    criteria = ticket.get("acceptance_criteria")
    if not isinstance(criteria, list) or not criteria or any(not nonempty_text(item) for item in criteria):
        errors.append("acceptance_criteria must contain at least one nonempty item")
    constraints = ticket.get("constraints", [])
    if not isinstance(constraints, list) or any(not nonempty_text(item) for item in constraints):
        errors.append("constraints must be a list of nonempty items")
    return errors


def markdown_text(value: str) -> str:
    """Keep ticket text from creating extra headings or checklist items."""
    return re.sub(r"\s+", " ", value.strip()).replace("\\", "\\\\").replace("`", "\\`")


def render_design(ticket: dict) -> str:
    criteria = "\n".join(f"{index}. {markdown_text(item)}" for index, item in enumerate(ticket["acceptance_criteria"], 1))
    constraints = ticket.get("constraints", [])
    constraint_lines = "\n".join(f"- {markdown_text(item)}" for item in constraints) if constraints else "- None stated in the ticket."
    return f"""# Design draft: {ticket['key']} — {markdown_text(ticket['summary'])}

**Status:** DRAFT — Human refinement required before Jira approval or apply.
**Source ticket:** {ticket['key']} ({ticket['url']})

## Expected outcome

{markdown_text(ticket['outcome'])}

## Acceptance criteria

{criteria}

## Constraints

{constraint_lines}

## Planned changes

Human refinement required: identify the target repository, files, behavior, and implementation approach.

## Risks and trade-offs

Human refinement required: record domain, security, data, and rollout risks.

## Verification plan

Human refinement required: map each acceptance criterion to tests and repository checks.

## Approval record

This draft does not authorize apply. Commit a refined design revision to the fictional IoT repository and approve its exact commit with a comment from Nicolás's Jira account before apply.
"""


def design(ticket_path: Path, output_path: Path, replace: bool) -> int:
    try:
        ticket = json.loads(ticket_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print(f"Cannot read ticket: {error}", file=sys.stderr)
        return 2

    if ticket_path.resolve() == output_path.resolve():
        print("Ticket and output paths must differ", file=sys.stderr)
        return 2
    return write_design(ticket, output_path, replace)


def write_design(ticket: dict, output_path: Path, replace: bool) -> int:
    errors = validate_ticket(ticket)
    if errors:
        print("Ticket is incomplete; complete it before design:\n- " + "\n- ".join(errors), file=sys.stderr)
        return 2

    if output_path.exists() and not replace:
        print(f"Design already exists: {output_path}. Use --replace to regenerate it.", file=sys.stderr)
        return 2

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if replace:
            output_path.write_text(render_design(ticket), encoding="utf-8")
        else:
            with output_path.open("x", encoding="utf-8", newline="\n") as output:
                output.write(render_design(ticket))
    except OSError as error:
        print(f"Cannot write design: {error}", file=sys.stderr)
        return 2

    print(f"Design draft created: {output_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Engineering OS local workflow")
    commands = parser.add_subparsers(dest="command", required=True)
    design_command = commands.add_parser("design", help="validate a ticket snapshot and create a design draft")
    design_command.add_argument("--ticket", type=Path, required=True)
    design_command.add_argument("--out", type=Path, required=True)
    design_command.add_argument("--replace", action="store_true", help="replace an existing draft deliberately")
    jira_design_command = commands.add_parser("jira-design", help="read a live Jira issue and create a design draft")
    jira_design_command.add_argument("--key", required=True)
    jira_design_command.add_argument("--out", type=Path, required=True)
    jira_design_command.add_argument("--replace", action="store_true", help="replace an existing draft deliberately")
    jira_design_command.add_argument("--site", default=os.getenv("JIRA_SITE_URL", "https://nicovon24.atlassian.net"))
    target_command = commands.add_parser("approval-target", help="print the exact Jira approval comment for a published design")
    target_command.add_argument("--ticket", required=True)
    target_command.add_argument("--repo", type=Path, required=True)
    approval_command = commands.add_parser("check-approval", help="read Jira and check the exact design approval")
    approval_command.add_argument("--ticket", required=True)
    approval_command.add_argument("--repo", type=Path, required=True)
    approval_command.add_argument("--site", default=os.getenv("JIRA_SITE_URL", "https://nicovon24.atlassian.net"))
    start_command = commands.add_parser("jira-start-apply", help="confirm live design approval and move Jira to an in-progress status")
    start_command.add_argument("--ticket", required=True)
    start_command.add_argument("--repo", type=Path, required=True)
    start_command.add_argument("--status", required=True)
    start_command.add_argument("--site", default=os.getenv("JIRA_SITE_URL", "https://nicovon24.atlassian.net"))
    feedback_command = commands.add_parser("jira-pr-ready", help="post PR and verify evidence to Jira without duplicate retries")
    feedback_command.add_argument("--ticket", required=True)
    feedback_command.add_argument("--pr-url", required=True)
    feedback_command.add_argument("--verify-summary", required=True)
    feedback_command.add_argument("--review-status", required=True)
    feedback_command.add_argument("--site", default=os.getenv("JIRA_SITE_URL", "https://nicovon24.atlassian.net"))
    whoami_command = commands.add_parser("jira-whoami", help="show the authenticated Jira account ID")
    whoami_command.add_argument("--site", default=os.getenv("JIRA_SITE_URL", "https://nicovon24.atlassian.net"))
    args = parser.parse_args()
    if args.command == "design":
        return design(args.ticket, args.out, args.replace)
    try:
        if args.command == "approval-target":
            target = resolve_design_target(args.repo, args.ticket)
            print(approval_text(target))
            return 0
        email = os.getenv("JIRA_EMAIL", "")
        token = os.getenv("JIRA_API_TOKEN", "")
        jira = JiraClient(args.site, email, token)
        if args.command == "jira-design":
            if not KEY_PATTERN.fullmatch(args.key):
                raise IssueFormatError("invalid Jira ticket key")
            ticket = ticket_from_issue(jira.issue(args.key), jira.site_url, args.key)
            return write_design(ticket, args.out, args.replace)
        if args.command == "jira-whoami":
            print(jira.whoami())
            return 0
        if args.command == "jira-pr-ready":
            actions = sync_pr_feedback(jira, args.ticket, args.pr_url, args.verify_summary, args.review_status)
            print(f"SYNCED {args.ticket}: " + "; ".join(actions))
            return 0
        approver = os.getenv("JIRA_APPROVER_ACCOUNT_ID", "")
        if not approver:
            raise ApprovalError("JIRA_APPROVER_ACCOUNT_ID is required")
        if args.command == "jira-start-apply":
            target, comment_id, action = start_apply(jira, args.ticket, args.repo, approver, args.status)
            print(f"AUTHORIZED {target.ticket} design={target.sha} jira_comment={comment_id}; {action}")
            return 0
        target = resolve_design_target(args.repo, args.ticket)
        comment_id = evaluate_approval(jira.comments(args.ticket), approver, target)
        if not comment_id:
            raise ApprovalError("no exact Jira approval from the designated account for the current design commit")
        print(f"AUTHORIZED {target.ticket} design={target.sha} jira_comment={comment_id}")
        return 0
    except (ApprovalError, IssueFormatError) as error:
        print(f"DENIED: {error}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
