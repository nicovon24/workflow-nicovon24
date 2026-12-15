"""Bind a Jira approval to the current design commit."""

from dataclasses import dataclass
import re
import subprocess
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit


KEY_PATTERN = re.compile(r"^[A-Z][A-Z0-9]+-[1-9][0-9]*$")
SHA_PATTERN = re.compile(r"^[0-9a-f]{40}$")


class ApprovalError(Exception):
    """Approval cannot be established from the available evidence."""


@dataclass(frozen=True)
class ApprovalTarget:
    ticket: str
    sha: str
    commit_url: str


def github_repo_url(remote_url: str) -> str:
    if remote_url.startswith("git@github.com:"):
        path = remote_url.removeprefix("git@github.com:")
    else:
        parsed = urlsplit(remote_url)
        if parsed.scheme != "https" or parsed.hostname != "github.com" or parsed.username or parsed.query or parsed.fragment:
            raise ApprovalError("origin must be a GitHub HTTPS or SSH repository")
        path = parsed.path.lstrip("/")
    path = path.removesuffix(".git").rstrip("/")
    parts = path.split("/")
    if len(parts) != 2 or not all(re.fullmatch(r"[A-Za-z0-9_.-]+", part) for part in parts):
        raise ApprovalError("origin must identify a GitHub owner and repository")
    return f"https://github.com/{parts[0]}/{parts[1]}"


def target_from_refs(ticket: str, local_sha: str, remote_sha: str, remote_url: str, has_design: bool) -> ApprovalTarget:
    if not KEY_PATTERN.fullmatch(ticket):
        raise ApprovalError("invalid Jira ticket key")
    if not SHA_PATTERN.fullmatch(local_sha) or not SHA_PATTERN.fullmatch(remote_sha):
        raise ApprovalError("invalid design commit SHA")
    if local_sha != remote_sha:
        raise ApprovalError("local and remote design branches differ; fetch or publish the current revision")
    if not has_design:
        raise ApprovalError(f"designs/{ticket}.md is not present in the design commit")
    return ApprovalTarget(ticket, local_sha, f"{github_repo_url(remote_url)}/commit/{local_sha}")


def git(repo: Path, *args: str) -> str:
    try:
        result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        raise ApprovalError("Git command could not complete") from None
    if result.returncode:
        raise ApprovalError(f"Git command failed: {' '.join(args[:2])}")
    return result.stdout.strip()


def resolve_design_target(repo: Path, ticket: str) -> ApprovalTarget:
    if not KEY_PATTERN.fullmatch(ticket):
        raise ApprovalError("invalid Jira ticket key")
    ref = f"refs/heads/design/{ticket}"
    local_sha = git(repo, "rev-parse", "--verify", ref)
    remote_line = git(repo, "ls-remote", "--exit-code", "origin", ref)
    remote_sha = remote_line.split()[0] if remote_line else ""
    remote_url = git(repo, "remote", "get-url", "origin")
    try:
        kind = git(repo, "cat-file", "-t", f"{local_sha}:designs/{ticket}.md")
        has_design = kind == "blob"
    except ApprovalError:
        has_design = False
    return target_from_refs(ticket, local_sha, remote_sha, remote_url, has_design)


def approval_text(target: ApprovalTarget) -> str:
    return f"APPROVE DESIGN {target.ticket} {target.commit_url}"


def start_apply(jira, ticket: str, repo: Path, approver: str, status_name: str) -> tuple[ApprovalTarget, str, str]:
    """Authorize the current remote design and confirm Jira's in-progress status."""
    if not approver:
        raise ApprovalError("JIRA_APPROVER_ACCOUNT_ID is required")
    if not isinstance(status_name, str) or not status_name.strip() or status_name != status_name.strip() or any(char in status_name for char in "\r\n"):
        raise ApprovalError("in-progress status must be a nonempty single line")
    target = resolve_design_target(repo, ticket)
    comment_id = evaluate_approval(jira.comments(ticket), approver, target)
    if not comment_id:
        raise ApprovalError("no exact Jira approval from the designated account for the current design commit")

    if jira.issue_status(ticket) == status_name:
        return target, comment_id, f"already in {status_name}"
    matches = [item.get("id") for item in jira.transitions(ticket)
               if isinstance(item.get("to"), dict) and item["to"].get("name") == status_name and isinstance(item.get("id"), str)]
    if len(matches) != 1:
        raise ApprovalError(f"Jira transition to {status_name} is unavailable or ambiguous")
    jira.transition(ticket, matches[0])
    if jira.issue_status(ticket) != status_name:
        raise ApprovalError("Jira in-progress status could not be confirmed")
    return target, comment_id, f"moved to {status_name}"


def adf_plain_text(body: object) -> str | None:
    if not isinstance(body, dict) or body.get("type") != "doc":
        return None
    blocks = body.get("content")
    if not isinstance(blocks, list) or len(blocks) != 1:
        return None
    paragraph = blocks[0]
    if not isinstance(paragraph, dict) or paragraph.get("type") != "paragraph":
        return None
    nodes = paragraph.get("content")
    if not isinstance(nodes, list) or not nodes:
        return None
    parts = []
    for node in nodes:
        if not isinstance(node, dict):
            return None
        if node.get("type") == "text" and isinstance(node.get("text"), str):
            parts.append(node["text"])
        elif node.get("type") == "inlineCard" and isinstance(node.get("attrs"), dict) and isinstance(node["attrs"].get("url"), str):
            parts.append(node["attrs"]["url"])
        else:
            return None
    return "".join(parts)


def collect_comments(fetch_page: Callable[[int, int], object], page_size: int = 100) -> list[dict]:
    if page_size < 1:
        raise ApprovalError("invalid page size")
    comments: list[dict] = []
    start = 0
    while True:
        page = fetch_page(start, page_size)
        if not isinstance(page, dict):
            raise ApprovalError("Jira returned malformed comment pagination")
        batch = page.get("comments")
        total = page.get("total")
        if page.get("startAt") != start or not isinstance(total, int) or total < 0 or not isinstance(batch, list) or any(not isinstance(item, dict) for item in batch):
            raise ApprovalError("Jira returned malformed comment pagination")
        comments.extend(batch)
        start += len(batch)
        if start >= total:
            return comments
        if not batch:
            raise ApprovalError("Jira returned an incomplete comment page")


def evaluate_approval(comments: list[dict], approver_account_id: str, target: ApprovalTarget) -> str | None:
    if not approver_account_id:
        raise ApprovalError("JIRA_APPROVER_ACCOUNT_ID is required")
    expected = approval_text(target)
    for item in comments:
        author = item.get("author")
        editor = item.get("updateAuthor")
        if not isinstance(author, dict) or not isinstance(editor, dict):
            continue
        if author.get("accountId") != approver_account_id or editor.get("accountId") != approver_account_id:
            continue
        if adf_plain_text(item.get("body")) == expected and isinstance(item.get("id"), str):
            return item["id"]
    return None
