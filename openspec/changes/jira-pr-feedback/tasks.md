# Tasks

## 1. Idempotent evidence

- [x] 1.1 Add tests for first publish, full retry, and partial comment retry; verify they fail before the feedback logic and pass afterward.
- [x] 1.2 Implement exact-comment detection and Jira POST support; verify API errors remain sanitized and a retry skips completed comments.

## 2. Review status and CLI

- [x] 2.1 Add status transition lookup and post-result verification; verify tests cover already-in-review and unavailable transitions.
- [x] 2.2 Add `jira-pr-ready` input validation and usage docs; verify invalid inputs do not write and the KAN-1 live rerun creates no duplicate comments or transition.

## 3. Integrated verification

- [x] 3.1 Run all tests, strict OpenSpec validation, and diff review; verify existing design and approval commands still pass.
