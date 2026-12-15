# Design

## Context

`engineering-os-iot-demo` has a public `design/IOT-101` branch and a committed design. The existing workflow CLI validates ticket snapshots but has no Jira adapter. The user supplied `nicovon24.atlassian.net` and `IOT-101`; no Jira authentication is configured in this session.

## Goals / Non-Goals

**Goals:** A read-only, fail-closed approval command that binds a Jira comment to the current remote design commit and exact Jira account ID.

**Non-Goals:** Posting an approval for the user, changing Jira status, implementing IOT-101, or accepting fixture data as live authorization.

## Decisions

- Use Jira Cloud REST v3 `GET /issue/{key}/comment` with `startAt` and `maxResults`; comments use Atlassian Document Format. A small standard-library adapter keeps dependency setup unchanged.
- Require a single-line exact approval comment: `APPROVE DESIGN IOT-101 https://github.com/nicovon24/engineering-os-iot-demo/commit/<40-character-sha>`. Exact text avoids accidental matches inside quotes or discussions.
- Compare `author.accountId` and `updateAuthor.accountId` to the configured ID. Display names are not stable identifiers.
- Derive the commit URL from the GitHub `origin` remote and compare the local branch with `git ls-remote` before reading Jira. A new design commit invalidates the old approval.
- Read `JIRA_EMAIL`, `JIRA_API_TOKEN`, and `JIRA_APPROVER_ACCOUNT_ID` from environment variables. Never print or persist the token. A `jira-whoami` command can display the authenticated account ID for setup.
- Keep evaluation as a pure function for synthetic tests; the production CLI has no fixture override.

## Risks / Trade-offs

- Jira may hide a private ticket from the current credentials → deny and report the HTTP status without claiming the ticket is absent.
- Comments can be edited → require both author and update author to match the designated account.
- A network failure is indistinguishable from a missing approval for authorization purposes → deny; the operator can retry later.
- This command authorizes a future apply step but cannot itself enforce behavior in a not-yet-implemented apply command → the apply slice must call this gate immediately before changing code.
