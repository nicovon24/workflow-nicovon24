# Design

## Context

The existing `design` command accepts a JSON ticket snapshot, validates it, and writes a draft. `JiraClient` already authenticates for read-only comments and `myself`. The KAN-1 description is Jira ADF with an outcome paragraph, a criteria label followed by an ordered list, and an optional constraints paragraph.

## Goals / Non-Goals

**Goals:** Read the selected issue, extract the v1 description template, reuse validation and rendering, and protect existing drafts.

**Non-Goals:** Editing Jira, committing or publishing the draft, inferring criteria from unstructured prose, or authorizing apply.

## Decisions

- Add a read-only issue method to `JiraClient` requesting only summary and description. The issue key is checked against the requested key, and its URL is built from the configured site.
- Parse ADF into plain text for the v1 template: a paragraph containing `Resultado esperado:`, a `Criterios de aceptación:` label followed by a bullet or ordered list, and optional `Restricciones:` text. Unsupported content in a required section is rejected instead of silently discarded.
- Reuse `validate_ticket` and `render_design`. Refactor the current file writer so both the JSON sample command and live Jira command obey the same no-overwrite rule.
- Keep the new `jira-design` command live-only. Tests use pure parser fixtures and a mocked Jira client; no fixture switch is exposed by the production CLI.

## Risks / Trade-offs

- Teams format descriptions differently -> the v1 parser rejects unmatched layouts and asks for a complete ticket instead of guessing.
- Jira ADF can contain rich nodes -> only text paragraphs and list items are accepted in required sections; future formats can be added with tests.
- Jira authentication or visibility can fail -> no draft is written, and the sanitized Jira error is reported.
