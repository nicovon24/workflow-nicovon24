# workflow-nicovon24

Engineering OS: a workflow that takes an authorized Jira ticket through design, implementation, verification, and a GitHub pull request, with status updates in Jira and Slack.

## Status

The ticket framing gate and design drafting command can read a live Jira issue. The fictional [IoT demo repository](https://github.com/nicovon24/engineering-os-iot-demo) contains versioned designs for [KAN-1](https://nicovon24.atlassian.net/browse/KAN-1) and [KAN-2](https://nicovon24.atlassian.net/browse/KAN-2). The [KAN-1 pilot](docs/runs/KAN-1.md) used direct operator actions. The [skill-guided KAN-2 run](docs/runs/KAN-2.md) exercised the live design gate, `jira-start-apply`, implementation, independent review, a ready-for-review PR, idempotent Jira feedback, and one Slack notice. Nicolás approved the design in chat and instructed the agent to post the exact Jira comment on his behalf; the run record preserves that distinction. Both implementation PRs remain open for human review and merge. See [discovery notes](docs/discovery.md).

## Run the first slice

Requires Python 3.11+; no package installation or credentials are needed. From the repository root:

```sh
python -m engineering_os design --ticket examples/iot-ticket.json --out tmp/IOT-101-design.md
python -m unittest discover -s tests -v
openspec validate jira-ticket-to-design --strict
```

Open `tmp/IOT-101-design.md` to inspect the draft. It copies the ticket's expected outcome, acceptance criteria, and constraints, and marks the technical plan as requiring human refinement. A second run with the same output fails to protect edits; add `--replace` only when deliberate regeneration is wanted. Try `examples/iot-ticket-incomplete.json` to see the framing gate reject a ticket without an outcome or acceptance criteria.

The IOT-101 JSON file above is a synthetic example. The same validator and renderer serve live Jira intake. The refined KAN-1 design is versioned in the fictional IoT repository; this generated draft alone never counts as approval.

## Start from a live Jira ticket

With `JIRA_SITE_URL`, `JIRA_EMAIL`, and `JIRA_API_TOKEN` set locally, run:

```sh
python -m engineering_os jira-design --key KAN-1 --out tmp/KAN-1-live-design.md
```

The v1 Jira description format requires a paragraph containing `Resultado esperado: <outcome>`, followed somewhere in the description by `Criterios de aceptación:` and an ordered or bullet list of nonempty criteria. `Restricciones: <text>` is optional. If the ticket is incomplete, unreadable, or unavailable, the command creates no design. It preserves an existing draft unless `--replace` is explicit. A live KAN-1 read produced a draft with both criteria and the Jira URL; the output remains a draft requiring human technical refinement and approval.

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

The command reads [Jira Cloud REST v3 comments](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-comments/) using pagination and checks both `author.accountId` and `updateAuthor.accountId`. It exits successfully only for the exact current commit URL and reports the Jira comment ID. Missing credentials, a private or unavailable issue, a stale design branch, or a different author deny approval. There is no fixture override in this production command. It does not post comments, transition Jira, or apply code; `jira-start-apply` repeats this gate immediately before implementation.

For a new run, use the gated start command immediately before apply:

```sh
python -m engineering_os jira-start-apply --ticket <TICKET> --repo ../engineering-os-iot-demo --status "En curso"
```

It rechecks the exact live approval and current remote design commit, transitions Jira if needed, and confirms the resulting status. A failed check or unavailable transition stops apply. It is safe to retry with the same target status after reading Jira state. The completed KAN-1 pilot is already in review, so do not invoke this command on KAN-1 now.

## Run from Orca/Codex

For an actual selected ticket, load [.agents/skills/engineering-os-run/SKILL.md](.agents/skills/engineering-os-run/SKILL.md) or invoke `$engineering-os-run` when the project skill is discoverable. The skill coordinates the existing Jira commands, implementation and independent review in the target repo, GitHub PR creation, and the Slack notice. It resumes from recorded evidence and checks remote state before retrying an external write. The target PR always remains for human review and merge.

## Publish PR evidence to Jira

After verify and independent review have produced an existing PR, provide its URL, exact one-line verify summary, and the target Jira status:

```sh
python -m engineering_os jira-pr-ready --ticket KAN-1 --pr-url https://github.com/nicovon24/engineering-os-iot-demo/pull/2 --verify-summary "9 tests passed; active-alarms shows alarm-001 and omits resolved alarm-002; list-devices is unchanged; OpenSpec strict validation and diff check passed. Independent review found no blocking issues. Human merge required." --review-status "En revisión"
```

The command posts missing PR and verify comments, discovers the transition ID from Jira, moves the issue only if needed, and re-reads comments and status before reporting success. Retry with the same inputs after a failure. A live rerun on KAN-1 reported both comments and review status already present; Jira still had four comments afterward. The command trusts the supplied PR and summary, so the caller must verify them first. It does not create or merge a PR or notify Slack.

## Intended first demonstration

A person selects a Jira ticket and starts a run from Orca/Codex. The workflow prepares a design, waits for explicit approval, applies the change to a fictional IoT application, verifies the result, and creates a pull request ready for human review. It records status and evidence in Jira, sends one Slack notification when the PR is ready, and reports failures separately. A human reviewer decides whether to merge the pull request.

The old [`harness-nicovon24`](https://github.com/nicovon24/harness-nicovon24) is a reference, not a runtime dependency. Orca/Codex handles agent execution and configuration.

## Planned boundaries

- No automatic merge.
- No customer data, company code, or credentials in the demo repository.
- Keep each integration claim tied to a recorded live run and its evidence.
- The current Jira gate checks the approver account ID and design commit, but cannot distinguish a manual comment from one posted with that account's API token. KAN-2 records the delegated comment explicitly; a distinct automation identity is still needed for an independent human-approval guarantee.

The local commands exercise live ticket framing, design drafting, design revision identity, approval evaluation, gated apply start, and Jira PR feedback. The [KAN-2 run record](docs/runs/KAN-2.md) includes the live `jira-start-apply` result, verification, PR, Jira retry, and Slack notice. The skill coordinates agent actions; it is not an autonomous background service.
