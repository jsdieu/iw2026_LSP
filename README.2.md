# Language Server Protocol — Python Server Walkthrough

This repository contains a **minimal but fully functional Language Server** written in Python using `pygls`.

The goal of this workshop is to:
- build a **clear mental model** of how an LSP server is structured
- understand how the server reacts to editor events
- prepare you to **extend the server with new features** (starting with formatting)

---

## 1. Big picture reminder: what an LSP server is

At a high level, the Language Server Protocol looks like this:

```
Editor (client)
|
| JSON-RPC over stdio
|
Language Server
```

- The **editor controls the lifecycle**
- The **server reacts to messages**
- Communication is:
  - asynchronous
  - request / response based
  - notification driven
- The server **does not own files**
- The server **does not own UI**

The only thing the server does is:
```
receive messages → compute information → send structured responses
```

Everything else is plumbing.

---

## 2. Server lifecycle: from process start to “live” server

>
> Instruction
> 
> Open the file src/lsp/main.py

Basically, any LSP server is just a process reading JSON from `stdin` and writing JSON to `stdout`.

The lifecycle is entirely driven by the client (the editor).

### 2.1 Process start

When the editor launches the server:
- the Python process starts
- no workspace is known
- no documents are open

At this stage, the server should do almost nothing.

In our server, this corresponds to:
- instantiating the server object
- starting the IO loop

---

### 2.2 `initialize`: capability negotiation

The **first meaningful request** sent by the client is `initialize`

This request:
- tells the server about the workspace
- tells the server about client capabilities
- expects the server to reply with its own capabilities

As you can see, we do **not** handle this request in our code, because `pygls` is nice with us.

> ⚠️ Important rule:
> 
> If a feature is not declared before `initialize` completes, the client will never call it.

This is why feature registration happens **at import time**.

---

### 2.3 `initialized`: server is now live

After `initialize`, the client sends `initialized`.

This is a notification.

From this point on:
- documents may open
- diagnostics may be published
- feature requests may arrive

This is where *real work* begins.

---

## 3. How the server learns about documents

The server does **not** read files from disk.

Instead, the editor pushes document content to the server via notifications.

---

### 3.1 `textDocument/didOpen`

The first document-related event we handle is `textDocument/didOpen`.

The client sends us some information:
- a document URI
- the full document text
- a language identifier
- a version number

At this point, the server has a complete document content with no previous history.
We can now parse the document, validate it and then publish our diagnostics. As you can tell, we
do not keep any state for now.
---

### 3.2 Document state is *your* responsibility

The LSP protocol does not dictate:
- how documents are stored
- how parsing is done
- how state is maintained

In this server:
- `pygls` stores raw document text
- the server parses and lints on demand
- diagnostics are computed eagerly on open

This keeps the mental model simple.

## 4. Running a client

Because we could use VSCode or any IDE to make things looks nice, we'll use a terminal approach to keep the workshop simple enough :) 

>
> Instruction
> 
> Open src/client/main.py
> 
In this module, a working client awaits our implementation.

To illustrate, we'll implement the processing of the `publishDiagnostics` notification.

The client as a main entry point named `run` where a big loop awaits your feedback.
We need to take care of the case `"1"`. So head over this method.

In the body of the `_handle_did_open`, we'll need to send a notification to our server to make it notified that the user
has just opened a document.

### 4.1 Sending textDocument/didOpen

Locate the `raise NotImplementedError()` line.
Replace it with 
```py
self.client.send_message({
    "jsonrpc": "2.0",
    "method": "textDocument/didOpen",
    "params": {
        "textDocument": {
            "uri": uri,
            "languageId": "todo",
            "version": 1,
            "text": text
        }
    }
})
self.client.handle_messages()
```
This serves 2 purpose: 
1. We send the notification
2. we ask our client to read responses

We need to process the responses!

### 4.2 Processing diagnostics
We'll need first to process the answer coming from the server.

Let's spot it.
```
just start-client
```
proceed with didOpen and check the message coming back from the server.
You should have something like:
```text
--- Received message ---
{
  "params": {
    "uri": "file:///examples/workshop.todo",
    "diagnostics": [
      {
        "range": {
          "start": {
            "line": 12,
            "character": 5
          },
          "end": {
            "line": 12,
            "character": 6
          }
        },
        "message": "Duplicate user 'Aria'"
      },
      {
        "range": {
          "start": {
            "line": 8,
            "character": 0
          },
          "end": {
            "line": 8,
            "character": 1
          }
        },
        "message": "User 'Aria' has no role defined"
      },
      {
        "range": {
          "start": {
            "line": 12,
            "character": 0
          },
          "end": {
            "line": 12,
            "character": 1
          }
        },
        "message": "User 'Aria' has no role defined"
      }
    ]
  },
  "method": "textDocument/publishDiagnostics",
  "jsonrpc": "2.0"
}
```

See the method ? We need to implement a handler for this.

Let's add a `print_diagnostics` handler to the `TerminalLSPDemo` client, but first, at the top of the file, add the following import:
```py
from lsprotocol import converters
import lsprotocol.types as lsp_types
```
then, add the handler for diagnostics:
```py
def publish_diagnostics(self, response: dict) -> None:
    converter = converters.get_converter()
    message = converter.structure(response["params"], lsp_types.PublishDiagnosticsParams)
    print(len(message.diagnostics), "issues found")
    for diagnostic in message.diagnostics:
        print(f"At line {diagnostic.range.start.line} - {diagnostic.range.end.line}: {diagnostic.message}")
```

We need to register our handler. In `TerminalLSPDemo.__init__`, add:
```py
    self.client.register_callback("textDocument/publishDiagnostics", self.publish_diagnostics)
```

Restart the client, if you repeat the previous steps, you'll see something like:
```text
3 issues found
At line 12 - 12: Duplicate user 'Aria'
At line 8 - 8: User 'Aria' has no role defined
At line 12 - 12: User 'Aria' has no role defined
```

Congrats!

Play a bit with the file or create a new one and check for the magic.
Once you're done, check out the branch `step3` and open `README.3.md`!