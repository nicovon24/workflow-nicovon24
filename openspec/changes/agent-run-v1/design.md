# Design

## Runtime

Orca/Codex invokes the local skill. The skill uses this repository's CLI and the target repository's own checks. It uses GitHub and Slack through available authenticated tools. No daemon, scheduler, or stored secret is introduced.

## Stages and recovery

1. Read the selected Jira issue with `jira-design`. Incomplete framing stops before a design branch is published.
2. Refine and publish `design/<ticket>` in the target repo. Give the human the exact `approval-target` comment; the agent never posts approval on the user's behalf.
3. Immediately before apply, run `jira-start-apply`: it checks live approval against the current remote design commit, moves Jira to the selected in-progress status if needed, and confirms the resulting status. A denial or failed transition stops apply.
4. Implement on `apply/<ticket>` from the approved design revision. Run relevant checks and compare the diff with every acceptance criterion. A different agent reviews the diff with verifiable findings. Allow at most two correction-and-reverify rounds.
5. Inspect GitHub for an existing PR from that branch before creation. Create one ready for review only after verify passes; never merge it.
6. Sync the PR URL, exact verify summary, and review status with `jira-pr-ready`. Inspect the chosen Slack channel for that PR URL before sending one PR-ready notice. If Jira or Slack fails after PR creation, preserve the PR and retry only that integration.

The run record is updated after observed actions; a claim in the record never substitutes for a fresh gate or a required check. KAN-1 is evidence of the manual pilot, not an execution of this new skill.

## Boundaries

The workflow assumes one active operator per ticket. GitHub and Slack duplicate checks reduce retry risk but cannot make concurrent sends atomic. A failed or ambiguous external write requires a read of the remote state before retry. New tickets may need their own Jira in-progress/review status names and Slack channel.
