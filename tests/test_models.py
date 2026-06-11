"""
tests/test_models.py
Unit tests for User, Project, Task models and CLI command logic.
Run with: python -m unittest discover -s tests -v
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models.user import User
from models.project import Project
from models.task import Task


class TestUser(unittest.TestCase):

    def test_create_user(self):
        u = User(name="Alex", email="alex@example.com")
        self.assertEqual(u.name, "Alex")
        self.assertEqual(u.email, "alex@example.com")

    def test_user_str_contains_name_and_id(self):
        u = User(name="Alex", email="alex@example.com", user_id=99)
        self.assertIn("Alex", str(u))
        self.assertIn("#99", str(u))

    def test_user_invalid_email_raises(self):
        u = User(name="Bad", email="good@ok.com")
        with self.assertRaises(ValueError):
            u.email = "notanemail"

    def test_user_empty_name_raises(self):
        u = User(name="Valid", email="v@v.com")
        with self.assertRaises(ValueError):
            u.name = ""

    def test_user_serialisation_round_trip(self):
        u = User(name="Sam", email="sam@example.com", user_id=5)
        u.project_titles = ["Project A"]
        restored = User.from_dict(u.to_dict())
        self.assertEqual(restored.name, "Sam")
        self.assertEqual(restored.user_id, 5)
        self.assertEqual(restored.project_titles, ["Project A"])


class TestTask(unittest.TestCase):

    def test_create_task_defaults(self):
        t = Task(title="Write tests")
        self.assertEqual(t.title, "Write tests")
        self.assertEqual(t.status, "pending")
        self.assertEqual(t.assigned_to, "unassigned")

    def test_complete_task(self):
        t = Task(title="Deploy")
        t.complete()
        self.assertEqual(t.status, "complete")

    def test_invalid_status_raises(self):
        t = Task(title="Fix bug")
        with self.assertRaises(ValueError):
            t.status = "done"

    def test_task_serialisation_round_trip(self):
        t = Task(title="Review PR", assigned_to="Alex", status="in-progress", task_id=10)
        restored = Task.from_dict(t.to_dict())
        self.assertEqual(restored.task_id, 10)
        self.assertEqual(restored.assigned_to, "Alex")
        self.assertEqual(restored.status, "in-progress")

    def test_task_str_contains_title(self):
        t = Task(title="My Task", task_id=3)
        self.assertIn("My Task", str(t))


class TestProject(unittest.TestCase):

    def test_create_project(self):
        p = Project(title="CLI Tool", owner="Alex")
        self.assertEqual(p.title, "CLI Tool")
        self.assertEqual(p.owner, "Alex")
        self.assertEqual(p.tasks, [])

    def test_add_task(self):
        p = Project(title="App", owner="Sam")
        p.add_task(Task(title="Setup DB"))
        self.assertEqual(len(p.tasks), 1)

    def test_get_task_by_title_case_insensitive(self):
        p = Project(title="App", owner="Sam")
        t = Task(title="Write README")
        p.add_task(t)
        self.assertIs(p.get_task_by_title("write readme"), t)

    def test_get_task_by_title_missing_returns_none(self):
        p = Project(title="App", owner="Sam")
        self.assertIsNone(p.get_task_by_title("Nonexistent"))

    def test_pending_and_completed_task_split(self):
        p = Project(title="App", owner="Sam")
        t1 = Task(title="Task 1")
        t2 = Task(title="Task 2")
        t2.complete()
        p.add_task(t1)
        p.add_task(t2)
        self.assertEqual(len(p.pending_tasks()), 1)
        self.assertEqual(len(p.completed_tasks()), 1)

    def test_project_serialisation_round_trip(self):
        p = Project(title="Backend", owner="Alex", description="API work",
                    due_date="2025-12-01", project_id=7)
        p.add_task(Task(title="Design endpoints", task_id=1))
        restored = Project.from_dict(p.to_dict())
        self.assertEqual(restored.project_id, 7)
        self.assertEqual(restored.tasks[0].title, "Design endpoints")

    def test_project_empty_title_raises(self):
        p = Project(title="Valid", owner="X")
        with self.assertRaises(ValueError):
            p.title = ""


class TestIntegration(unittest.TestCase):

    def test_full_workflow_user_project_task(self):
        user = User(name="Jordan", email="jordan@example.com", user_id=1)
        project = Project(title="Website Redesign", owner="Jordan", project_id=1)
        task = Task(title="Create wireframes", assigned_to="Jordan")
        project.add_task(task)
        user.project_titles.append(project.title)

        self.assertIn("Website Redesign", user.project_titles)
        self.assertEqual(len(project.tasks), 1)
        self.assertEqual(project.tasks[0].status, "pending")

        project.tasks[0].complete()
        self.assertEqual(len(project.completed_tasks()), 1)
        self.assertEqual(len(project.pending_tasks()), 0)

    def test_user_project_round_trip(self):
        user = User(name="Pat", email="pat@example.com", user_id=10)
        user.project_titles = ["Alpha"]
        restored = User.from_dict(user.to_dict())
        self.assertEqual(restored.name, "Pat")
        self.assertEqual(restored.project_titles, ["Alpha"])


if __name__ == "__main__":
    unittest.main()
