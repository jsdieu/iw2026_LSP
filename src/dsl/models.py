from __future__ import annotations

import typing as t
from dataclasses import dataclass, field


type Severity = t.Literal["Error", "Warning"]

@dataclass
class DocumentIssue:
    line: int
    column: int
    message: str
    severity: Severity

    @property
    def is_warning(self) -> bool:
        return self.severity == "Warning"

    @property
    def is_error(self) -> bool:
        return self.severity == "Error"

    @classmethod
    def error(cls, line: int, column: int, message: str) -> DocumentIssue:
        return cls(line=line, column=column, message=message, severity="Error")

    @classmethod
    def warning(cls, line: int, column: int, message: str) -> DocumentIssue:
        return cls(line=line, column=column, message=message, severity="Warning")


@dataclass
class Symbol:
    name: str
    kind: str
    line: int
    column: int


@dataclass
class Block:
    kind: str
    name: str
    start_line: int
    end_line: int | None = None
    properties: dict[str, object] = field(default_factory=dict)

type DocumentIssues = list[DocumentIssue]
type Blocks = list[Block]
type SymbolTable = dict[str, Symbol]


@dataclass
class Document:
    blocks: Blocks = field(default_factory=list)
    symbols: dict[str, SymbolTable] = field(default_factory=lambda: {
        "user": {},
        "tag": {},
        "task": {},
    })
    diagnostics: DocumentIssues = field(default_factory=list)

