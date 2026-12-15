# KAN-1 pilot run

## Inputs and approval

- Jira ticket: [KAN-1](https://nicovon24.atlassian.net/browse/KAN-1), in the NicoTest project. The ticket has an expected outcome and two acceptance criteria.
- Target: [engineering-os-iot-demo](https://github.com/nicovon24/engineering-os-iot-demo), using synthetic offline data.
- Approved design: [commit `539da9a`](https://github.com/nicovon24/engineering-os-iot-demo/commit/539da9aa6ff1a9addfaeabd0314fef7c3194c795) on `design/KAN-1`.
- The live `check-approval` command returned `AUTHORIZED` for that SHA and Jira comment `10001` before implementation. The ticket then moved to `En curso`.

## Apply and verify

- Implementation commit: [`9917f43`](https://github.com/nicovon24/engineering-os-iot-demo/commit/9917f430f00991feeac0151e0f5b6c9f2eccbf94) on `apply/KAN-1`.
- `python -m unittest discover -s tests -v`: 9 tests passed. The new tests cover active and resolved alarms, two alarms on one device, chronological ordering, malformed data, the CLI, and preserved inventory output.
- `python -m iot_demo active-alarms`: displayed `alarm-001` with device name, type, severity, and start time; omitted resolved `alarm-002`.
- `python -m iot_demo list-devices`: displayed the three baseline devices.
- `openspec validate active-alarms-kan-1 --strict` and `git diff --check`: passed.
- A separate reviewer compared the implementation commit with the approved design and KAN-1 criteria, repeated the 9 tests and diff check, and reported no blocking findings.

## Result and remaining steps

- Ready-for-review [PR #2](https://github.com/nicovon24/engineering-os-iot-demo/pull/2) was created. It remains open for a human merge decision.
- Jira comments `10002` and `10003` contain the PR link and verification summary; the issue is `En revisión`.
- The `jira-pr-ready` CLI was rerun against the live ticket with the same PR and verify text. It reported both comments and status already present; the issue still had four comments, confirming no duplicate write on this retry.
- The [PR-ready notice](https://nico-workspace-hq.slack.com/archives/C0CQSKWSCCS/p1797299874373109) was sent once to `#new-channel` after checking that no earlier notice existed there.
- This run used the local CLI and direct Jira/GitHub/Slack calls. Automatic orchestration, retry handling, and Slack delivery remain future workflow capabilities.
