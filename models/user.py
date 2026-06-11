"""
models/user.py
Defines the Person base class and User subclass.
"""


class Person:
    """Base class representing a generic person with a name and email."""

    def __init__(self, name: str, email: str):
        self._name = name
        self._email = email

    @property
    def name(self) -> str:
        """Return the person's name."""
        return self._name

    @name.setter
    def name(self, value: str):
        """Set the person's name after validation."""
        if not value or not value.strip():
            raise ValueError("Name cannot be empty.")
        self._name = value.strip()

    @property
    def email(self) -> str:
        """Return the person's email."""
        return self._email

    @email.setter
    def email(self, value: str):
        """Set email after basic validation."""
        if "@" not in value:
            raise ValueError("Invalid email address.")
        self._email = value.strip()

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self._name!r}, email={self._email!r})"


class User(Person):
    """
    Represents a user in the project tracker system.
    Inherits from Person. Maintains a class-level ID counter.
    """

    _id_counter: int = 1

    def __init__(self, name: str, email: str, user_id: int = None):
        super().__init__(name, email)
        if user_id is not None:
            self.user_id = user_id
        else:
            self.user_id = User._id_counter
            User._id_counter += 1
        # Projects are stored separately; this list is populated at load time.
        self.project_titles: list[str] = []

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Create a User instance from a dictionary (loaded from JSON)."""
        user = cls(data["name"], data["email"], user_id=data["user_id"])
        user.project_titles = data.get("project_titles", [])
        return user

    def to_dict(self) -> dict:
        """Serialise the User to a dictionary for JSON storage."""
        return {
            "user_id": self.user_id,
            "name": self._name,
            "email": self._email,
            "project_titles": self.project_titles,
        }

    def __str__(self) -> str:
        return (
            f"[User #{self.user_id}] {self._name} <{self._email}> "
            f"| Projects: {len(self.project_titles)}"
        )
