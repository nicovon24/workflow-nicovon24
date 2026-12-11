# Engineering OS discovery

Status: interview in progress. These are product decisions, not implemented capabilities.

## Objective

Build `workflow-nicovon24` as a fresh project. Reuse only useful contracts or utilities from the previous harness after testing them. The first complete demonstration runs against a separate fictional IoT application repository.

## Confirmed decisions

| Topic | Decision |
| --- | --- |
| Start | A person selects a Jira ticket and launches the run from Orca/Codex. |
| Design gate | Apply waits for explicit human review and approval of the design. |
| Pilot | Use a fictional IoT repository created for the demo. |
| Pull request | After successful verification, create a GitHub PR ready for review automatically. |
| Merge | Only a human reviewer merges the PR. |
| Jira feedback | Update ticket status and post the PR link and verification summary. |
| Verify gate | Run relevant tests and repository checks, then review the diff against ticket acceptance before opening the PR. |
| Slack | Send one notification when the PR is ready; report failures separately. |
| Agent runtime | Orca/Codex handles agent execution and configuration. |
| Prior project | Keep `harness-nicovon24` as a reference; archive it after this project is functional and important references are recorded. |

## Proposed first scenario

A fictional IoT operator needs a list of devices with active alarms. The ticket describes the visible fields and what happens when an alarm resolves. The demo uses synthetic data and a repository made for this scenario. The exact acceptance criteria remain to be agreed.

## Questions still open

- Which Jira project and Slack channel will be used for the integration pilot?
- Which Jira status transitions are required, and how are failed or repeated sends handled?
- What exact action counts as design approval, and where is that decision recorded?
- What failure and retry policy applies when apply, verify, Jira, Slack, or GitHub fails?

## Documentation path

Close the interview, then create an OpenSpec change for the first vertical slice. Keep requirements, design, and tasks there. Update this document only for durable product decisions and evidence of the discovery process.
