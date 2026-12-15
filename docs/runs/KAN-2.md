# KAN-2 run — device lookup

## Ticket and design

- The user selected `KAN-2` and approved creating a fictional IoT ticket for `show-device <id>`.
- Jira initially returned HTTP 404 for `KAN-2`. Authenticated project search showed only `KAN-1`; `jira-whoami` succeeded. The ticket was then created as [KAN-2](https://nicovon24.atlassian.net/browse/KAN-2), type `Tarea`, with an expected outcome, three acceptance criteria, and a synthetic-data constraint. The create script read the resulting issue back and verified all three criteria.
- `python -m engineering_os jira-design --key KAN-2 --out tmp/KAN-2-design.md` created a draft from the live issue. The draft was reviewed and refined into [`designs/KAN-2.md`](https://github.com/nicovon24/engineering-os-iot-demo/blob/design/KAN-2/designs/KAN-2.md).
- The design was committed as [`14acb8e`](https://github.com/nicovon24/engineering-os-iot-demo/commit/14acb8ed5ad8e3577e3d1df1a224eb23aa4aac4d) on `design/KAN-2` and pushed. `git ls-remote origin refs/heads/design/KAN-2` returned the same full SHA.
- Exact approval line for the Jira comment:

  ```text
  APPROVE DESIGN KAN-2 https://github.com/nicovon24/engineering-os-iot-demo/commit/14acb8ed5ad8e3577e3d1df1a224eb23aa4aac4d
  ```

## Baseline and gate evidence

- Target branch: `origin/main`, in a separate `engineering-os-iot-demo-kan-2` worktree. The existing KAN-1 implementation branch and open PR were not changed.
- Before any implementation, `python -m unittest discover -s tests -v` passed 2 baseline tests. `python -m iot_demo list-devices` showed the three baseline devices. `git diff --cached --check` passed for the design commit.
- `python -m engineering_os check-approval --ticket KAN-2 --repo ../engineering-os-iot-demo-kan-2` returned `DENIED: no exact Jira approval from the designated account for the current design commit` on 2026-12-15.
- A read-only Jira check found status `Tareas por hacer` and zero comments.

## Pending

- Nicolás reviews the linked design and posts the exact approval line above as a Jira comment on KAN-2. The agent must recheck the current remote design revision and run `jira-start-apply` immediately before implementation.
- No apply branch, implementation, PR, Jira PR feedback, or Slack notice exists yet for KAN-2.
