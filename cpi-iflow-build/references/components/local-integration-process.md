# Local Integration Process and Process Call

A Local Integration Process is a separate pool in the iFlow that holds a group of steps with one purpose. The main Integration Process runs it with a Process Call step and continues after it with the same message. When to use one is a design question (cpi-iflow-design, guidelines A7).

## Settings

| UI field | UI choice | Key | Value |
|---|---|---|---|
| Local Integration Process | (the process itself) | `componentVersion` | `1.1` |
| Local Integration Process | (the process itself) | `cmdVariantUri` | `ctype::FlowElementVariant/cname::LocalIntegrationProcess/version::1.1.3` |
| Local Integration Process | (the process itself) | `processType` | `directCall` |
| Local Integration Process > Processing > Transaction Handling | From Calling Process | `transactionalHandling` | `From Calling Process` |
| Local Integration Process > Processing > Timeout (in min) | the default | `transactionTimeout` | `30` |
| Local Integration Process | Name | `name` (on the process and on its participant) | the purpose, for example `prepareWrite` |
| Local Integration Process > Start | (the event itself) | `cmdVariantUri` | `ctype::FlowstepVariant/cname::StartEvent` (no `version::` part) |
| Local Integration Process > Start | (the event itself) | `activityType` | `StartEvent` |
| Local Integration Process > End | (the event itself) | `cmdVariantUri` | `ctype::FlowstepVariant/cname::EndEvent` (no `version::` part) |
| Local Integration Process > End | (the event itself) | `activityType` | `EndEvent` |
| Process Call | (the step itself) | `componentVersion` | `1.0` |
| Process Call | (the step itself) | `activityType` | `ProcessCallElement` |
| Process Call | (the step itself) | `cmdVariantUri` | `ctype::FlowstepVariant/cname::NonLoopingProcess/version::1.0.4` |
| Process Call | (the step itself) | `subActivityType` | `NonLoopingProcess` |
| Process Call > Local Integration Process | the process to call | `processId` | the id of the Local Integration Process, for example `Process_2` (not its name) |

## Pitfalls

- The Local Integration Process starts with a plain Start event and ends with a plain End event. After its End, the main flow continued with the step after the Process Call.
- A Process Call placed at the start of one route of a Router (the other route skipping it), with both routes joining the next step, deployed and ran: only the route with the Process Call ran the Local Integration Process.
- A Request Reply with an HTTP receiver (Basic, Cloud Connector) inside a Local Integration Process deployed and called the receiver. The receiver participant sits outside the pools, as for the main process.
- Headers set inside the Local Integration Process (by a Content Modifier, by a Groovy Script, and the response headers of a Request Reply such as `x-csrf-token`) were still on the message in the main process after the Process Call. With HTTP Session Reuse `onExchange` on the integration flow, a CSRF token fetched inside the Local Integration Process and the `Cookie` header built there were accepted by a write sent from the main process.
- A Request Reply inside a Local Integration Process with Throw Exception on Failure not selected did not raise an error on a backend 404: after the Process Call, the main process had the status in `CamelHttpResponseCode` and the backend's error body, and a Router there could route on the status (see [router.md](router.md)).
- A Router inside a Local Integration Process, with one route through a Content Modifier and the default route with no step, both leading to the process's End, deployed and ran both routes.
- An error raised inside a Local Integration Process did not run the main process's Exception Subprocess, whether the Local Integration Process had no Exception Subprocess of its own or one ending with Error End (Error Start, a Content Modifier, Error End: these steps ran). The steps after the Process Call did not run either, and the message was `FAILED`. The same main Exception Subprocess (Error Start, a Content Modifier, End Message) ran and replied when the error was raised in the main process instead. So the main process cannot reply with its own error to an error from inside a Local Integration Process.
  - Through the HTTPS sender, the caller got HTTP 500 with the text body `An internal server error occured: The MPL ID for the failed message is : <id>`.
  - Through ProcessDirect, with the Local Integration Process's Exception Subprocess ending with Error End, the calling iFlow got the original error text (for example `HTTP operation failed invoking <URL> with statusCode: 404`). See [exception-subprocess.md](exception-subprocess.md).
  - To answer an error with an own reply, keep the step that can fail in the main process, or keep the error from being raised: a Request Reply with Throw Exception on Failure not selected, and a Router after the Process Call (above).
- At log level INFO, a failed message's log lists the Process Call and the steps inside the Local Integration Process by name, in the order they ran, up to the failing one, and then the steps of an Exception Subprocess that ran after it; the last step listed has the status `FAILED`.
- Moving existing steps into a Local Integration Process means removing them from the main process and inserting them again inside it; their settings must be written again in full.
