# Tasks

## 1. Ticket framing gate

- [x] 1.1 Add a synthetic IoT ticket and an incomplete variant; verify both fixture files parse as JSON.
- [x] 1.2 Implement ticket validation and CLI failure behavior; verify focused tests reject missing outcome and acceptance criteria without an output file.

## 2. Design draft

- [x] 2.1 Generate a traceable Markdown draft for a valid ticket and preserve existing files by default; verify focused success and overwrite tests.
- [x] 2.2 Document installation, the command, its draft status, and the next integration gate in README; verify the documented command with the synthetic fixture.

## 3. Integration check

- [x] 3.1 Run all tests, OpenSpec validation, and a real CLI invocation; review the resulting draft and Git diff against the spec.
