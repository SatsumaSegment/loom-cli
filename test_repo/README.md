# TaskBox

A lightweight, zero-dependency command-line task manager written in Python. Tasks are stored locally in a JSON file and managed through simple subcommands.

## Goals & Constraints

- **Python 3.10+** standard library only (`argparse`, `json`, `pathlib`, `datetime`, `unittest`). Do not add third-party packages.
- Keep business logic cleanly separated from CLI argument parsing so functions are easy to test.
- Default storage path should be `~/.taskbox/tasks.json`, overridable via a `--file` CLI option (or environment variable `TASKBOX_FILE`) for isolated testing.

## Project Structure

```text
taskbox/
├── taskbox/
│   ├── __init__.py
│   ├── storage.py      # Load/save tasks from JSON safely
│   ├── models.py       # Task dataclass & validation helpers
│   └── cli.py          # argparse entry point and output formatting
├── tests/
│   └── test_taskbox.py # Unit tests using temporary JSON files
├── main.py             # Convenience runner (`python main.py ...`)
└── README.md