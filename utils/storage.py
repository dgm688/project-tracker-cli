"""
utils/storage.py
Handles all JSON file I/O for persisting users and projects.
"""

import json
import os

from models.user import User
from models.project import Project
from models.task import Task

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
PROJECTS_FILE = os.path.join(DATA_DIR, "projects.json")


def _ensure_data_dir():
    """Create the data directory if it does not exist."""
    os.makedirs(DATA_DIR, exist_ok=True)


# ── Users ────────────────────────────────────────────────────────────────────

def load_users() -> list[User]:
    """Load all users from the JSON file. Returns an empty list if missing."""
    _ensure_data_dir()
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        users = [User.from_dict(u) for u in raw]
        # Advance class-level ID counter beyond existing IDs
        if users:
            User._id_counter = max(u.user_id for u in users) + 1
        return users
    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, KeyError) as exc:
        print(f"[Warning] Could not parse users.json: {exc}. Starting fresh.")
        return []


def save_users(users: list[User]):
    """Persist all users to the JSON file."""
    _ensure_data_dir()
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump([u.to_dict() for u in users], f, indent=2)


# ── Projects ─────────────────────────────────────────────────────────────────

def load_projects() -> list[Project]:
    """Load all projects (with tasks) from the JSON file."""
    _ensure_data_dir()
    try:
        with open(PROJECTS_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        projects = [Project.from_dict(p) for p in raw]
        if projects:
            Project._id_counter = max(p.project_id for p in projects) + 1
            # Advance Task ID counter
            all_task_ids = [
                t.task_id for p in projects for t in p.tasks
            ]
            if all_task_ids:
                Task._id_counter = max(all_task_ids) + 1
        return projects
    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, KeyError) as exc:
        print(f"[Warning] Could not parse projects.json: {exc}. Starting fresh.")
        return []


def save_projects(projects: list[Project]):
    """Persist all projects (with their tasks) to the JSON file."""
    _ensure_data_dir()
    with open(PROJECTS_FILE, "w", encoding="utf-8") as f:
        json.dump([p.to_dict() for p in projects], f, indent=2)
