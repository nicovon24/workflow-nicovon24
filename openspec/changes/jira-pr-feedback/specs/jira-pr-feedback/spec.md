# Spec Delta

## Purpose

Keeps a Jira issue aligned with a verified GitHub pull request while allowing a failed Jira update to be retried without duplicate comments or transitions.

## ADDED Requirements

### Requirement: Publish PR and verification evidence
The system SHALL post the given GitHub PR URL and nonempty verification summary as separate Jira comments on the selected issue.

#### Scenario: First publication
- **WHEN** neither evidence comment exists on the selected issue
- **THEN** the system posts one PR link comment and one verification summary comment

#### Scenario: Retry after one comment succeeded
- **WHEN** the PR link comment exists but the verification summary does not
- **THEN** the system posts only the missing summary comment

#### Scenario: Repeated publication
- **WHEN** both exact comments already exist
- **THEN** the system posts no duplicate comments

### Requirement: Move issue to review
The system SHALL move the issue to the operator-selected review status when a matching transition is available and SHALL leave it unchanged when already in that status.

#### Scenario: Review transition available
- **WHEN** the issue is in another status and Jira offers a transition to the selected review status
- **THEN** the system performs that transition

#### Scenario: Already in review
- **WHEN** the issue is already in the selected review status
- **THEN** the system performs no transition

#### Scenario: Transition unavailable
- **WHEN** Jira offers no transition to the selected review status
- **THEN** the command fails and reports the missing transition without inventing a status change

### Requirement: Fail closed on invalid input or Jira errors
The system SHALL reject an invalid PR URL, empty verification summary, unavailable issue, or Jira request failure and SHALL never report a successful sync without confirming the issue's resulting state.

#### Scenario: Invalid evidence input
- **WHEN** the PR URL is not a GitHub pull request URL or the verification summary is blank
- **THEN** the command fails before writing to Jira

#### Scenario: Jira write fails
- **WHEN** a Jira comment or transition request fails
- **THEN** the command fails; a later invocation can re-read Jira and retry only missing actions
