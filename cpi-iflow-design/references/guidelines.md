# Design guidelines

What a declared design ([process.md](process.md)) must respect. The list is a first selection, not complete: it covers anti-patterns that are easy to fall into when an AI writes iFlows, and the rules that the tenant's Design Guidelines flagged on this project's samples. SAP's full guidelines start at [Guidelines to Design Enterprise-Grade Integration Flows](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/guidelines-to-design-enterprise-grade-integration-flows-a8cd981.md).

Three groups, by when they apply:

- **A. Decided in the design.** Checked by reviewing the declaration.
- **B. Applied while building.** The declaration states them (names, externalized values, identifiers); whoever builds the iFlow applies them. Some can be checked mechanically.
- **C. Rules for every design.**

"Tenant rule" names a rule of the tenant's **Design Guidelines** (Monitor or the OData API `ExecuteIntegrationDesigntimeArtifactsGuidelines`). Run them on a deployed iFlow to check B items; they are a help, not a pass/fail gate. Several items below have no tenant rule at all (default step names, Groovy overuse, calling the same tenant over HTTP, removing namespaces, too many externalized parameters).

## A. Decided in the design

### A1. Too much or too little scripting
- Use a standard step for every task one exists for (mapping, conversion, splitting, encoding, routing). A script is for what needs the script API or has no graphical step. Too little scripting is also a smell: chains of steps that fight to do what one short script does clearly.
- SAP: [General Scripting Guidelines](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/general-scripting-guidelines-fcbf0f2.md) ("Use standard integration flow steps wherever possible"), [Guidelines for Modifying Content](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/guidelines-for-modifying-content-6a7c9a1.md) ("When to Use What?")
- Check: declaration review. Every Groovy row says in "Why this shape" why no standard step does it.

### A2. One Groovy Script for everything
- Do not put a whole flow (mapping, calls, routing, error handling) into one script. The flow becomes invisible in the designer and in monitoring.
- SAP: [General Scripting Guidelines](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/general-scripting-guidelines-fcbf0f2.md), [Use Scripting Appropriately](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/use-scripting-appropriately-d4dc13c.md)
- Check: declaration review.

### A3. Reinventing what the platform provides
- Do not hand-write what a step, an adapter or the script API already does: parsing and building XML or JSON for a mapping, Base64 or GZip encoding, HTTP calls from a script, putting credentials into headers by script, open-source classes instead of the script API.
- SAP: [General Scripting Guidelines](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/general-scripting-guidelines-fcbf0f2.md) ("Don't access credentials to write them into http headers. Instead, use standard channels with User Credential Artifacts"; "Direct usage of Open Source classes isn't supported")
- Check: declaration review. Tenant rules "Use Only Supported External Libraries" and "Avoid Accessing Secure Parameter" cover parts of it (judgment conditions not checked by this project).

### A4. Removing XML namespaces without a reason
- Keep namespaces. Strip them only when a named receiver requires it, and say so in "Why this shape".
- SAP: no SAP documentation page found yet; the item comes from a Devtoberfest 2026 talk on CPI anti-patterns.
- Check: declaration review.

### A5. Calling an iFlow on the same tenant over HTTP
- Between iFlows on the same tenant use ProcessDirect (synchronous) or JMS queues (asynchronous), not HTTP through the public internet.
- SAP: [Communication between Integration Flows](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/communication-between-integration-flows-ab5db7b.md) ("Use the ProcessDirect adapter for synchronous integration flow-to-integration flow communication")
- Check: declaration review. Each connection between iFlows has an Interface section ([process.md](process.md)).

### A6. No Exception Subprocess
- Every Integration Process (and Local Integration Process) gets an Exception Subprocess. In the main Integration Process, end it with End Message to reply with a custom error, or with Error End when the run must show Failed (no caller waiting for a reply). Which end type it gets follows from the Errors table (A8, A9).
- In a Local Integration Process, end it with Error End. It handles the errors raised inside that process only, and the message then fails: the main process's Exception Subprocess does not run for them (A7).
- SAP: [Handle Errors Gracefully](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/handle-errors-gracefully-42c95f7.md)
- Check: declaration review; tenant rules "Handle Exceptions", "Handle Exceptions in Local Integration Process".

### A7. How the processing is divided
- Group related logic: a Local Integration Process inside one iFlow, or a separate iFlow called through ProcessDirect when the part is reused or must be deployed on its own. Do not nest more than 8 routes in one process.
- Keep the main Integration Process short, so that the flow can be read at a glance. Move steps into a Local Integration Process, called by a Process Call step, when either holds:
  - the main Integration Process would have **more than 7 steps**, not counting the start event, the end events and the Exception Subprocess;
  - a few consecutive steps serve one purpose that has a name (for example "read and map the customer data", "build the response"), even when the main process is shorter.
  The limit of 7 is this skill's rule: SAP gives no number of steps, only the reason (readability and troubleshooting).
- Name each Local Integration Process after its purpose, like a step (B1): `enrichOrders`, not `Local Integration Process 1`. The Process Call step that calls it is named after the same purpose (`callEnrichOrders`).
- Inside a Local Integration Process, SAP does not allow another Local Integration Process, an End Message, a sender or a receiver. So a reply to the caller (End Message) is always built in the main Integration Process, and a Local Integration Process cannot be nested to split further.
- An error raised inside a Local Integration Process does not reach the main process's Exception Subprocess, also when the Local Integration Process's own Exception Subprocess ends with Error End: the message fails, and the steps after the Process Call do not run. SAP's pages do not describe this case; this project found it by deployment. So an error that needs an own error reply or a pass-through (A8) must not be raised inside a Local Integration Process: keep the step that can fail in the main process, or, for a Request Reply, turn off Throw Exception on Failure and route on the status in the main process after the Process Call. Errors inside a Local Integration Process take the form Fail.
- A Request Reply inside a Local Integration Process may call a receiver system. That SAP page does not say so, but this project confirmed it with the HTTP receiver: the call worked, and the headers it set stayed on the message in the main process. For another receiver adapter it is not confirmed yet: when a design puts a call through another adapter into a Local Integration Process, say so in "2. Why this shape" and add it to "5. Questions", so that it is checked before building.
- Prefer a few Local Integration Processes with a clear purpose over many with one or two steps each: a Process Call adds a step of its own.
- SAP: [Apply a Balanced Encapsulation of the Integration Logics](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/apply-a-balanced-encapsulation-of-the-integration-logics-e010db3.md), [Define Local Integration Process](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/define-local-integration-process-520341a.md) ("You cannot use the following integration flow steps within the Local Integration Process step")
- Check: declaration review (count the rows of the main flow table); tenant rule "Use Only Allowed Number of Pools and Flow Steps" (judgment condition not checked by this project).

### A8. What the caller gets on each error
- List every place where the iFlow can fail: each call to a receiver, each validation, mapping and script. For each call to a receiver, list two errors separately: the receiver **answered with an error status** (4xx, 5xx), and **no answer** (connection refused, Cloud Connector down, timeout).
- For each error, decide one of these forms. It goes into the Errors table ([process.md](process.md)):

  | Form | What the caller gets | Message status | How it is built |
  |---|---|---|---|
  | Pass through | The receiver's status and body | Completed (a custom status can mark it as an error, A9) | Throw Exception on Failure off on that receiver; the status is in `CamelHttpResponseCode` |
  | Own error reply | A status and body the design chooses | Completed (the error stays in the log) | Exception Subprocess ending with End Message, or a route that builds the reply |
  | Fail | Through ProcessDirect: an exception whose message is the error text (for an HTTP receiver: the address and status code, not the receiver's body). Through HTTPS: HTTP 500 with a generic text | Failed | Exception Subprocess ending with Error End |
  | No caller | — (timer start or asynchronous sender) | Failed, or Escalated (Escalation End) | Exception Subprocess ending with Error End or Escalation End |

- Give the same kind of error the same form wherever it happens. A business error (the caller sent a key that does not exist, a stale ETag) is one kind whether a read, a preliminary fetch or the write finds it: a caller must not get the backend's 404 from one step and a generic 500 from another.
- An error raised inside a Local Integration Process can only take the form Fail (A7). When it needs another form, the design moves the step to the main process.
- A "no answer" error has no receiver status to pass through: it always raises an exception, also with Throw Exception on Failure off. Decide only whether it ends as Fail or as an own error reply.
- When the user has not said what a caller expects on errors, ask it in "5. Questions" before the other questions that change the flow.
- SAP: [Handle Errors Gracefully](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/handle-errors-gracefully-42c95f7.md) (end event types and the message status each one gives; "Don't Throw Exception on Failure"; exceptions in iFlows connected through ProcessDirect). The caller-side behavior of Error End is in the build skill's references (`exception-subprocess.md`).
- Check: declaration review. Every receiver call has its two rows in the Errors table; the same kind of error has the same form.

### A9. How operations learn about each error
- For each row of the Errors table, decide how the people who run the iFlow notice it. One or more of:

  | Way | What the design decides | SAP |
  |---|---|---|
  | Message status only | The status the error ends with. Only Failed and Escalated show as errors in Monitor and in central monitoring; Completed does not | [Handle Errors Gracefully](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/handle-errors-gracefully-42c95f7.md) |
  | Central monitoring and alerting (SAP Cloud ALM) | Which errors must end Failed or Escalated so that it raises an alert; the alert itself is set up outside the iFlow | [Central Monitoring and Alerting Solutions](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/central-monitoring-and-alerting-solutions-605fc6e.md) |
  | A separate iFlow that collects errors on a schedule | This iFlow raises no alert itself. A timer iFlow reads the message processing logs through the OData API (for example the Failed ones, filtered by a custom header property) and reports them together. The design decides the status and the custom header properties it filters on, and lists the collecting iFlow in "Related systems and flows" (or gives it an Interface section when it is part of the design) | The API: [Message Processing Logs](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/message-processing-logs-827a2d7.md), [Query Options](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/query-options-99f4b70.md) (filter on custom header properties). No SAP guideline page describes the pattern itself |
  | Custom status | The value of the exchange property `SAP_MessageProcessingLogCustomStatus` (for example `BackendError`), set on the errors that end Completed. The status stays Completed; Monitor shows the value as Custom Status and filters on it ("Use More Fields"), and so does the Message Processing Logs API. It is the SAP way to tell an error that ends Completed (pass through, own error reply) from a successful run | [Variant: Exception Subprocess with End Event](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/variant-exception-subprocess-with-end-event-5f7b1c7.md) |
  | Custom header properties | Name and value written to the message processing log, so that the error can be searched and filtered (B6, Message log table) | [Use Custom Header Properties to Search for Message Processing Logs](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/use-custom-header-properties-to-search-for-message-processing-logs-d4b5839.md) |
  | Mail | Recipient and content, sent by the Mail adapter from the Exception Subprocess | [Log the Behavior of an Integration Flow](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/log-the-behavior-of-an-integration-flow-5a3ec6d.md) |
  | A common error-handling iFlow | Called from the Exception Subprocess through ProcessDirect; it does the logging or notifying for several iFlows | [Outsource Exception Handling into a Separate Integration Flow](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/outsource-exception-handling-into-a-separate-integration-flow-7f3bb85.md) |
  | SAP Alert Notification service | No SAP Integration Suite page found on calling it from an iFlow; it would be an HTTP call to the service's API from the Exception Subprocess. When a design uses it, say so in "2. Why this shape" and add it to "5. Questions" | none found |

- A passed-through error ends Completed, so it is invisible to Monitor and central monitoring. If operations must notice it, the design says how (a custom status, a custom header property, a mail, or a different form in A8).
- A synchronous caller cannot get the receiver's answer from a message that ends Failed or Escalated: with Error End and with Escalation End the caller gets an exception ([Escalation End Event Behavior](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/escalation-end-event-behavior-39b4b01.md)). When the user wants both the answer passed through and the message to count as an error, say that, and propose a custom status.
- An error the caller causes and can correct (a wrong key, invalid input) that ends Failed shows up as an alert. When every such call alerts, real failures get lost among them. Decide on purpose which errors alert.
- Write the operations setup once, above the Errors table: who watches the iFlow, with which tool (Monitor, SAP Cloud ALM, a collecting iFlow), and where notifications go. When the user has not said, ask in "5. Questions".
- Check: declaration review. Every row of the Errors table has an Operations notice.

## B. Applied while building

### B1. Default names
- Give every step a name that says what it does; never keep `Content Modifier 1`. SAP's naming conventions suggest a camelCase description for steps (`setContentType`), a pattern for the iFlow ID (`<BusinessUnit|Global>_<BusinessObject>_[<Sender>_to_<Receiver>]`), for channels (`<Protocol>_<Direction>_<OperationDefinition>`) and for participants (`<IntegrationType>_<Application>`).
- SAP: [Naming Conventions](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/naming-conventions-7c00e9b.md)
- Check: declaration review (the flow table names); no tenant rule.

### B2. Too many or too few externalized parameters
- Externalize what changes between landscapes (addresses, credential names, schedules). Keep the interface and the logic fixed (entity names, header names, mappings).
- SAP: [Externalize Volatile Configurations](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/externalize-volatile-configurations-300277d.md)
- Check: declaration review (section 3); tenant rules "Externalize Volatile Configurations for Sender Adapters", "Externalize Volatile Configurations for Receiver Adapters".

### B3. `ESBMessaging.send` everywhere
- Use a dedicated user role for each inbound HTTPS sender (naming pattern `ESBMessaging.send_<InterfaceDescription>_RTCustomRole`), created by the tenant administrator in the User Roles monitor.
- SAP: [Managing User Roles](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/managing-user-roles-4e86f0d.md), [Naming Conventions](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/naming-conventions-7c00e9b.md) ("Custom Roles")
- Check: tenant rule "Avoid Using a Generic User Role for Sender-Side Authorization".

### B4. MPL attachments without a switch
- Do not write payloads into message processing log attachments by default; tenant storage is limited. If a script logs, make it switchable (log level or an externalized parameter).
- SAP: [Create MPL Attachments in Scripts](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/create-mpl-attachments-in-scripts-17dba92.md), [General Scripting Guidelines](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/general-scripting-guidelines-fcbf0f2.md) ("use a switcher")
- Check: tenant rule "Avoid Creating MPL Attachments".

### B5. CSRF protection
- Turn on CSRF protection for an HTTPS sender unless its callers cannot fetch a token; say which in the declaration.
- SAP: [HTTPS Sender Adapter](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/https-sender-adapter-0ae4a78.md) ("CSRF Protected")
- Check: tenant rule "Use CSRF Protection".

### B6. What is written to the message processing log
- Set `SAP_Sender`, `SAP_Receiver`, `SAP_MessageType` and `SAP_ApplicationID` (a business ID, for example the order number) early in the flow.
- Decide also which custom header properties the iFlow writes, **in successful runs as well as on errors**: business attributes that people search or filter messages by (a customer number, a document type, a region), and error details that operations or a collecting iFlow filter on (A9). For each one: name, value, written always or only on error, and what it is used for. They go into the Message log table ([process.md](process.md)).
- When the user has not named any, ask in "5. Questions" which business attributes they want to find messages by, also in successful runs. Do not assume that only errors need them.
- For errors that end Completed, decide also the custom status (`SAP_MessageProcessingLogCustomStatus`, A9): one short value, set only on those errors, and a row in the Message log table.
- Custom header properties are written through the script API (`messageLogFactory`), so a Groovy Script that writes them has the reason A1 asks for. Write them together in one step where possible, not a script per property.
- SAP: [Use Custom Header Properties to Search for Message Processing Logs](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/use-custom-header-properties-to-search-for-message-processing-logs-d4b5839.md), [Log the Behavior of an Integration Flow](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/log-the-behavior-of-an-integration-flow-5a3ec6d.md). That page's tip is to write additional log data only when processing fails, to keep the volume small. A business attribute written in every run is a deliberate exception to it: keep such attributes few and short, and say in "2. Why this shape" why each one is needed in successful runs.
- Check: declaration review (the Message log table); tenant rule "Define Identifiers To Search In Message Processing Logs" (it looks for the four SAP_ headers).

## C. Rules for every design

### C1. Rely only on documented, supported behavior
- Design only with documented, supported features. In scripts, use the script API and native Groovy, not internal or open-source classes.
- SAP: [General Scripting Guidelines](https://github.com/SAP-docs/btp-integration-suite/blob/main/docs/ISuite_Integrations_APIs/general-scripting-guidelines-fcbf0f2.md) ("SAP does only furnish a guarantee for the officially supported script APIs")
- Check: declaration review; for scripts, tenant rules "Use Only Supported External Libraries" and the "Ensure Upgrade Readiness" rules (returned as message keys such as `!UNSUPPORTED_INTERNAL_CLASSES_USAGE!`).
