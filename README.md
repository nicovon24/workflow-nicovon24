# workflow-nicovon24

Engineering OS: a workflow that takes an authorized Jira ticket through design, implementation, verification, and a GitHub pull request, with status updates in Jira and Slack.

## Status

The ticket framing gate and design drafting command are implemented. The fictional [IoT demo repository](https://github.com/nicovon24/engineering-os-iot-demo) contains a versioned design for the real [NicoTest pilot ticket KAN-1](https://nicovon24.atlassian.net/browse/KAN-1). Jira authentication and the live approval gate succeeded, and the [first apply/verify run](docs/runs/KAN-1.md) produced a ready-for-review PR. Automatic apply orchestration, Jira status updates, Slack delivery, and GitHub PR creation are still pending as workflow features; the pilot performed those steps directly. See [discovery notes](docs/discovery.md) and the [approval gate OpenSpec change](openspec/changes/jira-design-approval-gate/).

## Run the first slice

Requires Python 3.11+; no package installation or credentials are needed. From the repository root:

```sh
python -m engineering_os design --ticket examples/iot-ticket.json --out tmp/IOT-101-design.md
python -m unittest discover -s tests -v
openspec validate jira-ticket-to-design --strict
```

Open `tmp/IOT-101-design.md` to inspect the draft. It copies the ticket's expected outcome, acceptance criteria, and constraints, and marks the technical plan as requiring human refinement. A second run with the same output fails to protect edits; add `--replace` only when deliberate regeneration is wanted. Try `examples/iot-ticket-incomplete.json` to see the framing gate reject a ticket without an outcome or acceptance criteria.

The IOT-101 JSON file above is a synthetic example. The JSON snapshot is the temporary contract for a later Jira ticket reader: `key`, `url`, `summary`, `outcome`, `acceptance_criteria`, and optional `constraints`. The refined KAN-1 design is versioned in the fictional IoT repository; this generated draft alone never counts as approval.

## KAN-1 design approval gate

The design is on `design/KAN-1` in the IoT demo repo. From this repository's root, print the exact Jira comment for the current published revision:

```sh
python -m engineering_os approval-target --ticket KAN-1 --repo ../engineering-os-iot-demo
```

The output has this form: `APPROVE DESIGN KAN-1 https://github.com/nicovon24/engineering-os-iot-demo/commit/<full-sha>`. Review the linked design before posting that **exact single-line comment** on KAN-1 in Jira. If the design branch advances, print and approve the new commit instead.

To check live approval, set `JIRA_SITE_URL=https://nicovon24.atlassian.net`, `JIRA_EMAIL`, and `JIRA_API_TOKEN` in your local environment. Use an Atlassian API token belonging to your account; do not put it in this repository or a chat message. Run `python -m engineering_os jira-whoami` to obtain that account's Jira `accountId`, then set `JIRA_APPROVER_ACCOUNT_ID` to it. Finally run:

```sh
python -m engineering_os check-approval --ticket KAN-1 --repo ../engineering-os-iot-demo
```

The command reads [Jira Cloud REST v3 comments](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-comments/) using pagination and checks both `author.accountId` and `updateAuthor.accountId`. It exits successfully only for the exact current commit URL and reports the Jira comment ID. Missing credentials, a private or unavailable issue, a stale design branch, or a different author deny approval. There is no fixture override in this production command. It does not post comments, transition Jira, or apply code; the later apply command must call this gate immediately before implementation.

## Intended first demonstration

A person selects a Jira ticket and starts a run from Orca/Codex. The workflow prepares a design, waits for explicit approval, applies the change to a fictional IoT application, verifies the result, and creates a pull request ready for human review. It records status and evidence in Jira, sends one Slack notification when the PR is ready, and reports failures separately. A human reviewer decides whether to merge the pull request.

The old [`harness-nicovon24`](https://github.com/nicovon24/harness-nicovon24) is a reference, not a runtime dependency. Orca/Codex handles agent execution and configuration.

## Planned boundaries

- No automatic merge.
- No customer data, company code, or credentials in the demo repository.
- No claim of a successful integration until a real Jira and Slack test has been run.

The local commands exercise ticket framing, design drafting, design revision identity, and approval evaluation. A live Jira/Slack pilot is required before claiming the full workflow works.
