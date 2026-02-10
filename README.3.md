# Enhancing our Language Server Protocol — 

The aim is now to extend the feature of our server. For this purpose and to complete the interaction, we'll focus on formating a document.



## 1. The feature

In the `examples` folder, you will find a new `format.todo` file that should be used for a start.
What we want for this first implementation is to focus on formatting users by following a few rules:
- users should be ordered by ID
- user properties should be ordered by key

## 2. Your turn!

Microsoft's specifications can be found [here](https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/#textDocument_formatting)

### 2.1 Start with the client
It will be easier for you to start from the client so that we enable the communication once and for all.
A typical message would look like the following: 
```json
{
    "jsonrpc": "2.0",
    "method": "textDocument/formatting",
    "id": 2,
    "params": {
        "textDocument": {
            "uri": "filepath"
        },
        "options": {
            "tabSize": 2,
            "insertSpaces": true
        }
    }
}
```

The server will not be providing naturally any information, so you may want to consider having a callback that process a `$.result.newText` field 
when present.

### 2.2 Updating the server
The feature you're looking for is 
```py
@server.feature(lsp_types.TEXT_DOCUMENT_FORMATTING)
async def format_document(ls: TODOLSPServer, params: lsp_types.DocumentFormattingParams) -> list[lsp_types.TextEdit]: 
```

Have fun!

## 3. What's next ?
If you feel like you want to explore further, you can have a go with Goto Definition, Hover, or code completion!
