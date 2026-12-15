# Project instructions

- Read `README.md`, `docs/discovery.md`, and the active OpenSpec change before implementing a feature.
- Orca/Codex owns agent execution and model configuration. This repository defines the workflow and its observable contracts.
- Keep the fictional IoT demo free of private company code, customer data, prompts, and credentials.
- Record actual commands, results, external messages, and links. An agent's statement is not evidence that a check or integration ran.
- Apply is gated by explicit human approval of the design. A generated pull request is reviewed and merged by a human.
- Do not publish product claims for Jira, Slack, or GitHub integrations until they are verified against the real services.
- Run `python -m unittest discover -s tests -v` and `openspec validate <active-change> --strict` for ticket-design changes; review the generated draft and diff before reporting completion.
- The production `check-approval` command must read live Jira comments and match the designated account ID and current remote design commit; fixture evaluation is test evidence only.
- For an actual ticket run or resume in Orca/Codex, load `.agents/skills/engineering-os-run/SKILL.md`. Keep its human approval and merge gates, and record observed evidence in `docs/runs/<TICKET>.md`.
