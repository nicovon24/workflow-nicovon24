---
name: engineering-os-run
description: Run or resume a user-selected Engineering OS Jira ticket through design approval, implementation, verification, GitHub PR, Jira feedback, and Slack notice in workflow-nicovon24. Use for an actual ticket run, not for planning alone.
---

# Engineering OS ticket run

Work from `workflow-nicovon24` and the selected target repo. Read `README.md`, `docs/discovery.md`, and the ticket run record if one exists. Use Orca/Codex as the agent runtime; this skill does not configure models or store credentials. Keep each run's actual commands, outputs, links, and external messages in `docs/runs/<TICKET>.md`. A prior record is recovery context, not proof that a current gate still passes.

## Start and design

1. Take a Jira key explicitly selected by the user and the intended target repository. For the pilot, the target is `../engineering-os-iot-demo`. Check the target repo instructions and worktree before edits.
2. From this repo, run `python -m engineering_os jira-design --key <TICKET> --out tmp/<TICKET>-design.md`. If it rejects missing outcome or criteria, stop before design publication and report what the ticket needs. Do not overwrite an existing draft without inspecting it; `--replace` is deliberate regeneration.
3. Refine the draft into `designs/<TICKET>.md` on `design/<TICKET>` in the target repo, with a plan and checks mapped to the criteria. Publish that branch, then run `python -m engineering_os approval-target --ticket <TICKET> --repo <TARGET_REPO>`. Give the exact one-line output and commit link to the user for review in Jira. Do not post their approval comment.

## Apply gate and verify

4. When the user says approval is posted, run `python -m engineering_os jira-start-apply --ticket <TICKET> --repo <TARGET_REPO> --status <JIRA_IN_PROGRESS_STATUS>` immediately before implementation. This command checks live approval for the current remote design commit and confirms Jira's resulting status. Only `AUTHORIZED` permits apply. On denial or transition failure, stop and investigate the current Jira state before retry. Record the comment ID, commit, and status. Do not run this command on a completed ticket merely to recheck approval; use read-only `check-approval` for that.
5. Implement on `apply/<TICKET>` from the approved design revision, following the target repo's spec and checks. Run tests relevant to each criterion, repository checks, and `git diff --check`. Inspect the diff against the ticket and design. Record command results and exact revision.
6. Ask a separate agent to review the implementation diff against the ticket and approved design. Require file/line, consequence, and reproducible evidence for findings. Fix blocking issues and rerun affected checks and review, at most twice. If still blocked, stop before PR and request human intervention. Do not call unrun checks passed.

## PR and feedback

7. Push `apply/<TICKET>`. Check GitHub for an existing open or closed PR from that head branch, and confirm its target repo/base before creating a new one. Reuse an open PR; if a matching PR is closed, stop for a human decision about reopening it. If none exists and verify passed, create a ready-for-review PR with acceptance and verification evidence; confirm its URL and open state. Never merge the target PR.
8. With the verified PR URL and exact one-line verify summary, run `python -m engineering_os jira-pr-ready --ticket <TICKET> --pr-url <URL> --verify-summary <SUMMARY> --review-status <JIRA_REVIEW_STATUS>`. Use the target project's real review status. This command re-reads Jira and only writes missing exact evidence/status. If it fails, keep the PR and rerun it with the same inputs after checking Jira state.
9. Use the selected Slack channel for this run. Search its history for the exact PR URL, including a possible prior successful send after a timeout. Send one PR-ready notice only if the channel history can be checked and the URL is absent; record the message link. Report failures separately. If Slack is unavailable, leave Jira and the PR intact and resume only Slack later.

Complete the run record with the PR, Jira state, Slack message, verify evidence, and any unresolved integration failure. A human reviews and merges the PR. For KAN-1, consult `docs/runs/KAN-1.md` first: its PR, Jira comments, and Slack notice already exist; do not repeat them.
