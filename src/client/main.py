import os
import subprocess
import json
from contextlib import suppress

import select
import time
import typing as t
from itertools import count

from lsprotocol import converters
import lsprotocol.types as lsp_types


class LSPClient:
    """A minimalistic client for discussing with an LSP server."""

    def __init__(self, server_cmd: list[str]) -> None:
        self.proc = subprocess.Popen(
            server_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        self.next_request_id = count(0)
        self._global_callbacks: dict[str, t.Callable[[dict], None]] = {}
        self._callbacks: dict[str, t.Callable[[dict], None]] = {}

    # ----------------------------------------
    # JSON-RPC LSP <-> Client communication
    # ----------------------------------------
    def send_message(self, message: dict) -> None:
        payload = json.dumps(message)
        msg = f"Content-Length: {len(payload.encode('utf-8'))}\r\n\r\n{payload}"
        self.proc.stdin.write(msg)
        self.proc.stdin.flush()

    def read_messages(self, timeout=0.5) -> list[dict]:
        """Reads all messages from the server"""
        messages = []
        start = time.time()
        while time.time() - start < timeout:
            if select.select([self.proc.stdout], [], [], 0.05)[0]:
                headers = {}
                while True:
                    line = self.proc.stdout.readline()
                    if not line.strip():
                        break
                    key, value = line.split(":", 1)
                    headers[key.strip()] = value.strip()
                length = int(headers.get("Content-Length", 0))
                if length > 0:
                    content = self.proc.stdout.read(length)
                    try:
                        msg = json.loads(content)
                        messages.append(msg)
                    except json.JSONDecodeError:
                        continue
        return messages

    def register_global_callback(self, name: str, callback: t.Callable[[dict], None]) -> None:
        """Adds a callback to process every incoming message."""
        self._global_callbacks[name] = callback

    def deregister_global_callback(self, name: str) -> None:
        with suppress(KeyError):
            del self._global_callbacks[name]

    def register_callback(self, message_type: str, callback: t.Callable[[dict], None]) -> None:
        """Adds a callback to process a specific type of message."""
        self._callbacks[message_type] = callback

    def handle_messages(self, messages: list[dict] | None = None) -> None:
        """Calls all callbacks registered with this LSP client."""
        if messages is None:
            messages = self.read_messages()
        for msg in messages:
            for cb in self._global_callbacks.values():
                cb(msg)
            method = msg.get("method", "")
            callback = self._callbacks.get(method, None)
            if callback is not None:
                callback(msg)

    def process_message(self, cb: t.Callable[[dict], None]) -> None:
        messages = self.read_messages()
        for msg in messages:
            for gcb in self._global_callbacks.values():
                gcb(msg)

            cb(msg)

    def initialize(self):
        """Handshake with the LSP server."""
        print("⏳ Handshaking with the LSP server ...")
        init_req = {
            "jsonrpc": "2.0",
            "id": 0,
            "method": "initialize",
            "params": {
                "processId": None,
                "rootUri": None,
                "capabilities": {},
                "workspaceFolders": None
            }
        }
        self.send_message(init_req)
        self.handle_messages(self.read_messages())

        self.send_message({
            "jsonrpc": "2.0",
            "method": "initialized",
            "params": {}
        })
        print("✅ Server initialized.\n")

    def shutdown(self):
        """End the server gracefully."""
        with suppress(Exception):
            self.proc.terminate()
        print("Client stopped.")


class TerminalLSPDemo:
    """Terminal based LSP client."""

    def __init__(self, client: LSPClient) -> None:
        self.client = client
        self.client.register_global_callback("debug", self.dump_message_callback)
        self.client.register_callback("textDocument/publishDiagnostics", self.publish_diagnostics)

    def dump_message_callback(self, msg: dict) -> None:
        """Debug callback."""
        print("\n--- Received message ---")
        print(json.dumps(msg, indent=2))

    def publish_diagnostics(self, response: dict) -> None:
        converter = converters.get_converter()
        message = converter.structure(response["params"], lsp_types.PublishDiagnosticsParams)
        print(len(message.diagnostics), "issues found")
        for diagnostic in message.diagnostics:
            print(f"At line {diagnostic.range.start.line} - {diagnostic.range.end.line}: {diagnostic.message}")

    def run(self) -> None:
        """Interactive loop."""
        debug = True
        while True:
            print("\nSelect your request :")
            print("0 - turn off debug" if debug else "1 - turn on debug")
            print("1 - didOpen (open a file)")
            print("2 - formatDocument")
            print("3 - quit")
            choice = input("Choice: ").strip()

            match choice:
                case "0":
                    if debug:
                        self.client.deregister_global_callback("debug")
                        debug = False
                    else:
                        self.client.register_global_callback("debug", self.dump_message_callback)
                        debug = True
                case "1":
                    self._handle_did_open()
                case "2":
                    self._handle_format_document()
                case "3":
                    break
                case _:
                    print("Invalid choice")

    def _handle_format_document(self):
        filename = input(f"File path relative to {os.getcwd()} (default: examples/format.todo): ").strip()
        filename = filename or "examples/format.todo"
        uri = f"file:///{filename}"
        self.client.send_message(
            {
                "jsonrpc": "2.0",
                "method": "textDocument/formatting",
                "id": next(self.client.next_request_id),
                "params": {
                    "textDocument": {
                        "uri": uri,
                    },
                    "options": {
                        "tabSize": 2,
                        "insertSpaces": True
                    }
                }
            }
        )
        def dump_new_text(msg: dict) -> None:
            print(msg["result"][0]["newText"])

        self.client.process_message(dump_new_text)

    def _handle_did_open(self):
        filename = input(f"File path relative to {os.getcwd()} (default: examples/workshop.todo): ").strip()
        filename = filename or "examples/workshop.todo"
        try:
            with open(filename, "r") as f:
                text = f.read()
        except FileNotFoundError:
            print("File not found.")
            return
        uri = f"file:///{filename}"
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

if __name__ == "__main__":
    server_command = ["python3", "../lsp/main.py"]
    lsp_client = LSPClient(server_command)
    lsp_client.initialize()

    demo = TerminalLSPDemo(lsp_client)
    demo.run()

    lsp_client.shutdown()
