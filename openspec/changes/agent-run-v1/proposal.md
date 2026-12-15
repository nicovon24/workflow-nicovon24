# Proposal

## Why

KAN-1 reached a reviewed PR through operator-driven steps, but those steps are not yet a repeatable Orca/Codex workflow. The existing CLI covers ticket intake, approval, and Jira PR feedback; the agent must coordinate implementation, GitHub, Slack, and evidence without bypassing the design gate or duplicating side effects.

## What Changes

- Add a repo-local Engineering OS skill for a manually selected Jira ticket and target repo.
- Add a `jira-start-apply` command that checks current live approval and confirms the in-progress Jira status before code changes.
- Define resumable stages from ticket intake through design approval, apply, verify, PR, Jira feedback, and Slack notification.
- Require a separate pre-PR reviewer and at most two correction rounds.
- Record actual commands, checks, messages, and links in a per-ticket run record.

## Capabilities

### New Capabilities

- `agent-run-v1`: Orca/Codex can execute and resume a ticket run while preserving human approval and merge gates.

### Modified Capabilities

None. Existing CLI commands remain the source of truth for their respective checks and Jira writes.
