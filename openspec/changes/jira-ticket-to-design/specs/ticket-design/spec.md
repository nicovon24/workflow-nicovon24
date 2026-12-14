# Spec Delta

## Purpose

The ticket-design capability prevents implementation of unclear requests and gives a human a traceable draft to refine before approval.

## ADDED Requirements

### Requirement: Reject an incomplete ticket
The system SHALL reject a selected ticket that lacks a valid key, HTTPS link, summary, expected outcome, or at least one nonempty acceptance criterion. It SHALL report the missing fields and SHALL NOT create a design file.

#### Scenario: Missing outcome
- **WHEN** a ticket has no expected outcome
- **THEN** the command exits unsuccessfully, identifies the missing outcome, and creates no design file

#### Scenario: Missing acceptance criteria
- **WHEN** a ticket has no nonempty acceptance criteria
- **THEN** the command exits unsuccessfully, identifies the missing criteria, and creates no design file

### Requirement: Create a traceable design draft
The system SHALL produce a design draft from a valid ticket that identifies the ticket key and URL, states the expected outcome, and lists every acceptance criterion. The output SHALL clearly require human technical refinement before approval.

#### Scenario: Complete IoT ticket
- **WHEN** a complete synthetic IoT ticket is selected with an output path that does not exist
- **THEN** a Markdown design draft is created at that path with its source and acceptance criteria

### Requirement: Preserve existing design work
The system SHALL refuse to overwrite an existing design path unless the operator explicitly requests replacement.

#### Scenario: Existing design
- **WHEN** the output path already exists and replacement was not requested
- **THEN** the command exits unsuccessfully without changing the existing file
