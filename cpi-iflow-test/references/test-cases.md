# Test cases

How to turn an approved design file into test cases, and the form of `docs/<design name>/test-cases.md`. The design file's format is defined in [process.md](../../cpi-iflow-design/references/process.md) ("Declaration format"); this file names its sections and tables but does not repeat them.

## The file

Write the text in the language of the design file; keep headings, column names, IDs, Run values and markers in English (Rules in [SKILL.md](../SKILL.md)).

One file per design, next to the design file. One section per iFlow of the design, in the design's order, and one `## End to end` section when the design has several iFlows, or when its only iFlow is reached through an iFlow outside the design (see "iFlows that cannot be called"). At the end, a `## Design rows not checked` section lists the design rows that got no case that can run, each with its reason; the report takes it over.

```markdown
# <design name>: test cases

Source: design.md, <iFlow> version <Version>

## iFlow: <iFlow name>

| ID | From design | Call | Input | Expected response | Expected message log | Run | Side effects |
|---|---|---|---|---|---|---|---|
| <ID> | <design row> | <iFlow and method> | <headers, body> | <status, body> | <status, properties> | <auto / setup: … / manual: …> | <none / what changes where> |

## End to end

| ID | From design | Call | Input | Expected response | Expected message log | Run | Side effects |
|---|---|---|---|---|---|---|---|

## Design rows not checked

- <design row> — <reason: open question Q<n>, manual case, not readable, …>
```

Columns:

- **ID**: `<short iFlow name>-<number>` (for example `Order-1`), numbered per section. End to end cases are `E2E-<number>`.
- **From design**: the design row the case checks, named so it can be found: `Flow route 4 → 5`, `Errors row 2`, `Interface Order → Lookup`. A case may name several.
- **Call**: the iFlow whose endpoint is called, and the method (`POST`, `GET`, …).
- **Input**: the headers and the body sent. Mark an input you wrote yourself with `drafted` (see "Inputs").
- **Expected response**: the status and body the caller gets, taken from the design.
- **Expected message log**: the message status (`Completed`, `Failed`, `Escalated`) and the Message log rows that must be written in this case, with their values.
- **Run**: `auto` (can be run as it is), `setup: <what>` (needs a change on the tenant first, see "Setup cases"), or `manual: <why>` (this skill does not run it).
- **Side effects**: what the call changes outside the iFlow (data created, changed or deleted in a receiver), or `none`.

## From the design to cases

| Design | Cases |
|---|---|
| Flow table and diagram: each route of a Router, including the default route | One case per route. The input meets the route's condition (the condition is on the diagram's edge). Expected: the response and log status of a successful run |
| Errors table: each row | One case per row. Expected response: the row's "Caller gets". Expected message log: the row's "Message status", the Message log rows written On error, and what the row's "Operations notice" writes to the message log (a Custom Status, a custom header property). A notice outside the message log (a mail, an alert in SAP Cloud ALM, a collecting or common error-handling iFlow) is not checked: it goes to `## Design rows not checked` |
| Message log table | No cases of its own. Each row goes into the Expected message log of the cases where it is written: Always rows into every case, On error rows into the error cases |
| Interface sections (several iFlows) | In `## End to end`: one successful case through caller and callee, and one case per kind of callee error in the Interface's "Errors" line, checking what the caller gets |
| 3. Externalized | No cases. The configured values in use are recorded at the top of the report |
| 4. Build order | The order in which the sections are run: the callee before its caller |
| 5. Questions: an `Open` question the person chose to leave open | No cases for the rows it names: they go to `## Design rows not checked` with the reason `open question Q<n>` |

Every row of the Flow routes, the Errors table, the Message log table and the Interface sections ends up in a case, or in `## Design rows not checked` with the reason.

## Expected values come from the design only

- Take every expected value from the design file. Never invent one: a case whose expectation is guessed decides nothing.
- When the design does not fix a value (for example an Errors row that says "own reply" without the body), write `not specified in the design` in that part of the column and check only what the design fixes.
- When an expectation looks wrong, say so to the person and point to the design: the design is changed with cpi-iflow-design, not in the test cases.

## Inputs

An input is test data, not an expectation, so it may be drafted:

- Draw it from section 0 (Assumptions: data formats), the route conditions, the Interface sections, and the iFlow on the tenant when it can be read.
- Mark every drafted input with `drafted`. The person sees them when they approve the run.
- For an error case, draft the input that causes the error when the design says what causes it (for example a body that fails validation, or a key the receiver does not know, so that it answers 404).

## Side effects, setup and manual cases

- **Side effects.** A call that makes a receiver create, change or delete data has its Side effects column filled. Whether the receiver is a test system is the person's call: list these cases when asking to run.
- **Setup cases.** "No answer" from a receiver can be caused by setting the receiver's externalized Address to an address that does not answer. Through the Cloud Connector, a Location ID that does not exist does not cause it: the connectivity proxy answers with HTTP 503 itself, which the iFlow treats like an error answer of the receiver. This changes the tenant's configuration, so the case is `setup: <parameter> → <value>`: ask before each one, set the value back afterwards and redeploy. A value that is not externalized is never changed (the test does not rewrite the iFlow): the case is `manual`.
- **Receiver answered with an error status.** When an input makes the receiver answer with the error (the design says what causes it, as above), the case is `auto`. Otherwise the case is `manual: needs the receiver to answer with an error`.
- **Another credential.** An error that needs a different credential (for example a 401 from a wrong password) is `manual: needs another credential`. The test never creates or changes Security Material, and never switches a credential parameter to a credential it would have to create.
- **Errors no call can cause.** An Errors row that no input and no externalized value can cause (for example a script or an expression that fails) is `manual: cannot be caused from outside` and is listed in `## Design rows not checked`.
- **iFlows that cannot be called.** An iFlow started by a timer, or reached only through ProcessDirect, is not called directly. A ProcessDirect callee is checked through the End to end cases. When its caller is outside the design but listed in "Related systems and flows" with an HTTP endpoint, the End to end cases call that caller: the expected response is what this design says reaches the caller, and everything the caller itself does with it is `not specified in the design`; the callee's message status is checked in its own message log. Find it by the correlation ID of the caller's message (for example the response header `sap_mplcorrelationid`) when the message log search allows it; otherwise by iFlow name and time, and say so in the report, because another message in the same minutes can be taken by mistake. Without such a caller, the callee's cases are `manual: no caller to send through`. For a callee inside the design: its successful case is the End to end successful case (`E2E-1`), and each of its Errors rows becomes an End to end case when the caller can cause it, or goes to the report's "Design rows not checked". Its own section then lists only these references, not cases of its own. A timer iFlow is checked by reading the message log of its next run, or `manual`.
- **Data left from earlier runs.** When a data store or a variable left by an earlier run changes the result, deleting it is a setup step: ask first.
- **A value that was not set back.** If setting a value back or the redeploy fails, stop the run: the remaining cases of that iFlow and of the iFlows that call it are `Blocked` (they would run against the wrong value), the remaining setup cases are `Not run`, and put the parameter, its current value and its original value at the top of the report and in the conversation.

## Example

A design `Global_Order_Shop_to_ERP` with one iFlow `Global_Order_Shop_to_ERP`: a Router on the header `orderType` (route `type = B2B` to a Request Reply to the ERP whose reply is passed back to the shop; default route to an own reply with status 400 and the body "not supported"), an Errors table with two rows for the ERP call (answered with an error status: own reply 502, status Failed; no answer: own reply 504, status Failed; neither row fixes the body), and a Message log row `orderId` (the order's ID) written Always. Every expected value below comes from these sentences; what they leave open is `not specified in the design`.

```markdown
# Global_Order_Shop_to_ERP: test cases

Source: design.md, Global_Order_Shop_to_ERP version 1.0.0

## iFlow: Global_Order_Shop_to_ERP

| ID | From design | Call | Input | Expected response | Expected message log | Run | Side effects |
|---|---|---|---|---|---|---|---|
| Order-1 | Flow route 3 → 4 | Global_Order_Shop_to_ERP, POST | `orderType: B2B`; order XML with `orderId` 1001 (drafted) | the ERP's reply passed through; status and body not specified in the design | Completed; `orderId` = 1001 | auto | Creates an order in the ERP |
| Order-2 | Flow route 3 → 6 (default) | Global_Order_Shop_to_ERP, POST | `orderType: B2C`; same body (drafted) | 400, `not supported` | Completed; `orderId` = 1001 | auto | none |
| Order-3 | Errors row 1 | Global_Order_Shop_to_ERP, POST | as Order-1 | 502, body not specified in the design | Failed; `orderId` = 1001 | manual: needs the receiver to answer with an error | — |
| Order-4 | Errors row 2 | Global_Order_Shop_to_ERP, POST | as Order-1 | 504, body not specified in the design | Failed; `orderId` = 1001 | setup: `ERP_Address` → an address that does not answer | none |
```
