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

Write the text in the language of the design file; keep headings, column names, IDs, results, Coverage kinds and markers in English (Rules in [SKILL.md](../SKILL.md)).

```markdown
# <design name>: test report

- Run: <date and time>, tenant <name>
- iFlows: <iFlow> design version <Version>, deployed <version> (<state>), latest on the tenant <version>, …

<only if a deployed version is not the design's version or not started: a warning line saying so, because the results are for the deployed version>
- Externalized values in use: <iFlow>: <parameter> = <configured value>, …
- Log level during the run: <iFlow>: <level> (<set for the run / already set>), …
- Results: <n> Pass, <n> Fail, <n> Blocked, <n> Not run
<the first line the script prints: - Coverage: design rows …; iFlow …>

<only if a value was not set back: a warning line with the parameter, its current value and its original value>

## Cases

| ID | Result | Evidence | Notes |
|---|---|---|---|
| <ID> | <Pass / Fail / Blocked / Not run> | <HTTP status; message log ID and status> | <for Fail: expected and actual, and the error from the message log; for Blocked and Not run: why> |

## Coverage

<the output of scripts/report_coverage.py, without its first line>

## Coverage: design rows

| Kind | Design row | Cases |
|---|---|---|
| <Route / Errors / Message log / Interface> | <the design row, as in "From design"> | <IDs of the cases that checked it, comma-separated, or —> |

## Coverage: iFlow

| Kind | Item | In design | Cases |
|---|---|---|---|
| <Step / Route> | <step number and name, or Router and route> | <yes / no> | <case IDs whose message log showed it, or —> |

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

Coverage:

- **Design rows**: one row per design row the cases are made from (each Router route, each Errors row, each Message log row, each Interface), whether or not a case could run; a row with no case has `—`. Route rows are the routes of Routers only, not the plain links from one step to the next. An Operations notice belongs to its Errors row. The script counts a row as run when one of its cases is `Pass` or `Fail`, and as passed when all of its cases are `Pass`.
- **Cases of a design row** are the cases that actually checked it. For a Message log row, list the cases in which its value was compared: both the cases where it must be written and the cases where it must not be (an On error row in a successful case). A row whose value is `not checked (not readable)` has `—`, even when cases expected it: otherwise the script counts as checked what nobody saw.
- **iFlow**: one row per step and per Router route of the deployed iFlow (main process, Exception Subprocess and Local Integration Processes), from the tenant, not from the design. In design is `no` for a step or route the design does not have. Cases lists the cases whose message log showed the item. The script counts an item as run when it has a case.
  - Steps: every step of the processes. Start and end events are not steps. Each Exception Subprocess is one item, shown when any of its steps ran. A Request Reply is listed in the message log under the name of its receiver adapter (for example "HTTP adapter"), not under the step's name.
  - Routes: a route is shown when a step that only this route reaches ran; steps after the routes join again do not count. A route with no step of its own (it goes straight to an end event or to where the routes join) is shown when the Router ran and no step that only its other routes reach ran.
  - Without this table (no role to read the iFlow, or no steps in the message logs), write `## Coverage: iFlow` with one line saying why, and no table.
- Write the tables, then run the script; never edit its numbers. Its first line is the `- Coverage:` line of the header; the rest goes under `## Coverage`.

- Evidence holds what was observed, never a credential or a token.
- "What to fix" is a judgment, not a fix: the test skill changes neither the iFlow nor the design.
