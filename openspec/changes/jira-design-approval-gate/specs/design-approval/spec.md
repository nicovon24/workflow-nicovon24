# Spec Delta

## Purpose

The design-approval capability allows implementation only after the designated Jira user has approved the exact design revision currently published for the ticket.

## ADDED Requirements

### Requirement: Identify the current design revision
The system SHALL identify the current remote `design/<ticket-key>` commit and SHALL require the local branch to match it and contain `designs/<ticket-key>.md` before checking approval.

#### Scenario: Current design revision
- **WHEN** the local and remote design branch point to the same commit containing the ticket design
- **THEN** that full commit SHA and URL are used as the approval target

#### Scenario: Design branch moved
- **WHEN** the remote design branch differs from the local revision
- **THEN** approval is denied until the revisions are reconciled

### Requirement: Require an exact Jira approval
The system SHALL authorize only a Jira comment whose author and update author match the configured approver account ID and whose complete text is `APPROVE DESIGN <ticket-key> <exact-commit-url>`. It SHALL search all comment pages.

#### Scenario: Correct author and revision
- **WHEN** the designated account posts the exact approval text for the current commit
- **THEN** the gate succeeds and reports the comment ID and commit SHA

#### Scenario: Wrong author
- **WHEN** another account posts the approval text
- **THEN** the gate denies approval

#### Scenario: Stale revision
- **WHEN** the designated account approved a different design commit
- **THEN** the gate denies approval for the current commit

#### Scenario: Later comment page
- **WHEN** the matching approval is on a later Jira comment page
- **THEN** the gate finds it before deciding

### Requirement: Fail closed without live evidence
The system SHALL deny approval when Jira credentials, the approver account ID, or a successful Jira response is unavailable. Synthetic fixtures SHALL NOT authorize a production apply run.

#### Scenario: Jira request fails
- **WHEN** Jira returns an error or malformed comment data
- **THEN** the gate exits unsuccessfully and does not report authorization
