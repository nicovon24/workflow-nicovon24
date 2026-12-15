# Engineering OS discovery

Status: product decisions recorded. The IoT demo, live Jira intake and approval gate, gated Jira start of apply, and idempotent Jira PR feedback are implemented. The KAN-1 pilot completed through direct operator actions. A repo-local Orca/Codex skill guided a fresh KAN-2 run through design, live approval check, apply, verify, independent review, PR, Jira feedback, and Slack notice. Nicolás approved in chat and delegated posting the exact Jira comment to the agent; see the [KAN-2 run record](runs/KAN-2.md). Both target PRs await human merge decisions.

## Objective

Build `workflow-nicovon24` as a fresh project. Reuse only useful contracts or utilities from the previous harness after testing them. The first complete demonstration runs against a separate fictional IoT application repository.

## Confirmed decisions

| Topic | Decision |
| --- | --- |
| Start | A person selects a Jira ticket and launches the run from Orca/Codex. |
| Framing gate | If the ticket does not define the expected result clearly, stop before design and ask for the ticket to be completed. |
| Design gate | Apply waits for explicit human review and approval of the design. |
| Approval signal | An authorized person posts a Jira comment approving a specific design revision; the workflow then changes the ticket status. |
| Approver | Only Nicolás's Jira account may approve the design in v1. |
| Design revision | Store the design on a branch in the fictional IoT repository; the Jira approval comment links to its exact commit. |
| Pilot | Use a fictional IoT repository created for the demo. |
| Pull request | After successful verification, create a GitHub PR ready for review automatically. |
| Merge | Only a human reviewer merges the PR. |
| Jira feedback | Update ticket status and post the PR link and verification summary. |
| Verify gate | Run relevant tests and repository checks, then review the diff against ticket acceptance before opening the PR. |
| Pre PR reviewer | A separate agent reviews the diff against the ticket. Findings must be backed by verifiable evidence. |
| Fix cycle | Allow at most two automatic fix and reverify rounds for pre PR findings; then request human intervention. |
| Slack | Send one notification when the PR is ready; report failures separately. |
| Partial integration failure | If the PR exists but Jira or Slack fails, keep the PR and retry only the failed action without creating a duplicate. |
| Agent runtime | Orca/Codex handles agent execution and configuration. |
| Prior project | Keep `harness-nicovon24` as a reference; archive it after this project is functional and important references are recorded. |

## Proposed first scenario

A fictional IoT operator needs a list of devices with active alarms. The ticket describes the visible fields and what happens when an alarm resolves. The demo uses synthetic data and a repository made for this scenario. The two acceptance criteria are recorded in the pilot Jira ticket.

The Jira Cloud site is `nicovon24.atlassian.net`. The NicoTest project has key `KAN`, and the pilot ticket is [KAN-1](https://nicovon24.atlassian.net/browse/KAN-1). Its outcome and acceptance criteria, and the approving user's account ID, were verified through authenticated Jira requests. A design revision is committed in the [IoT demo repository](https://github.com/nicovon24/engineering-os-iot-demo/tree/design/KAN-1) and approved with Jira comment `10001`. The [pilot run record](runs/KAN-1.md) links the implementation, verification evidence, and PR.

## Questions still open

- How should automation use a Jira identity distinct from the designated human approver? KAN-2 showed that a comment posted by the agent with the approver's token passes the current account-ID and commit check. The user's approval was explicit in chat, but Jira alone cannot prove the comment was entered by a person.
- Should later workflow runs reuse `#new-channel` for PR-ready notices, or choose a channel per run?
- Which Jira status transitions are required, and how are failed or repeated sends handled?
- What failure and retry policy applies when apply, verify, Jira, Slack, or GitHub fails?
- Which reviewer findings block PR creation?

## Documentation path

The first slice is tracked in [`jira-ticket-to-design`](../openspec/changes/jira-ticket-to-design/); the approval gate is tracked in [`jira-design-approval-gate`](../openspec/changes/jira-design-approval-gate/). Keep requirements, design, and tasks there. This document records durable product decisions and the discovery process.
