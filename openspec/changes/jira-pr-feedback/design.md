# Design

## Context

The KAN-1 pilot posted two one-line Jira comments and transitioned to `En revisión` manually. `JiraClient` already reads comments with pagination and handles API errors without exposing credentials.

## Goals / Non-Goals

**Goals:** Idempotent Jira feedback for an existing, verified PR, including status transition and safe retry after a partial failure.

**Non-Goals:** Creating the PR, running verify, merging, or sending Slack messages.

## Decisions

- Accept `--ticket`, `--pr-url`, `--verify-summary`, and `--review-status`. Validate them before Jira writes. The caller is responsible for supplying a verified PR and summary.
- Use exact, single-paragraph comment texts: `PR ready for human review: <url>` and `Verify: <summary>`. This also recognizes the KAN-1 pilot comments. Read all comments first and post only missing exact texts.
- Read the current issue status and available transitions. Match the target status against each transition's destination name, then use Jira's returned transition ID. Re-read status after the POST before reporting success.
- Add a small POST helper to `JiraClient`; support JSON responses for comments and empty 204 responses for transitions. Sanitize errors as the GET helper does.

## Risks / Trade-offs

- Jira may commit a POST but the client may time out -> the command exits with an error; the next invocation reads comments/status again and skips completed actions.
- Two concurrent invocations can race and post duplicates -> v1 assumes a single operator run per ticket. A later durable runner can add a per-ticket lock.
- A changed verify summary is a new exact comment -> the operator should retry with the same evidence for the same PR; revised evidence can be posted deliberately.
