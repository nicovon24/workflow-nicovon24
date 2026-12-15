# Spec Delta

## Purpose

Allows an operator to select a live Jira Cloud issue as the source of a design draft while rejecting tickets that do not define the expected result and acceptance criteria.

## ADDED Requirements

### Requirement: Read a selected live issue
The system SHALL fetch the requested Jira issue using the configured site and credentials and SHALL include its key, URL, summary, outcome, acceptance criteria, and optional constraints in the design input.

#### Scenario: Complete issue
- **WHEN** a selected issue has a summary, expected outcome, and at least one nonempty acceptance criterion
- **THEN** the system creates a traceable design draft from those live fields

### Requirement: Stop before design for incomplete framing
The system SHALL reject an issue with missing or unreadable outcome or acceptance criteria and SHALL leave the requested design output absent.

#### Scenario: Missing outcome
- **WHEN** the issue description has no nonempty expected outcome
- **THEN** the command exits unsuccessfully without creating a design draft

#### Scenario: Missing criteria
- **WHEN** the issue description has no nonempty acceptance criteria
- **THEN** the command exits unsuccessfully without creating a design draft

#### Scenario: Jira unavailable
- **WHEN** the issue is unavailable or Jira returns an error
- **THEN** the command exits unsuccessfully without creating a design draft

### Requirement: Preserve an existing design draft
The system SHALL refuse to overwrite an existing design draft unless the operator explicitly requests replacement.

#### Scenario: Output exists
- **WHEN** the requested output path already contains a draft and replacement was not requested
- **THEN** the command exits unsuccessfully and preserves that file
