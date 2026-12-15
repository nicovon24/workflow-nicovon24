# Spec Delta

## ADDED Requirements

### Requirement: Start from one selected issue

The agent-run workflow SHALL accept a user-selected Jira ticket and target repository and SHALL stop before publishing a design when the ticket framing command rejects the issue.

#### Scenario: Incomplete ticket

- **WHEN** the issue lacks an expected outcome or acceptance criteria
- **THEN** the run reports the missing framing and does not publish or apply a design

### Requirement: Enforce exact design approval

The workflow SHALL require a live approval check for the current remote design commit and a confirmed in-progress Jira status immediately before apply. The agent SHALL NOT author the human approval comment.

#### Scenario: Approval absent or stale

- **WHEN** the live approval check inside `jira-start-apply` denies the current revision
- **THEN** the workflow does not implement or create a PR

#### Scenario: Approval exists but status transition fails

- **WHEN** the selected in-progress status is unavailable or Jira does not confirm the transition
- **THEN** the workflow does not implement or create a PR

### Requirement: Verify before PR

The workflow SHALL run relevant target-repository checks and a diff review against the ticket, then obtain findings from a separate agent before creating a ready-for-review PR. It SHALL allow no more than two automatic correction rounds.

#### Scenario: Blocking review finding persists

- **WHEN** a blocking finding remains after two correction rounds
- **THEN** the workflow stops before PR creation and asks for human intervention

### Requirement: Resume external feedback without duplicate PR or notice

The workflow SHALL inspect remote state before PR creation and before retrying Jira or Slack feedback, and SHALL leave the PR for human merge.

#### Scenario: Feedback failure after PR creation

- **WHEN** the PR exists but Jira or Slack feedback fails
- **THEN** the workflow preserves the PR and retries only the missing feedback action after checking remote state
