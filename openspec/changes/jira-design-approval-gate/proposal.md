# Proposal

## Why

The design for IOT-101 now has a commit on the fictional IoT repository. The workflow needs an explicit, auditable Jira approval check before it can authorize implementation.

## What Changes

- Read Jira Cloud comments for a selected ticket using credentials held outside Git.
- Match an approval comment from the configured Jira account to the exact current design commit in the IoT repository.
- Fail closed when the comment, identity, branch revision, design file, or Jira request does not match.
- Report the matching comment ID and commit as approval evidence.

## Capabilities

### New Capabilities

- `design-approval`: Decide whether a versioned design is authorized by the designated Jira user.

### Modified Capabilities

None.

## Impact

Adds a read-only Jira Cloud REST adapter, Git branch checks, CLI command, synthetic API fixtures, tests, and setup documentation. This change does not implement apply or Jira status transitions.
