# Proposal

## Why

The KAN-1 pilot required a person to copy the Jira issue into a JSON snapshot before design. The workflow should read the selected live issue and reject incomplete framing before creating a draft.

## What Changes

- Add a `jira-design` command that reads an issue from the configured Jira Cloud site.
- Extract the issue summary, expected outcome, acceptance criteria, and optional constraints from the description.
- Reuse the existing ticket validation and design renderer; do not create a draft when framing is incomplete or Jira is unavailable.
- Preserve existing drafts unless `--replace` is explicit.

## Capabilities

### New Capabilities

- `jira-ticket-intake`: Convert a selected Jira issue into a validated design input.

### Modified Capabilities

None.

## Impact

`engineering_os/jira.py`, a focused Jira description parser, the CLI, tests, and usage docs. It uses the existing environment-based Jira authentication and introduces no dependency or external write.
