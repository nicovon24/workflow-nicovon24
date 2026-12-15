# Proposal

## Why

The KAN-1 pilot updated Jira manually after its PR was ready. The workflow needs a repeatable action that posts the PR link and verify summary, moves the issue to review, and safely resumes after partial failures.

## What Changes

- Add a `jira-pr-ready` command for a known PR URL and verification summary.
- Post the PR link and verify summary to the selected Jira issue only if the exact comments are absent.
- Move the issue to a named review status only if it is not already there.
- On retry, re-read Jira and perform only missing actions; report failures without touching the PR.

## Capabilities

### New Capabilities

- `jira-pr-feedback`: Publish verified PR evidence and review status to Jira without duplicate retries.

### Modified Capabilities

None.

## Impact

Jira write adapter, CLI, focused tests, and run instructions. The command uses environment-based Jira authentication and does not create or merge a GitHub PR.
