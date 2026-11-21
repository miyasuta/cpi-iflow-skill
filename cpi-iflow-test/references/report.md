# Test report

The form of `docs/<design name>/test-report.md`. Write it after every run and overwrite the previous report: earlier results are in the project's Git history. The report is for the person who runs the tests, to see what works as designed and what does not.

## Results

| Result | When |
|---|---|
| `Pass` | Every expected value that could be checked matched |
| `Fail` | At least one expected value did not match |
| `Blocked` | Not run because something it relies on is missing: the iFlow is not deployed, the callee's successful case (or the case it builds on) failed, or an externalized value could not be set back |
| `Not run` | A `manual` case, a setup case the person declined, or a setup case left after a value could not be set back |

An expected value that the MCP server cannot read (the SAP_ identifiers and the custom header properties of the Message log table, when the message log it returns does not include them; Workflow step 1 checks this once) is `not checked (not readable)`. The case's result is decided by the values that could be checked, and the value goes to "Design rows not checked".

## The file

```markdown
# <design name>: test report

- Run: <date and time>, tenant <name>
- iFlows: <iFlow> design version <Version>, deployed <version> (<state>), latest on the tenant <version>, …

<only if a deployed version is not the design's version or not started: a warning line saying so, because the results are for the deployed version>
- Externalized values in use: <iFlow>: <parameter> = <configured value>, …
- Results: <n> Pass, <n> Fail, <n> Blocked, <n> Not run

<only if a value was not set back: a warning line with the parameter, its current value and its original value>

## Cases

| ID | Result | Evidence | Notes |
|---|---|---|---|
| <ID> | <Pass / Fail / Blocked / Not run> | <HTTP status; message log ID and status> | <for Fail: expected and actual, and the error from the message log; for Blocked and Not run: why> |

## Data changed by the run

- <receiver>: <what was changed (with the original value when known) or created> — <case ID>

## Local files changed

- <file> — <why, for example rewritten when a parameter was set>

## Design rows not checked

<the list from test-cases.md, plus the rows the run could not check>

- <design row> — <why: manual case, not readable, declined, …>

## What to fix

- <ID> — <build: a value or step of the iFlow is wrong / design: the expectation in the design is wrong> — <one line on why>
```

- Evidence holds what was observed, never a credential or a token.
- "What to fix" is a judgment, not a fix: the test skill changes neither the iFlow nor the design.
