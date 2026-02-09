import sys
import time
from pathlib import Path

from src.dsl.linter import Linter
from src.dsl.parser import Parser


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: todo-parser <file.todo>")
        sys.exit(1)

    file_path = Path(sys.argv[1])

    if not file_path.exists():
        print(f"File not found: {file_path}")
        sys.exit(1)

    text = file_path.read_text(encoding="utf-8")

    start = time.time()
    parser = Parser()
    document = Linter().lint(parser.parse(text))

    # --------------------
    # Diagnostics
    # --------------------
    if document.diagnostics:
        print("Diagnostics:")
        for diag in document.diagnostics:
            print(
                f"  Line {diag.line + 1}, Col {diag.column + 1}: "
                f"{diag.severity} - {diag.message}"
            )
    else:
        print("No diagnostics.")

    print()
    end = time.time()
    print("Done in {:.2f}s".format(end - start))
