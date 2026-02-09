import re

from src.dsl.models import Block, Diagnostic, Document, Symbol

# ---------- Parser ----------

_BLOCK_HEADER_RE = re.compile(r"^(user|tag|task)\s+([a-zA-Z_][\w\-]*)\s*\{$")
_PROPERTY_RE = re.compile(r"^([a-zA-Z_][\w\-]*)\s*:\s*(.+)$")


class Parser:
    def parse(self, text: str) -> Document:
        document = Document()
        current_block: Block | None = None

        lines = text.splitlines()

        for line_no, raw_line in enumerate(lines):
            line = raw_line.strip()

            # Ignore empty lines & comments
            if not line or line.startswith("#"):
                continue

            # --------------------
            # Block closing
            # --------------------
            if line == "}":
                if not current_block:
                    document.diagnostics.append(
                        Diagnostic.error(
                            line=line_no,
                            column=0,
                            message="Unexpected closing brace '}'"
                        )
                    )
                else:
                    current_block.end_line = line_no
                    document.blocks.append(current_block)
                    current_block = None
                continue

            # --------------------
            # Block header
            # --------------------
            header_match = _BLOCK_HEADER_RE.match(line)
            if header_match:
                if current_block:
                    document.diagnostics.append(
                        Diagnostic.error(
                            line=line_no,
                            column=0,
                            message="Nested blocks are not allowed"
                        )
                    )
                    continue

                kind, name = header_match.groups()

                # Duplicate symbol
                if name in document.symbols[kind]:
                    document.diagnostics.append(
                        Diagnostic.warning(
                            line=line_no,
                            column=line.find(name),
                            message=f"Duplicate {kind} '{name}'"
                        )
                    )
                else:
                    document.symbols[kind][name] = Symbol(
                        name=name,
                        kind=kind,
                        line=line_no,
                        column=line.find(name),
                    )

                current_block = Block(
                    kind=kind,
                    name=name,
                    start_line=line_no
                )
                continue

            # --------------------
            # Property
            # --------------------
            property_match = _PROPERTY_RE.match(line)
            if property_match:
                if not current_block:
                    document.diagnostics.append(
                        Diagnostic.error(
                            line=line_no,
                            column=0,
                            message="Property declared outside of a block"
                        )
                    )
                    continue

                key, value = property_match.groups()

                if key in current_block.properties:
                    document.diagnostics.append(
                        Diagnostic.warning(
                            line=line_no,
                            column=line.find(key),
                            message=f"Duplicate property '{key}'"
                        )
                    )
                    continue

                parsed_value = self._parse_value(
                    value=value,
                    line_no=line_no,
                    column=line.find(value),
                    document=document,
                )

                current_block.properties[key] = parsed_value
                continue

            # --------------------
            # Unknown syntax
            # --------------------
            document.diagnostics.append(
                Diagnostic.error(
                    line=line_no,
                    column=0,
                    message="Unrecognized syntax"
                )
            )

        # --------------------
        # Unclosed block
        # --------------------
        if current_block:
            document.diagnostics.append(
                Diagnostic.error(
                    line=current_block.start_line,
                    column=0,
                    message=f"Block '{current_block.name}' is not closed"
                )
            )

        return document

    # ---------- Value parsing ----------

    def _parse_value(self, value: str, line_no: int, column: int, document: Document):
        value = value.strip()

        # String
        if value.startswith('"') and value.endswith('"'):
            return value[1:-1]

        # List
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            if not inner:
                return []

            return [item.strip() for item in inner.split(",")]

        # Identifier / keyword
        return value
