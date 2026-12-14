# Proposal

## Why

The workflow needs a reproducible first step before it can safely act on a Jira ticket. A local ticket contract and design draft make the framing gate observable without requiring live credentials.

## What Changes

- Add a command that reads a ticket snapshot and rejects tickets without a clear expected result and acceptance criteria.
- Produce a reviewable Markdown design draft that preserves the ticket key, URL, result, and acceptance criteria.
- Provide a synthetic IoT ticket and a local verification path.

## Capabilities

### New Capabilities

- `ticket-design`: Validate a selected ticket and create a traceable design draft for human refinement.

### Modified Capabilities

None.

## Impact

Adds a Python standard-library CLI, synthetic fixtures, tests, and usage documentation. No Jira, GitHub, or Slack API calls occur in this change.
