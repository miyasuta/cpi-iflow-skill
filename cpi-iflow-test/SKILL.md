---
name: cpi-iflow-test
description: Use when an SAP Cloud Integration (CPI) iFlow that has an approved design file from the cpi-iflow-design skill (docs/<design name>/design.md) should be tested against that design - to write test cases from the design's routes, Errors table, Message log table and interfaces between iFlows, to call the deployed iFlows and check their responses and message processing logs through an MCP server, and to write a test report. Without an MCP server that can call iFlows and read message logs, it writes the test cases only, for running by hand. Not for iFlows without a design file. Changes neither the iFlow nor the design.
---

# CPI iFlow test

Test that deployed iFlows do what their design says. This skill reads the approved design file `docs/<design name>/design.md`, writes the test cases to `docs/<design name>/test-cases.md`, runs them through an MCP server after the person approves, and writes `docs/<design name>/test-report.md`.

The design is the only source of expected values. Building the iFlow is cpi-iflow-build's job, and so is growing its references: a passing test adds nothing to them.

## Rules

- **Take every expected value from the design.** Never invent one. What the design does not fix is `not specified in the design` and is not checked ([references/test-cases.md](references/test-cases.md)).
- **Never call a receiver that changes data, and never change the tenant, without the person's approval.** Calls with side effects are listed before the run; each setup case is approved on its own.
- **Reading the tenant needs no approval** (the iFlows, their deployment state and endpoints, existing message logs). Calling an iFlow and changing anything on the tenant do.
- **Never change the iFlow or the design.** Do not write iFlow files, push, or deploy a new version. The only redeploy allowed is the one that applies a changed or restored externalized value in a setup case.
- **Never add to cpi-iflow-build's references.** A passing test is not how a value becomes verified.
- **Stop means: end your turn and wait for the person's answer.** Do not rely on the MCP server's confirmation dialogs; they may not be shown.
- **Write `test-cases.md` and `test-report.md` in the language of the design file.** Keep in English what the skills read: headings, column names, case IDs, the Run values (`auto`, `setup:`, `manual:`), the results (`Pass`, `Fail`, `Blocked`, `Not run`), the Coverage kinds, and the markers `drafted`, `not specified in the design` and `not checked (not readable)`.
- Never write credentials, tokens or passwords in the test cases or the report.
- Do no git operation. Tell the person which files were written.

## Workflow

1. **Check the input.** Read `docs/<design name>/design.md`. If it is missing, say so and stop. If section 5 still has an `Open` question, stop before writing any case: list each open question with the design rows it names, say that those rows will not be tested, and ask whether to go on now or to answer the questions with cpi-iflow-design first. End your turn. When the person goes on, the rows of the open questions go to "Design rows not checked" with the reason `open question Q<n>`.
   Check which capabilities in "Required MCP capabilities" are available. For each iFlow, read the `Version` the design describes, the deployed version and its state, and the latest version on the tenant. If an iFlow is not deployed, its deployment is not started (for example in error), or the deployed version is not the design's `Version`, write it at the top of `test-cases.md` and say it again when asking to run (step 3): the run tests what is deployed, not the design's version. Then read one existing message log of each iFlow (if there is one) and see which Message log values it returns: the SAP_ identifiers and the custom header properties. The values it does not return are `not checked (not readable)` in every case; say so once in `test-cases.md`, not case by case.
   For the iFlow coverage (see [references/report.md](references/report.md), "Coverage"), read each iFlow's steps and Router routes from the tenant (a local copy will do when the iFlow's diff shows it is the same as the deployed version; otherwise pull it, and list the local files that changed in the report), and see whether its message logs list the processed steps of completed messages: at log level INFO they list steps only for failed messages. If they do not, the iFlow coverage needs the log level set to Debug (or Trace) for the run. That is a change on the tenant: put it in the list of step 3, and set the level back after the run. Note whether the level was set for the run or was already set; the report says which. Without the role to read the iFlow, or when the person declines the log level, the iFlow coverage is not computed.
   Without the roles required to run, do step 2, write `test-cases.md` with a note on how to send each case by hand (for example with curl), and stop.
2. **Write the cases** as [references/test-cases.md](references/test-cases.md) says: from the routes, the Errors table, the Message log table and the Interface sections. Find each iFlow on the tenant by the name in its `## Design:` heading (package and endpoint); if the name is found more than once, ask. Draft the inputs and mark them `drafted`.
3. **Write `test-cases.md` and stop.** In the conversation, give the number of cases per iFlow and per Run value (`auto`, `setup`, `manual`), the list of cases with side effects, the list of setup cases, the number of design rows not checked, whether the iFlow coverage can be computed (and the log level change it needs), and any iFlow whose deployment is missing, not started or not the design's version. Ask for approval to run; the person may approve the setup cases by name in the same answer. A correction is not approval: change the file and ask again.
4. **Run**, after approval:
   - Check again that every iFlow is deployed and started, and get its endpoint. The cases of an iFlow that is not deployed or not started are `Blocked`.
   - Check again which Message log values the message log returns: this can change with the iFlow's log level. If it differs from what `test-cases.md` says, follow what is readable now and say so in the report.
   - Run the sections in the design's build order (callee first). When the callee's successful case fails (for a ProcessDirect callee, `E2E-1`), the caller's cases and the End to end cases that rely on it are `Blocked`.
   - For each case: call the iFlow, compare the response with the expectation, then read the message log by the ID the call returned and compare its status and the Message log values. When something does not match, read the error in the message log (and a trace, only if one already exists: switching tracing on changes the tenant, so ask first) for the report.
   - For the iFlow coverage, note for each case the steps its message log lists and the Router routes they show.
   - If a case's input turns out to be wrong during the run, do not send a corrected input on your own: stop, show the corrected input, and ask again for that case.
   - Before a setup case that the approval did not name, stop and ask. After it, set the value back and redeploy. If that fails, stop the run: the remaining cases of that iFlow, and the cases that call it, are `Blocked`, the remaining setup cases are `Not run`, and say at once which parameter is left, with its current and its original value. Read the original value before changing it. Setting a parameter may also rewrite the local `parameters.prop` of the pulled iFlow; leave it as it is (no git operation) and say so in the report.
5. **Write the report** `test-report.md` as [references/report.md](references/report.md) says, overwriting the previous one. Fill the two coverage tables, then compute the numbers with [scripts/report_coverage.py](scripts/report_coverage.py) (`python3 <this skill's folder>/scripts/report_coverage.py docs/<design name>/test-report.md`) and paste its output: the first line is the `- Coverage:` line of the header, the rest goes under `## Coverage`. Never count by hand when the script can run; without Python, count by hand and say so in the report. If the script reports an error (a case ID that is not in `## Cases`), fix the table, not the numbers. Fix nothing; for each failure, say whether the iFlow (cpi-iflow-build) or the design (cpi-iflow-design) is likely wrong.
6. **In the conversation**, give the number of results per kind, the two coverage totals, the failed, blocked and not-run cases, any value not set back, the data the run changed or created in receivers, and the paths of the two files. Do not undo changed or created data on your own: undoing is another side effect, so it is the person's call.

## Required MCP capabilities

The skill names roles, not tools. Examples are the tools of cpi-saper-dev-mcp.

| Role | Needed | Example tool |
|---|---|---|
| Call the deployed iFlow (response and message log ID) | Required to run | `cpi_send_message` |
| Read message processing logs | Required to run | `cpi_messages`, `cpi_message` |
| Deployment state, versions and endpoints | Optional | `cpi_runtime_status`, `cpi_status`, `cpi_endpoints` |
| Configure externalized parameters | Optional | `cpi_config_set` |
| Trace of one message | Optional | `cpi_trace` |
| Read the iFlow (steps and Router routes) | Optional, for the iFlow coverage | `iflow_describe` |

- Without **deployment state, versions and endpoints**: ask the person whether the iFlows are deployed, in which version, and for their endpoints.
- Without **configure externalized parameters**: setup cases become `manual`.
- Without **read the iFlow**: the iFlow coverage is not computed; the design coverage still is.
- Without a role required to run: write the test cases only (Workflow step 1 says how).

## References

| Task | Read |
|---|---|
| Writing the test cases: the file, the columns, from design rows to cases, inputs, side effects, setup and manual cases, an example | [references/test-cases.md](references/test-cases.md) |
| Writing the report: results, evidence, coverage, design rows not checked, what to fix | [references/report.md](references/report.md) |
| The design file's sections and tables | [process.md](../cpi-iflow-design/references/process.md) of cpi-iflow-design ("Declaration format") |
