# Project Management CLI Tool

A Python command-line application for managing users, projects, and tasks.
Data is persisted locally in JSON files.

---

## Setup

### Prerequisites
- Python 3.10+

### Install dependencies

```bash
pip install -r requirements.txt
```

> Dependencies: `tabulate`, `colorama` (used for display), `pytest` (for tests).
> If `pytest` is unavailable, tests run with the built-in `unittest` module instead.

### Project structure

```
project_tracker/
├── main.py              # CLI entry point
├── requirements.txt
├── README.md
├── models/
│   ├── __init__.py
│   ├── user.py          # Person base class + User
│   ├── project.py       # Project class
│   └── task.py          # Task class
├── utils/
│   ├── __init__.py
│   ├── storage.py       # JSON file I/O
│   └── display.py       # Pretty-print tables
├── data/                # Auto-created; holds users.json & projects.json
└── tests/
    └── test_models.py   # Unit tests
```

---

## CLI Commands

All commands are run from the project root:

```bash
python main.py <command> [options]
```

### User commands

| Command | Options | Description |
|---|---|---|
| `add-user` | `--name NAME --email EMAIL` | Create a new user |
| `list-users` | — | Display all users |
| `delete-user` | `--name NAME` | Delete a user by name |

**Examples:**
```bash
python main.py add-user --name "Alex" --email "alex@example.com"
python main.py list-users
python main.py delete-user --name "Alex"
```

### Project commands

| Command | Options | Description |
|---|---|---|
| `add-project` | `--user USER --title TITLE [--description DESC] [--due-date DATE]` | Add a project to a user |
| `list-projects` | `[--user USER]` | List all (or a user's) projects |
| `delete-project` | `--title TITLE` | Delete a project by title |
| `search-projects` | `--keyword KEYWORD` | Search projects by title or description |

**Examples:**
```bash
python main.py add-project --user "Alex" --title "CLI Tool" --due-date "2025-12-31"
python main.py list-projects
python main.py list-projects --user "Alex"
python main.py search-projects --keyword "CLI"
python main.py delete-project --title "CLI Tool"
```

### Task commands

| Command | Options | Description |
|---|---|---|
| `add-task` | `--project TITLE --title TITLE [--assign NAME]` | Add a task to a project |
| `list-tasks` | `--project TITLE` | List all tasks in a project |
| `complete-task` | `--project TITLE --task TITLE` | Mark a task as complete |
| `update-task` | `--project TITLE --task TITLE [--status STATUS] [--assign NAME]` | Update task status or assignee |

Valid statuses: `pending`, `in-progress`, `complete`

**Examples:**
```bash
python main.py add-task --project "CLI Tool" --title "Implement add-task" --assign "Alex"
python main.py list-tasks --project "CLI Tool"
python main.py complete-task --project "CLI Tool" --task "Implement add-task"
python main.py update-task --project "CLI Tool" --task "Write tests" --status "in-progress"
```

---

## Running Tests

```bash
# With unittest (no extra dependencies needed)
python -m unittest discover -s tests -v

# With pytest (if installed)
python -m pytest tests/ -v
```

Expected: **19 tests, all passing**.

---

## Features

- **OOP design**: `Person → User`, `Project`, `Task` with properties and validation
- **Relationships**: User → many Projects → many Tasks
- **Persistence**: JSON files auto-saved on every write operation
- **Pretty output**: colour-coded tables via `tabulate` + `colorama`
- **Error handling**: try/except around all file I/O; user-friendly error messages
- **Search**: keyword search across project titles and descriptions

## Known Issues / Limitations

- User names must be unique (used as lookup keys).
- Project titles must be unique across all users.
- No interactive/REPL mode; all commands are single-shot CLI invocations.
- Date fields are stored as plain strings; no date validation is enforced.
