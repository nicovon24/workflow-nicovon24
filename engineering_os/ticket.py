"""Extract the v1 framing fields from a Jira Cloud issue description."""

import re
import unicodedata


class IssueFormatError(Exception):
    """A Jira issue cannot safely supply the required design fields."""


def normalized_label(text: str) -> str:
    plain = "".join(character for character in unicodedata.normalize("NFD", text.casefold()) if unicodedata.category(character) != "Mn")
    return plain.strip().removesuffix(":").strip()


def paragraph_text(block: object) -> str | None:
    if not isinstance(block, dict) or block.get("type") not in ("paragraph", "heading"):
        return None
    content = block.get("content")
    if not isinstance(content, list):
        return None
    parts = []
    for node in content:
        if not isinstance(node, dict):
            return None
        if node.get("type") == "text" and isinstance(node.get("text"), str):
            parts.append(node["text"])
        elif node.get("type") == "hardBreak":
            parts.append(" ")
        else:
            return None
    return "".join(parts).strip()


def criteria_from_list(block: object) -> list[str]:
    if not isinstance(block, dict) or block.get("type") not in ("orderedList", "bulletList") or not isinstance(block.get("content"), list):
        raise IssueFormatError("ticket criteria are missing or unreadable")
    criteria = []
    for item in block["content"]:
        if not isinstance(item, dict) or item.get("type") != "listItem" or not isinstance(item.get("content"), list):
            raise IssueFormatError("ticket criteria are unreadable")
        parts = [paragraph_text(child) for child in item["content"]]
        if not parts or any(part is None for part in parts):
            raise IssueFormatError("ticket criteria are unreadable")
        criterion = " ".join(parts).strip()
        if not criterion:
            raise IssueFormatError("ticket criteria must be nonempty")
        criteria.append(criterion)
    if not criteria:
        raise IssueFormatError("ticket criteria are missing")
    return criteria


def ticket_from_issue(issue: object, site_url: str, requested_key: str) -> dict:
    if not isinstance(issue, dict) or issue.get("key") != requested_key:
        raise IssueFormatError("Jira issue key does not match the requested key")
    fields = issue.get("fields")
    if not isinstance(fields, dict):
        raise IssueFormatError("Jira issue fields are unreadable")
    description = fields.get("description")
    if not isinstance(description, dict) or description.get("type") != "doc" or not isinstance(description.get("content"), list):
        raise IssueFormatError("ticket outcome and criteria are missing or unreadable")

    blocks = description["content"]
    outcome = None
    criteria = None
    constraints = []
    for index, block in enumerate(blocks):
        text = paragraph_text(block)
        if text is None:
            continue
        match = re.search(r"resultado esperado\s*:", text, re.IGNORECASE)
        if match:
            outcome = text[match.end():].strip()
        label = normalized_label(text)
        if label == "criterios de aceptacion":
            criteria = criteria_from_list(blocks[index + 1] if index + 1 < len(blocks) else None)
        if label.startswith("restricciones:") or label == "restricciones":
            value = text.partition(":")[2].strip()
            if value:
                constraints.append(value)
    if not outcome:
        raise IssueFormatError("ticket outcome is missing or unreadable")
    if not criteria:
        raise IssueFormatError("ticket criteria are missing or unreadable")
    return {
        "key": requested_key,
        "url": f"{site_url.rstrip('/')}/browse/{requested_key}",
        "summary": fields.get("summary"),
        "outcome": outcome,
        "acceptance_criteria": criteria,
        "constraints": constraints,
    }
