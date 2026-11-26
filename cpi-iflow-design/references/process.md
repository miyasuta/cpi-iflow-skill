# Design: declare first, then build

When the user gives a goal ("receive orders from A, map them, send them to B") instead of exact steps, decide which components realize it and in which order, **declare that design, and wait for approval**. Nobody builds anything before that. The design follows SAP's integration flow design guidelines ([guidelines.md](guidelines.md)). It is the design the guidelines call for, not the design that is easiest to build: how the iFlow will be built (in the CPI designer, by another tool, by an AI) never changes it.

Related: [guidelines.md](guidelines.md) (what a good design must respect), [components.md](components.md) (which standard component fits a purpose).

## The design file

The declaration is written to one Markdown file in the user's project: `docs/<design name>/design.md`, where the design name is the iFlow name (B1 in [guidelines.md](guidelines.md)), or a name for the whole design when it spans several iFlows. Create the folder `docs/<design name>/` if it does not exist. The folder belongs to this design: the test skill **cpi-iflow-test** writes its test cases and report next to the design file. If the file already exists, read it first: change it only when it holds this design; otherwise ask for another name.

The file is the only file this skill writes. It never writes `.iflw` XML, scripts or other iFlow files.

In the conversation, show the flow diagram, a short summary (what starts the iFlow, what it does, where it ends) and the file path. Do not paste the whole file into the conversation.

## Presenting, questions, approval

1. **Write the file and present it** as described above.
2. **Ask the questions of section 5 one at a time.** Put the questions of all iFlows into one list; ask first those that change the flow. Ask one question per message, and give only what the decision needs:
   - the question in one sentence, with the iFlow and the rows it affects
   - each option in one line
   - the option you recommend, with a one-sentence reason
   No background, no explanation of the guidelines, no restating of the design: the user asks when they need more.
   If the client offers a way to ask the user a question with options, use it; otherwise ask in a normal message.
3. **After each answer**, update the file: mark the question as answered and change the sections the answer affects. Show the diagram again only when the flow changed. Then ask the next question. A new question that comes up from an answer goes to the end of the list.
4. **When no question is open**, ask for approval of the whole design, with the file path. A question or a correction is not approval: change the file, show the diagram again if the flow changed, and ask again.
5. **End your turn after every question and every request for approval.** Do not build anything, and do not write any file other than the design file, before the user approves.

If something must change after approval (a step cannot work as declared, a new step is needed), change the file, present the change, and wait for approval again.

## Declaration format

The design file is the contract between this skill and whoever builds the iFlow. The build skill **cpi-iflow-build** reads it, so keep the headings, their order and the flow table columns exactly as below. Change this format only together with cpi-iflow-build.

Write the text in the user's language; keep the headings' numbers, step names and component names in English.

````markdown
# <design name>

## Purpose
<one or two sentences: what the design achieves, from where to where>

## Related systems and flows
| Name | Kind | Direction | Connection |
|---|---|---|---|
| <system or iFlow name> | System / iFlow (outside this design) | <calls this iFlow / this iFlow reads from it / this iFlow sends to it / this iFlow calls it> | <adapter and protocol, address or service, authentication type> |

## Design: <iFlow name, see "Naming conventions" in guidelines.md (B1)>

- Version: <the iFlow version this design describes>
- Changes:
  - <version>: <one line: what this version changes>

### 0. Assumptions
- Trigger: <who or what starts the iFlow: sender system and adapter, or a timer>
- Volume: <messages per call or per run, size>
- Receiver: <system, protocol, what it accepts>
- Authentication: <inbound and outbound; credentials the user deploys in Security Material>
- Data: <formats; where the mapping rules come from>
Correct anything that is wrong before approving.

### 1. Flow
```mermaid
<main flow diagram with the Exception Subprocess, see "Flow diagram" below>
```

| # | Step name | Component | Role |
|---|---|---|---|
| 1 | <role-based English name> | <component (+ adapter)> | <what it does> |
| … | | | |
| E | <name> | Exception Subprocess (<steps inside>) | <how errors end> |

#### Local Integration Process L1: <name>
```mermaid
<diagram of L1, with its own Exception Subprocess>
```

| # | Step name | Component | Role |
|---|---|---|---|
| L1.1 | <role-based English name> | <component (+ adapter)> | <what it does> |
| … | | | |
| L1.E | <name> | Exception Subprocess (<steps inside>) | <how errors end> |

#### Errors
- Operations: <who watches the iFlow, with which tool (Monitor, SAP Cloud ALM, a collecting iFlow), where notifications go>

| Where (rows) | Error | Caller gets | Message status | Operations notice |
|---|---|---|---|---|
| <rows> | <receiver answered with an error status / no answer / validation failed / …> | <pass through / own reply: status and body / exception with the error text / — (no caller)> | <Completed / Failed / Escalated> | <status only / alert in SAP Cloud ALM / custom status `<value>` / custom header `<name>` / mail to <whom> / collecting iFlow / common error-handling iFlow> |

#### Message log
| Name | Value | Written when | Used for |
|---|---|---|---|
| SAP_ApplicationID | <business ID> | Always | <Monitor search> |
| SAP_MessageProcessingLogCustomStatus | <value> | On error | <who filters by it> |
| <custom header property> | <value> | Always / On error | <who searches or filters by it> |

### 2. Why this shape
- <component choice> — <guideline it follows, with link>
- <for every Groovy Script: why no standard component does it>

### 3. Externalized
- Externalize: <value — reason (changes per landscape)>
- Keep fixed: <value — reason>

### 4. Build order
- <before building: credentials and other artifacts to deploy>
- <which part (or which iFlow) first, and the test call after each part>

### 5. Questions
- Q1 (rows <#>): <question> — Open
- Q2 (rows <#>): <question> — Answered: <the answer, and what it changed>
````

Rules for the top of the file (one set per file, also when the design spans several iFlows):

- **Purpose**: one or two sentences on why the design exists and what goes from where to where. No steps: those are in the flow.
- **Related systems and flows**: one row for each system and for each iFlow *outside this design* that the design touches: a sender that calls it, a system it reads from or sends to, an existing iFlow it calls or that calls it (for example a common error handler). Connections between the iFlows of this design are not listed here; they have Interface sections.
  - Kind: `System` or `iFlow (outside this design)`.
  - Direction: seen from the design's iFlow (with several iFlows, name it: "`<iFlow>` calls it").
  - Connection: what a reader needs to find the other end, and nothing else: adapter and protocol, address, service or ProcessDirect address, authentication type. No behaviour: what the other end does with a reply or an error, and how errors travel, belong in "0. Assumptions", the Errors table or an Interface section. Never a credential's content.
- Section "0. Assumptions" keeps the details (volume, credentials, data formats); the top of the file is the overview. They must not contradict each other.

Rules for the version (one per `## Design:` section):

- **Version** is the iFlow version this design describes: the version the iFlow gets when it is built from this design. A new iFlow starts at `1.0.0`. For a change to an existing iFlow, give the next version after the one on the tenant.
- **Raise the version before changing the design of an existing iFlow**: a new round of changes starts by setting Version to the next version and adding its line under Changes; then change the sections. Approval covers that version. Never change an approved design without raising the version, unless that version was not built yet.
- **Changes** has one line per version, newest last, saying what the version changes (not how). A new iFlow has the single line `1.0.0: first version`. The full text of older versions is in the project's Git history.
- Major, minor or patch: follow the project's versioning rules; without any, major when callers must change, minor for new behaviour, patch for a fix.

Rules for the flow table:

- One row per step in the order a message passes them. Adapters go in the row of the step they belong to (the sender adapter with the Start row, a receiver adapter with its Request Reply row). The Exception Subprocess is row `E` (inner steps `E1`, `E2`, … if they need their own rows).
- **Step name**: an English name that says what the step does. Never the designer's default (`Content Modifier 1`, `Request Reply 1`). SAP's naming conventions suggest a short camelCase description such as `setContentType` ([guidelines.md](guidelines.md), B1).
- **Component**: the component and the settings that decide its shape (method, authentication type, end event type), because a builder needs them to know what the row is.
- When the design changes an existing iFlow, list its existing steps too and end their Role with "(existing)".

Local Integration Processes (when to use them: [guidelines.md](guidelines.md), A7):

- The main table holds the main Integration Process only. A Process Call is one row there; its Component names the process it calls: `Process Call (→ L1 enrichOrders)`.
- Each Local Integration Process gets its own table under `#### Local Integration Process L<n>: <name>`, below the main table, numbered `L1`, `L2`, … in the order the main flow calls them. Its rows are `L1.1`, `L1.2`, …; its Exception Subprocess is `L1.E` (inner steps `L1.E1`, …).
- A Local Integration Process has no start or end row of its own unless its end type matters: its Exception Subprocess row `L1.E` ends with Error End, and the errors it handles fail the message (the main process's row E does not run for them, [guidelines.md](guidelines.md), A7). In the Errors table, an error raised there has the form Fail; a Request Reply there whose error is passed through has Throw Exception on Failure off.
- Steps a Local Integration Process may not contain (another Local Integration Process, End Message, sender, receiver) never appear in its table ([guidelines.md](guidelines.md), A7).
- Count the main table's rows before writing the file. With more than 7 steps (start event, end events and row E not counted), move a group of steps into a Local Integration Process, or say in "2. Why this shape" why the flow stays in one process.

Rules for the Errors table (what goes in each row: [guidelines.md](guidelines.md), A8 and A9):

- Required in every design, also when every error simply fails the message. It sits below the flow tables (after the Local Integration Process tables).
- One row per place and kind of error. Each call to a receiver has at least two rows: the receiver answered with an error status, and no answer. Where (rows) names the flow table rows, for example `4, 6` or `L1.2`.
- The rows decide the shape of the flow: a Request Reply whose error is passed through has Throw Exception on Failure off (say so in its Component), and the end type of row E (and `L1.E`) matches the Message status of the rows it handles. A notification step named in Operations notice (a mail, a Process Call to a common error-handling iFlow) is a row of the flow table too, usually inside row E.
- The Operations line names the setup once; the Operations notice column says per row what operations see or receive. "Status only" is a valid choice and says that nobody is notified beyond Monitor.
- With several iFlows, the "Errors" line of each Interface section must agree with the callee's Errors table.

Rules for the Message log table ([guidelines.md](guidelines.md), B6):

- Required in every design. It lists the four SAP_ identifiers (with the values the identifier step sets), the custom status if the iFlow sets one, and every custom header property the iFlow writes, with when it is written (Always or On error) and who uses it.
- Every custom status and custom header property named in the Errors table's Operations notice is a row here.
- The step that writes them is a row of the flow table: a Content Modifier for the SAP_ headers; a Groovy Script for custom header properties; a Content Modifier (exchange property) or the same Groovy Script for the custom status. Always: in the main flow. On error: in row E for errors that raise an exception; on the route after the receiver call for errors that end Completed (pass through), since they never reach row E.

Rules for section 5:

- Number the questions `Q1`, `Q2`, … across the whole file (all iFlows), so that each can be asked and answered on its own.
- Each question ends with `Open` or `Answered: <answer>`. An approved design has no `Open` question.

## Flow diagram

The diagram shows the flow at a glance; the table holds what a builder needs. Both describe the same steps: when one changes, change the other.

Write it as a Mermaid `flowchart LR`:

- One node per table row. The node id is `s` plus the row number (`s3`, `sE1`); the label is the row number, the step name and the component without its settings, in double quotes: `s3["3 getSalesOrders<br/>Request Reply"]`.
- Start and end events as circles: `s1(("1 Start (hourly)"))`. A Router as a diamond, with each route's condition on its edge: `s4{"4 routeByType<br/>Router"} -->|"type = A"| s5`.
- Sender and receiver systems as their own nodes with the system name, `sys_s4{{"S/4HANA"}}`, joined to their step by a dotted edge with the adapter: `s3 -. "OData V2" .-> sys_s4`.
- **One diagram for the main Integration Process, and one for each Local Integration Process**, so that each stays readable.
- The Exception Subprocess is in the main diagram, as `subgraph E ["E handleError (Exception Subprocess)"]` holding its inner steps, not joined to the main flow.
- A Local Integration Process gets its own diagram, right below its `#### Local Integration Process L<n>` heading and above its table, with node ids `sL1_1`, `sL1_2`, …. Its own Exception Subprocess is a subgraph in that diagram: `subgraph L1E ["L1.E handleError"]`. In the main diagram, the Process Call is one node whose label names the process: `s3["3 callPrepareOrder<br/>Process Call → L1"]`.

When the design spans several iFlows, add an overview diagram right below "Related systems and flows", before the first `## Design:` section: one node per iFlow, and one edge per Interface section, labelled with the adapter and address.

## Several iFlows

A design may span several iFlows (for example, to reuse a part or to call a common error handler). Write the top of the file once (Purpose, Related systems and flows), the overview diagram, sections 0–5 for each iFlow, plus one **Interface** section for each connection between them:

```markdown
### Interface: <caller> → <callee>
- Adapter: ProcessDirect, address `<address>`
- Request: Body <format and structure>; headers <names>; exchange properties <names, if the callee needs them>
- Response: Body <format>; headers <names>
- Errors: <what the caller gets for each kind of error (as in the callee's Errors table) and how the caller handles it>
```

Build one iFlow at a time. Build the callee first, so the caller can be tested against it. Splitting work *inside* one iFlow is done with Local Integration Processes, not with more iFlows ([guidelines.md](guidelines.md), A7).

## Example

Goal from the user: "Every hour, read the sales orders from S/4HANA through OData, turn them into JSON, and POST them to our order service's REST API."

The file `docs/Global_SalesOrder_S4_to_OrderService/design.md`, as first written (before the questions are asked):

````markdown
# Global_SalesOrder_S4_to_OrderService

## Purpose
Send the sales orders from S/4HANA to the order service every hour, as JSON, so that the order service has the same orders as S/4HANA.

## Related systems and flows
| Name | Kind | Direction | Connection |
|---|---|---|---|
| S/4HANA | System | This iFlow reads from it | OData V2, service API_SALES_ORDER_SRV, entity A_SalesOrder |
| Order service | System | This iFlow sends to it | HTTP POST (REST API), OAuth2 Client Credentials |

## Design: Global_SalesOrder_S4_to_OrderService

- Version: 1.0.0
- Changes:
  - 1.0.0: first version

### 0. Assumptions
- Trigger: a timer, every hour. No system calls this iFlow.
- Source: S/4HANA OData V2 service API_SALES_ORDER_SRV, entity A_SalesOrder; credential deployed by you in Security Material.
- Volume: up to a few hundred orders per run, sent in one POST as a JSON array.
- Receiver: the order service accepts POST with a JSON array; OAuth2 Client Credentials, credential deployed by you.
- Mapping: you provide the field list (S/4HANA field → order service field). No value mapping.

### 1. Flow
```mermaid
flowchart LR
  s1(("1 Start (hourly)")) --> s2["2 setLogIdentifiers<br/>Content Modifier"]
  s2 --> s3["3 getSalesOrders<br/>Request Reply"]
  s3 --> s4["4 mapToOrderService<br/>Message Mapping"]
  s4 --> s5["5 convertToJson<br/>XML to JSON Converter"]
  s5 --> s6["6 setContentType<br/>Content Modifier"]
  s6 --> s7["7 postOrders<br/>Request Reply"]
  s7 --> s8(("8 End"))
  s3 -. "OData V2" .-> sys_s4{{"S/4HANA"}}
  s7 -. "HTTP POST" .-> sys_os{{"Order service"}}
  subgraph E ["E handleError (Exception Subprocess)"]
    sE1(("Error Start")) --> sE2(("Error End"))
  end
```

| # | Step name | Component | Role |
|---|---|---|---|
| 1 | Start (hourly) | Timer start event | Starts a run every hour |
| 2 | setLogIdentifiers | Content Modifier | Sets SAP_Sender, SAP_Receiver, SAP_MessageType, SAP_ApplicationID for searching message logs |
| 3 | getSalesOrders | Request Reply + OData V2 receiver | Reads the sales orders from S/4HANA |
| 4 | mapToOrderService | Message Mapping | Maps the S/4HANA structure to the order service structure |
| 5 | convertToJson | XML to JSON Converter | Changes the format only |
| 6 | setContentType | Content Modifier | Sets Content-Type: application/json |
| 7 | postOrders | Request Reply + HTTP receiver (POST, OAuth2 Client Credentials) | Sends the orders |
| 8 | End | End event | |
| E | handleError | Exception Subprocess (Error Start → Error End) | Ends a failed run as Failed in monitoring |

#### Errors
- Operations: the integration team watches Monitor; whether a failed run also raises an alert is Q3.

| Where (rows) | Error | Caller gets | Message status | Operations notice |
|---|---|---|---|---|
| 3 | S/4HANA answered with an error status | — (no caller) | Failed | Status only (Q3) |
| 3 | No answer from S/4HANA | — (no caller) | Failed | Status only (Q3) |
| 4 | Mapping failed | — (no caller) | Failed | Status only (Q3) |
| 7 | Order service answered with an error status | — (no caller) | Failed | Status only (Q3) |
| 7 | No answer from the order service | — (no caller) | Failed | Status only (Q3) |

#### Message log
| Name | Value | Written when | Used for |
|---|---|---|---|
| SAP_Sender | `S4HANA` | Always | Monitor search |
| SAP_Receiver | `OrderService` | Always | Monitor search |
| SAP_MessageType | `SalesOrder` | Always | Monitor search |
| SAP_ApplicationID | the run's start time (Q4) | Always | Monitor search |

### 2. Why this shape
- Reading S/4HANA: the OData adapter, the standard channel for OData services; no hand-built HTTP calls.
- Mapping: Message Mapping, SAP's recommendation for mapping to a new schema; Converter for a pure format change ("Guidelines for Modifying Content"). No Groovy Script: no step needs the script API.
- Error handling: an Exception Subprocess ("Handle Errors Gracefully"). Error End, not End Message, because no caller waits for a reply and a failed run must show as Failed.
- Identifiers for message monitoring ("Use Custom Header Properties to Search for Message Processing Logs"; tenant rule "Define Identifiers To Search In Message Processing Logs").
- One iFlow, no Local Integration Process: the flow is short and linear.

### 3. Externalized
- Externalize: S/4HANA address and credential name, order service address and credential name, timer schedule — they change per landscape.
- Keep fixed: entity and query options, header names, the mapping, the identifier values — they are part of the interface, not of the landscape.

### 4. Build order
- Before building: you deploy the S/4HANA and order service credentials in Security Material.
- First rows 2–7 with a manual start, and check the JSON that reaches the order service; then the timer (row 1) and row E.

### 5. Questions
- Q1 (rows 1–3): Full load or only orders changed since the last run? Delta needs the last run time stored between runs (more steps). — Open
- Q2 (rows 4–5): Does the order service have an OpenAPI spec? Then Message Mapping can produce JSON directly and row 5 is dropped. — Open
- Q3 (row E, Errors): On failure, is "Failed in monitoring" enough, or do you need a retry or an alert (for example SAP Cloud ALM, or a mail from row E)? — Open
- Q4 (row 2, Message log): Which value for SAP_ApplicationID? A run has many orders; I propose the run's start time. — Open
- Q5 (Message log): Do you want to find runs by anything else, also when they succeed (for example the number of orders sent)? Each one is a custom header property written by a Groovy Script step. — Open
````

Then, in the conversation: the diagram, a two-line summary and the path, followed by the first question only:

```markdown
Q1 of 5 (Global_SalesOrder_S4_to_OrderService, rows 1–3): Full load every hour, or only the orders changed since the last run?
- Full load: no state between runs; the order service must accept orders it already has.
- Delta: only changed orders; adds steps to store the last run time.
Recommended: full load, because it is the simplest start.
```

### Example with Local Integration Processes

Goal from the user: "Our web shop POSTs an order (XML) to CPI. Validate it, map it to the order service's JSON, POST it there, and reply to the shop with the order number in the shop's XML format, or with an error message."

In one process the main flow would have 9 steps (validate, map, convert, set headers, post, convert back, map the response, …), more than 7 ([guidelines.md](guidelines.md), A7). Two groups have a purpose of their own: preparing the request and building the response. Section 1 of the file (the other sections as above):

````markdown
### 1. Flow
```mermaid
flowchart LR
  s1(("1 Start")) --> s2["2 setLogIdentifiers<br/>Content Modifier"]
  s2 --> s3["3 validateOrder<br/>XML Validator"]
  s3 --> s4["4 callPrepareOrder<br/>Process Call → L1"]
  s4 --> s5["5 postOrder<br/>Request Reply"]
  s5 --> s6["6 callBuildResponse<br/>Process Call → L2"]
  s6 --> s7(("7 End"))
  sys_shop{{"Web shop"}} -. "HTTPS" .-> s1
  s5 -. "HTTP POST" .-> sys_os{{"Order service"}}
  subgraph E ["E handleError (Exception Subprocess)"]
    sE1(("Error Start")) --> sE2["writeErrorLog<br/>Groovy Script"] --> sE3["setErrorResponse<br/>Content Modifier"] --> sE4(("End Message"))
  end
```

| # | Step name | Component | Role |
|---|---|---|---|
| 1 | Start | Start event + HTTPS sender | Receives the order from the web shop |
| 2 | setLogIdentifiers | Content Modifier | Sets SAP_Sender, SAP_Receiver, SAP_MessageType, SAP_ApplicationID (the shop's order ID) |
| 3 | validateOrder | XML Validator | Rejects an order that does not match the shop's XSD |
| 4 | callPrepareOrder | Process Call (→ L1 prepareOrder) | Turns the shop order into the order service request |
| 5 | postOrder | Request Reply + HTTP receiver (POST, OAuth2 Client Credentials) | Creates the order |
| 6 | callBuildResponse | Process Call (→ L2 buildResponse) | Turns the reply into the shop's response |
| 7 | End | End event | Replies to the web shop |
| E | handleError | Exception Subprocess (Error Start → writeErrorLog → setErrorResponse → End Message) | Writes the error category to the message log and replies to the web shop with an error message |
| E2 | writeErrorLog | Groovy Script | Writes the custom header property `errorCategory` (see Message log) |
| E3 | setErrorResponse | Content Modifier | Sets the status (see Errors) and the shop's error XML with the error text |

#### Local Integration Process L1: prepareOrder
```mermaid
flowchart LR
  sL1_1["L1.1 mapToOrderService<br/>Message Mapping"] --> sL1_2["L1.2 convertToJson<br/>XML to JSON Converter"]
  sL1_2 --> sL1_3["L1.3 setRequestHeaders<br/>Content Modifier"]
  subgraph L1E ["L1.E handleError"]
    sL1_E1(("Error Start")) --> sL1_E2(("Error End"))
  end
```

| # | Step name | Component | Role |
|---|---|---|---|
| L1.1 | mapToOrderService | Message Mapping | Maps the shop order to the order service structure |
| L1.2 | convertToJson | XML to JSON Converter | Changes the format only |
| L1.3 | setRequestHeaders | Content Modifier | Sets Content-Type: application/json |
| L1.E | handleError | Exception Subprocess (Error Start → Error End) | Fails the message on an error in L1 (row E does not run for it) |

#### Local Integration Process L2: buildResponse
```mermaid
flowchart LR
  sL2_1["L2.1 convertToXml<br/>JSON to XML Converter"] --> sL2_2["L2.2 mapToShopResponse<br/>Message Mapping"]
  subgraph L2E ["L2.E handleError"]
    sL2_E1(("Error Start")) --> sL2_E2(("Error End"))
  end
```

| # | Step name | Component | Role |
|---|---|---|---|
| L2.1 | convertToXml | JSON to XML Converter | Changes the format only |
| L2.2 | mapToShopResponse | Message Mapping | Maps the reply to the shop's response structure with the order number |
| L2.E | handleError | Exception Subprocess (Error Start → Error End) | Fails the message on an error in L2 (row E does not run for it) |

#### Errors
- Operations: the integration team watches Monitor. A collecting iFlow outside this design reads, every hour, the Completed messages that have an `errorCategory` and mails a summary to the team.

| Where (rows) | Error | Caller gets | Message status | Operations notice |
|---|---|---|---|---|
| 3 | The order does not match the shop's XSD | Own reply: 400, shop's error XML with the validation text | Completed | Status only: the shop corrects and resends the order |
| L1.1, L2.2 | Mapping failed | Fail: HTTP 500 with a generic text | Failed | Status only: Failed in Monitor |
| 5 | Order service answered with an error status | Own reply: 502, shop's error XML with the order service's status | Completed | Custom header `errorCategory` = `orderService`, reported by the collecting iFlow |
| 5 | No answer from the order service | Own reply: 503, shop's error XML | Completed | Custom header `errorCategory` = `orderServiceDown`, reported by the collecting iFlow |

#### Message log
| Name | Value | Written when | Used for |
|---|---|---|---|
| SAP_Sender | `WebShop` | Always | Monitor search |
| SAP_Receiver | `OrderService` | Always | Monitor search |
| SAP_MessageType | `Order` | Always | Monitor search |
| SAP_ApplicationID | the shop's order ID | Always | Monitor search |
| errorCategory | `orderService` or `orderServiceDown` | On error (row E2) | Filter of the collecting iFlow |
````

The call to the order service (row 5) stays in the main process because it is what the flow is for, and should be seen at a glance. The validation (row 3) stays there too: a rejected order gets an own reply, and an error raised inside a Local Integration Process cannot get one ([guidelines.md](guidelines.md), A7). A Request Reply inside a Local Integration Process may also call a receiver ([guidelines.md](guidelines.md), A7). The reply to the shop (End, End Message) is in the main process because a Local Integration Process cannot contain an End Message.

The errors the shop can act on end with an own reply, because the shop waits for one: Error End would give it only a generic HTTP 500 ([guidelines.md](guidelines.md), A8). A failed mapping is not one of them: it is a fault of this iFlow, raised inside a Local Integration Process, so it fails the message and shows as Failed in Monitor. The replies end Completed, so operations would not see them in Monitor; the `errorCategory` header lets the collecting iFlow find them, except a rejected order, which the shop corrects itself (A9). The 400 for a rejected order and the 502/503 for the order service tell the shop whether to correct the order or to try again later. The collecting iFlow is a row of "Related systems and flows" in the full file.
