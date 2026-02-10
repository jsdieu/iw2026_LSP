import asyncio
import logging

from pygls.lsp.server import LanguageServer
from lsprotocol import types as lsp_types
from src.dsl.parser import Parser
from src.dsl.linter import Linter


class TODOLSPServer(LanguageServer):
    def __init__(self) -> None:
        super().__init__("todo-language", "v0.0.1")
        self._parser = Parser()
        self._linter = Linter()
        self._logger = logging.getLogger("TODOLSPServer")

    def info(self, message: str) -> None:
        self._logger.info(message)

    def warning(self, message: str) -> None:
        self._logger.warning(message)

    def error(self, message: str) -> None:
        self._logger.error(message)

    @property
    def parser(self) -> Parser:
        return self._parser

    @property
    def linter(self) -> Linter:
        return self._linter


server = TODOLSPServer()


@server.feature(lsp_types.TEXT_DOCUMENT_DID_OPEN)
async def did_open(ls: TODOLSPServer, params: lsp_types.DidOpenTextDocumentParams):
    """Text document did open notification."""
    ls.info(f"Text Document Did Open: Validating {params.text_document.uri}...")
    # Get document from workspace
    text_doc = ls.workspace.text_documents[params.text_document.uri]
    document = ls.linter.lint(ls.parser.parse(text_doc.source))
    diagnostics: list[lsp_types.Diagnostic] = []

    for diagnostic in document.diagnostics:
        diagnostics.append(lsp_types.Diagnostic(
            lsp_types.Range(
                start=lsp_types.Position(diagnostic.line, diagnostic.column),
                end=lsp_types.Position(diagnostic.line, diagnostic.column + 1),
            ),
            message=diagnostic.message,
        ))

    # Send diagnostics
    ls.text_document_publish_diagnostics(
        lsp_types.PublishDiagnosticsParams(
            params.text_document.uri,
            diagnostics
        )
    )

def main():
    asyncio.set_event_loop(asyncio.new_event_loop())
    server.start_io()


if __name__ == "__main__":
    main()
