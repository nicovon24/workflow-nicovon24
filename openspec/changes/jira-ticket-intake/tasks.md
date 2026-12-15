# Tasks

## 1. Live issue framing

- [x] 1.1 Add tests for complete and incomplete Jira ADF descriptions; verify the missing parser fails first and later passes.
- [x] 1.2 Add the read-only issue fetch and parser; verify malformed required sections and Jira errors cannot create a draft.

## 2. Design command

- [x] 2.1 Add `jira-design` with the same validation and no-overwrite behavior as `design`; verify CLI tests cover preservation and deliberate replacement.
- [x] 2.2 Document the live Jira command and v1 description format; verify a real KAN-1 read creates a draft without changing Jira.

## 3. Integration verification

- [x] 3.1 Run all tests, strict OpenSpec validation, and diff review; verify the original JSON design command still works.
