"""
models/task.py
Defines the Task class representing a unit of work inside a project.
"""

VALID_STATUSES = ("pending", "in-progress", "complete")


class Task:
    """
    Represents a task inside a project.
    Maintains a class-level ID counter.
    """

    _id_counter: int = 1

    def __init__(
        self,
        title: str,
        assigned_to: str = "unassigned",
        status: str = "pending",
        task_id: int = None,
    ):
        self._title = title
        self._assigned_to = assigned_to
        self._status = status
        if task_id is not None:
            self.task_id = task_id
        else:
            self.task_id = Task._id_counter
            Task._id_counter += 1

    # ── Properties ──────────────────────────────────────────────────────────

    @property
    def title(self) -> str:
        """Return the task title."""
        return self._title

    @title.setter
    def title(self, value: str):
        if not value or not value.strip():
            raise ValueError("Task title cannot be empty.")
        self._title = value.strip()

    @property
    def assigned_to(self) -> str:
        """Return who the task is assigned to."""
        return self._assigned_to

    @assigned_to.setter
    def assigned_to(self, value: str):
        self._assigned_to = value.strip() if value else "unassigned"

    @property
    def status(self) -> str:
        """Return the current status of the task."""
        return self._status

    @status.setter
    def status(self, value: str):
        if value not in VALID_STATUSES:
            raise ValueError(f"Status must be one of {VALID_STATUSES}.")
        self._status = value

    # ── Serialisation ────────────────────────────────────────────────────────

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Create a Task from a dictionary."""
        return cls(
            title=data["title"],
            assigned_to=data.get("assigned_to", "unassigned"),
            status=data.get("status", "pending"),
            task_id=data["task_id"],
        )

    def to_dict(self) -> dict:
        """Serialise the Task to a dictionary."""
        return {
            "task_id": self.task_id,
            "title": self._title,
            "assigned_to": self._assigned_to,
            "status": self._status,
        }

    # ── Helpers ──────────────────────────────────────────────────────────────

    def complete(self):
        """Mark the task as complete."""
        self._status = "complete"

    def __str__(self) -> str:
        return (
            f"  [Task #{self.task_id}] {self._title} "
            f"| Assigned: {self._assigned_to} | Status: {self._status}"
        )

    def __repr__(self) -> str:
        return (
            f"Task(id={self.task_id}, title={self._title!r}, status={self._status!r})"
        )
