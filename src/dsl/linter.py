from src.dsl.models import Document, DocumentIssue


class Linter:
    def lint(self, document: Document) -> Document:
        self._lint_users(document)
        self._lint_tasks(document)
        return document

    # --------------------
    # User rules
    # --------------------
    def _lint_users(self, document: Document) -> None:
        for block in document.blocks:
            if block.kind != "user":
                continue

            name = block.properties.get("name")
            role = block.properties.get("role")

            if not name:
                document.diagnostics.append(
                    DocumentIssue.warning(
                        line=block.start_line,
                        column=0,
                        message=f"User '{block.name}' has no name defined"
                    )
                )

            if not role:
                document.diagnostics.append(
                    DocumentIssue.warning(
                        line=block.start_line,
                        column=0,
                        message=f"User '{block.name}' has no role defined"
                    )
                )

    # --------------------
    # Task rules
    # --------------------
    def _lint_tasks(self, document: Document) -> None:
        for block in document.blocks:
            if block.kind != "task":
                continue

            if "assignee" not in block.properties:
                document.diagnostics.append(
                    DocumentIssue.warning(
                        line=block.start_line,
                        column=0,
                        message=f"Task '{block.name}' is not explicitly assigned"
                    )
                )
