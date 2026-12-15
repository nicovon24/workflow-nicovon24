# Tasks

## 1. Design revision identity

- [x] 1.1 Resolve the current local and remote design branch and commit URL; verify tests accept a matching revision and reject a moved branch or missing design file.

## 2. Jira approval evidence

- [x] 2.1 Read paginated Jira Cloud comments with environment-based authentication; verify tests cover all pages and API failures without exposing credentials.
- [x] 2.2 Evaluate exact comment text, author, update author, and SHA; verify tests cover valid, wrong-author, edited, stale, and malformed comments.
- [x] 2.3 Add the production CLI gate and `jira-whoami`; verify missing configuration fails closed and no fixture mode can authorize apply.

## 3. Reproducibility

- [x] 3.1 Document the exact approval comment and local credential setup; verify the documented command prints a target and denies before live approval.
- [x] 3.2 Run all tests, strict OpenSpec validation, and inspect the diff; record any unverified live Jira step.
