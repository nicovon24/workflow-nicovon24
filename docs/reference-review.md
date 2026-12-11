# Reference review: Ramiro Cerdá's workflow

Source reviewed on 2026-12-11: [De la card al PR](https://www.ramirocerda.com.ar/workflow/). This is a design reference, not evidence that any part of this project works. Engineering OS will use its own names, contracts, code, and demo.

## Comparison with our v1 decisions

| Area | Reference observation | Engineering OS decision or recommendation |
| --- | --- | --- |
| Intake | A bounded Jira card passes a framing check before the run claims it. | Keep manual ticket selection for v1. Add a small framing gate for actionable title, context, expected outcome, acceptance, and target repo before design. Proposed. |
| Isolation | The card gets a branch and worktree with tracked state. | Use one run and one demo repo initially. Give each run a branch and a durable identifier; parallel runs can wait. Proposed. |
| Design | An architect phase sketches the change and can split an oversized card. | Keep explicit human design approval, already chosen. Require a bounded one PR scope and escalate oversized tickets. Proposed. |
| Apply | A writer receives an explicit file scope; bug work starts with a failing test. | Give apply an approved scope. Use a failing behavior test for bug fixes when it provides evidence. Proposed. |
| Verify | Another phase executes acceptance checks. Tests that were only written do not count. | Already chosen: relevant tests, repository checks, and diff review against the ticket. Record command, result, and covered criterion. |
| Review | A review before PR can send proven findings back for a bounded fix cycle. | Add a pre PR review of acceptance and risk. Keep retries bounded; do not require multiple model families or mutation checks in the first slice. Proposed. |
| PR and merge | A PR is published and merge stays human. | Already chosen: create a PR ready for review after verify; only a human merges. |
| Jira and Slack | Jira receives a review state; Slack receives one final notice. | Jira status, PR link, and verify summary are chosen. Send one Slack notice when the PR is ready; report failures separately. Retry behavior remains open. |

## Risks to settle in discovery

- What exactly constitutes design approval and where is it recorded?
- What preflight fields are required on a Jira ticket?
- Which review findings block PR creation, and how many fix rounds are allowed?
- How are failed Slack sends retried without duplicate messages?
- If GitHub PR creation succeeds but Jira or Slack fails, which state is authoritative and how is recovery performed?
