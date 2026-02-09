# TODO Language – LSP Workshop

This repository contains a **toy domain-specific language (DSL)** designed to demonstrate how to build a **Language Server Protocol (LSP)** implementation step by step.

As the goal of this workshop is **not** to build a complex language nor a complete toolchain for it, we will focus on very common operation
that anyone enjoy using in its favorite IDE. 

---

## 1. The TODO Language

### 1.1 Philosophy

The TODO language is a *toy* DSL which will allow us to focus on how to operate it through a LSP server.
It models a simple **task management domain** with users, tags, and tasksand uses a naive way to represent users, tag and tasks. As such, it is:
- block-based
- human-readable
- easy to parse
- intentionally limited

There are:
- no expressions
- no control flow
- no nested blocks

---

### 1.2 General Syntax

The language is composed of **top-level blocks**:

```todo
<block-type> <identifier> {
  <property>: <value>
}
````

Empty lines and comments are allowed.

```todo
# This is a comment
```

---

### 1.3 Block Types

#### `user`

Defines a user that can be assigned to tasks.

```todo
user alex {
  name: "Alex Dupont"
  role: "developer"
}
```

**Allowed properties**

* `name: string`
* `role: string`

---

#### `tag`

Defines a tag that can be attached to tasks.

```todo
tag lsp-server {
  key: "backend"
  description: "Backend implementation of the LSP server"
}
```

**Allowed properties**

* `key: string`
* `decription: string`

---

#### `task`

Defines a task.

```todo
task prepare_workshop {
  title: "Prepare the LSP workshop"
  assignee: alex
  tags: [lsp, workshop]
  status: in_progress
}
```

**Allowed properties**

* `title: string`
* `assignee: user identifier`
* `tags: [tag identifiers]`
* `status: todo | in_progress | done`

---

### 1.4 Values

| Type       | Example                       |
| ---------- | ----------------------------- |
| String     | `"Some text"`                 |
| Identifier | `alex`, `lsp`                 |
| List       | `[lsp, workshop]`             |
| Enum       | `todo`, `in_progress`, `done` |

---

## 2. Diagnostics

To operate the language, you're offered some tooling:
- a Parser
- a Linter
Both produces diagnostics which can either point to errors or warnings.

All diagnostics are **non-blocking**: the document is always parsed as much as possible.

---

### 2.1 Errors Diagnostics

Parsing errors indicate invalid syntax or structure.

Examples:

* Unknown syntax
* Property declared outside a block
* Unexpected or missing `}`

Example:

```todo
task broken {
  status in_progress   # missing ':'
}
```

➡️ Error:

```
Error: Unrecognized syntax (line X)
```

---

### 2.2 Warning Diagnostics

Linting rules mainly highlight **potential issues** or bad practices, but never the linter will point you out invalid syntax.

#### User warnings

* User has either no `name` or no `role` or none of them

```todo
user alex {
  name: "Alex"
}
```

➡️ Warning:

```
User 'alex' has no role defined
```

---

#### Task warnings

* Task is not explicitly assigned

```todo
task orphan_task {
  status: todo
}
```

➡️ Warning:

```
Task 'orphan_task' is not explicitly assigned
```

---

#### Structural warnings
The linter/parser may warn about non-problematic code that may be confusing to the user such as:
* Duplicate block identifiers
* Duplicate properties

### 2.3 Severity Levels

| Severity | Meaning                         |
| -------- | ------------------------------- |
| Error    | Invalid syntax or structure     |
| Warning  | Valid but potentially incorrect |

These map directly to **LSP diagnostics**.

---

Give it a try by running `just parse examples/workshop.todo`

## 3. Next steps.

Checkout branch **step2** (`git checkout step2`) and open `README.2.md` to learn more!
