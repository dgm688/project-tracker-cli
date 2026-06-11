"""
models/project.py
Defines the Project class which owns a collection of Tasks.
"""

from models.task import Task


class Project:
    """
    Represents a project belonging to a user.
    Maintains a class-level ID counter.
    """

    _id_counter: int = 1

    def __init__(
        self,
        title: str,
        owner: str,
        description: str = "",
        due_date: str = "",
        project_id: int = None,
    ):
        self._title = title
        self._owner = owner
        self._description = description
        self._due_date = due_date
        self.tasks: list[Task] = []

        if project_id is not None:
            self.project_id = project_id
        else:
            self.project_id = Project._id_counter
            Project._id_counter += 1

    # ── Properties ──────────────────────────────────────────────────────────

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str):
        if not value or not value.strip():
            raise ValueError("Project title cannot be empty.")
        self._title = value.strip()

    @property
    def owner(self) -> str:
        return self._owner

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str):
        self._description = value

    @property
    def due_date(self) -> str:
        return self._due_date

    @due_date.setter
    def due_date(self, value: str):
        self._due_date = value

    # ── Task management ──────────────────────────────────────────────────────

    def add_task(self, task: Task):
        """Add a Task object to this project."""
        self.tasks.append(task)

    def get_task_by_title(self, title: str) -> Task | None:
        """Return the first task matching the given title (case-insensitive)."""
        for t in self.tasks:
            if t.title.lower() == title.lower():
                return t
        return None

    def get_task_by_id(self, task_id: int) -> Task | None:
        """Return the task matching the given ID."""
        for t in self.tasks:
            if t.task_id == task_id:
                return t
        return None

    def pending_tasks(self) -> list[Task]:
        """Return all tasks that are not complete."""
        return [t for t in self.tasks if t.status != "complete"]

    def completed_tasks(self) -> list[Task]:
        """Return all completed tasks."""
        return [t for t in self.tasks if t.status == "complete"]

    # ── Serialisation ────────────────────────────────────────────────────────

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        """Create a Project (with its tasks) from a dictionary."""
        project = cls(
            title=data["title"],
            owner=data["owner"],
            description=data.get("description", ""),
            due_date=data.get("due_date", ""),
            project_id=data["project_id"],
        )
        for task_data in data.get("tasks", []):
            project.tasks.append(Task.from_dict(task_data))
        return project

    def to_dict(self) -> dict:
        """Serialise the Project and its tasks to a dictionary."""
        return {
            "project_id": self.project_id,
            "title": self._title,
            "owner": self._owner,
            "description": self._description,
            "due_date": self._due_date,
            "tasks": [t.to_dict() for t in self.tasks],
        }

    # ── Display ──────────────────────────────────────────────────────────────

    def __str__(self) -> str:
        due = f" | Due: {self._due_date}" if self._due_date else ""
        return (
            f"[Project #{self.project_id}] {self._title} "
            f"(owner: {self._owner}){due} | Tasks: {len(self.tasks)}"
        )

    def __repr__(self) -> str:
        return f"Project(id={self.project_id}, title={self._title!r}, owner={self._owner!r})"
