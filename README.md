# workflow-nicovon24

Engineering OS: a workflow that takes an authorized Jira ticket through design, implementation, verification, and a GitHub pull request, with status updates in Jira and Slack.

## Status

The first local slice is implemented: a selected ticket snapshot passes a framing gate and produces a design draft. Jira, Slack, GitHub PR creation, and the approval gate are not connected yet. See [discovery notes](docs/discovery.md) for the agreed workflow and [the active OpenSpec change](openspec/changes/jira-ticket-to-design/) for this slice.

## Run the first slice

Requires Python 3.11+; no package installation or credentials are needed. From the repository root:

```sh
python -m engineering_os design --ticket examples/iot-ticket.json --out tmp/IOT-101-design.md
python -m unittest discover -s tests -v
openspec validate jira-ticket-to-design --strict
```

Open `tmp/IOT-101-design.md` to inspect the draft. It copies the ticket's expected outcome, acceptance criteria, and constraints, and marks the technical plan as requiring human refinement. A second run with the same output fails to protect edits; add `--replace` only when deliberate regeneration is wanted. Try `examples/iot-ticket-incomplete.json` to see the framing gate reject a ticket without an outcome or acceptance criteria.

The JSON snapshot is the temporary contract for a later Jira reader: `key`, `url`, `summary`, `outcome`, `acceptance_criteria`, and optional `constraints`. The next slice will store a refined design revision on a branch in the fictional IoT repository and check the exact Jira approval comment before apply. Do not treat this generated draft as approval.

## Intended first demonstration

A person selects a Jira ticket and starts a run from Orca/Codex. The workflow prepares a design, waits for explicit approval, applies the change to a fictional IoT application, verifies the result, and creates a pull request ready for human review. It records status and evidence in Jira, sends one Slack notification when the PR is ready, and reports failures separately. A human reviewer decides whether to merge the pull request.

The old [`harness-nicovon24`](https://github.com/nicovon24/harness-nicovon24) is a reference, not a runtime dependency. Orca/Codex handles agent execution and configuration.

## Planned boundaries

- No automatic merge.
- No customer data, company code, or credentials in the demo repository.
- No claim of a successful integration until a real Jira and Slack test has been run.

The local command exercises only the ticket framing and design drafting steps. A real Jira/Slack pilot is required before claiming the full workflow works.
