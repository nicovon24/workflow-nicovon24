# Design

## Context

The repository contains discovery documents and OpenSpec only. Jira and Slack credentials and the fictional IoT repository are not configured. See the proposal and `specs/ticket-design/spec.md` for the behavior contract.

## Goals / Non-Goals

**Goals:** A local command can exercise the ticket framing gate and create a draft suitable for later human refinement and versioning.

**Non-Goals:** Fetching live Jira tickets, generating a complete technical plan with an LLM, committing a design to the IoT repository, approval checks, apply, verify, or PR creation.

## Decisions

- Use a JSON ticket snapshot as the adapter-neutral input. A later Jira adapter can map API fields into this contract. This keeps the first behavior reproducible without credentials.
- Use a Python standard-library CLI and `unittest` so setup needs only Python 3.11+. The repository has no existing runtime conventions to preserve.
- Generate a Markdown **draft** with ticket facts and explicit fields for planned changes, risks, and checks. Do not invent implementation details from an ambiguous ticket.
- Refuse overwrite by default. An explicit `--replace` flag allows deliberate regeneration.

## Risks / Trade-offs

- Snapshot may differ from live Jira → future integration must capture source revision and fetch the selected ticket at run start.
- Draft is not a versioned approval artifact → a later slice must commit the refined design to a demo IoT branch and link that commit from Jira before apply.
