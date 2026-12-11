# workflow-nicovon24

Engineering OS: a workflow that takes an authorized Jira ticket through design, implementation, verification, and a GitHub pull request, with status updates in Jira and Slack.

## Status

Discovery in progress. No workflow implementation or external integration is available yet. See [discovery notes](docs/discovery.md) for decisions and open questions, and the [reference review](docs/reference-review.md) for the comparison that informed them. OpenSpec is initialized in `openspec/`; implementation requirements will be proposed there after discovery.

## Intended first demonstration

A person selects a Jira ticket and starts a run from Orca/Codex. The workflow prepares a design, waits for explicit approval, applies the change to a fictional IoT application, verifies the result, and creates a pull request ready for human review. It records status and evidence in Jira, sends one Slack notification when the PR is ready, and reports failures separately. A human reviewer decides whether to merge the pull request.

The old [`harness-nicovon24`](https://github.com/nicovon24/harness-nicovon24) is a reference, not a runtime dependency. Orca/Codex handles agent execution and configuration.

## Planned boundaries

- No automatic merge.
- No customer data, company code, or credentials in the demo repository.
- No claim of a successful integration until a real Jira and Slack test has been run.

Setup, commands, architecture, and verification instructions will be added as the first runnable slice is implemented.
