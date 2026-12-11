# Reference review: Ramiro Cerdá's workflow

Source reviewed on 2026-12-11: [De la card al PR](https://www.ramirocerda.com.ar/workflow/). This is a design reference, not evidence that any part of this project works. Engineering OS will use its own names, contracts, code, and demo.

## Comparison with our v1 decisions

| Area | Reference observation | Engineering OS decision or recommendation |
| --- | --- | --- |
| Intake | A bounded Jira card passes a framing check before the run claims it. | Keep manual ticket selection for v1. Stop before design if the expected outcome is unclear; ask for the ticket to be completed. Exact required fields remain open. |
| Isolation | The card gets a branch and worktree with tracked state. | Use one run and one demo repo initially. Give each run a branch and a durable identifier; parallel runs can wait. Proposed. |
| Design | An architect phase sketches the change and can split an oversized card. | Store design on the demo repo branch. Only Nicolás's Jira account can approve the linked commit; the workflow changes status afterward. Keep a bounded one PR scope and escalate oversized tickets. |
| Apply | A writer receives an explicit file scope; bug work starts with a failing test. | Give apply an approved scope. Use a failing behavior test for bug fixes when it provides evidence. Proposed. |
| Verify | Another phase executes acceptance checks. Tests that were only written do not count. | Already chosen: relevant tests, repository checks, and diff review against the ticket. Record command, result, and covered criterion. |
| Review | A review before PR can send proven findings back for a bounded fix cycle. | Use a separate reviewer agent before PR. Require reproducible evidence for findings and allow at most two fix and reverify rounds. Do not require multiple model families or mutation checks in the first slice. |
| PR and merge | A PR is published and merge stays human. | Already chosen: create a PR ready for review after verify; only a human merges. |
| Jira and Slack | Jira receives a review state; Slack receives one final notice. | Jira status, PR link, and verify summary are chosen. Send one Slack notice when the PR is ready; report failures separately. Preserve an existing PR and retry only a failed Jira or Slack action. |

## Risks to settle in discovery

- Which findings in pre PR review block publication?
- Which fields are required on a Jira ticket before design starts?
- How is the PR ID and the completion of each outbound action persisted for safe retries?
