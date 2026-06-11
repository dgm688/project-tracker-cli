"""
main.py
CLI entry point for the Project Management Tool.

Usage examples:
  python main.py add-user --name "Alex" --email "alex@example.com"
  python main.py list-users
  python main.py add-project --user "Alex" --title "CLI Tool" --due-date "2025-12-31"
  python main.py list-projects
  python main.py list-projects --user "Alex"
  python main.py add-task --project "CLI Tool" --title "Implement parser" --assign "Alex"
  python main.py list-tasks --project "CLI Tool"
  python main.py complete-task --project "CLI Tool" --task "Implement parser"
  python main.py update-task --project "CLI Tool" --task "Implement parser" --status "in-progress"
  python main.py delete-user --name "Alex"
  python main.py delete-project --title "CLI Tool"
  python main.py search-projects --keyword "CLI"
"""

import argparse
import sys

from models.user import User
from models.project import Project
from models.task import Task
from utils.storage import load_users, save_users, load_projects, save_projects
from utils.display import (
    print_success,
    print_error,
    print_info,
    print_users_table,
    print_projects_table,
    print_tasks_table,
)


# ── Helper look-ups ──────────────────────────────────────────────────────────

def find_user(users: list[User], name: str) -> User | None:
    """Return a User whose name matches (case-insensitive), or None."""
    for u in users:
        if u.name.lower() == name.lower():
            return u
    return None


def find_project(projects: list[Project], title: str) -> Project | None:
    """Return a Project whose title matches (case-insensitive), or None."""
    for p in projects:
        if p.title.lower() == title.lower():
            return p
    return None


# ── Sub-command handlers ─────────────────────────────────────────────────────

def cmd_add_user(args, users, projects):
    """Create and persist a new user."""
    if find_user(users, args.name):
        print_error(f"A user named '{args.name}' already exists.")
        return
    user = User(name=args.name, email=args.email)
    users.append(user)
    save_users(users)
    print_success(f"User '{user.name}' created (ID #{user.user_id}).")


def cmd_list_users(args, users, projects):
    """Display all users in a formatted table."""
    # Sync project_titles from live project data
    for user in users:
        user.project_titles = [
            p.title for p in projects if p.owner.lower() == user.name.lower()
        ]
    print_users_table(users)


def cmd_delete_user(args, users, projects):
    """Remove a user (and optionally their projects)."""
    user = find_user(users, args.name)
    if not user:
        print_error(f"User '{args.name}' not found.")
        return
    users.remove(user)
    save_users(users)
    print_success(f"User '{args.name}' deleted.")


def cmd_add_project(args, users, projects):
    """Add a new project and associate it with a user."""
    user = find_user(users, args.user)
    if not user:
        print_error(f"User '{args.user}' not found. Create the user first.")
        return
    if find_project(projects, args.title):
        print_error(f"A project titled '{args.title}' already exists.")
        return
    project = Project(
        title=args.title,
        owner=args.user,
        description=args.description or "",
        due_date=args.due_date or "",
    )
    projects.append(project)
    # Update user's project list and persist both stores
    if args.title not in user.project_titles:
        user.project_titles.append(args.title)
    save_projects(projects)
    save_users(users)
    print_success(f"Project '{project.title}' created for user '{args.user}'.")


def cmd_list_projects(args, users, projects):
    """List all projects, or only those belonging to a specific user."""
    if args.user:
        filtered = [p for p in projects if p.owner.lower() == args.user.lower()]
        print_projects_table(filtered, title=f"Projects for '{args.user}'")
    else:
        print_projects_table(projects)


def cmd_delete_project(args, users, projects):
    """Remove a project by title."""
    project = find_project(projects, args.title)
    if not project:
        print_error(f"Project '{args.title}' not found.")
        return
    # Remove title from owner's project list
    owner = find_user(users, project.owner)
    if owner and args.title in owner.project_titles:
        owner.project_titles.remove(args.title)
    projects.remove(project)
    save_projects(projects)
    save_users(users)
    print_success(f"Project '{args.title}' deleted.")


def cmd_add_task(args, users, projects):
    """Add a task to a project."""
    project = find_project(projects, args.project)
    if not project:
        print_error(f"Project '{args.project}' not found.")
        return
    if project.get_task_by_title(args.title):
        print_error(f"Task '{args.title}' already exists in project '{args.project}'.")
        return
    task = Task(
        title=args.title,
        assigned_to=args.assign or "unassigned",
        status="pending",
    )
    project.add_task(task)
    save_projects(projects)
    print_success(
        f"Task '{task.title}' added to project '{args.project}' "
        f"(assigned to: {task.assigned_to})."
    )


def cmd_list_tasks(args, users, projects):
    """List all tasks for a given project."""
    project = find_project(projects, args.project)
    if not project:
        print_error(f"Project '{args.project}' not found.")
        return
    print_tasks_table(project)


def cmd_complete_task(args, users, projects):
    """Mark a task as complete."""
    project = find_project(projects, args.project)
    if not project:
        print_error(f"Project '{args.project}' not found.")
        return
    task = project.get_task_by_title(args.task)
    if not task:
        print_error(f"Task '{args.task}' not found in project '{args.project}'.")
        return
    task.complete()
    save_projects(projects)
    print_success(f"Task '{args.task}' marked as complete.")


def cmd_update_task(args, users, projects):
    """Update the status or assignee of a task."""
    project = find_project(projects, args.project)
    if not project:
        print_error(f"Project '{args.project}' not found.")
        return
    task = project.get_task_by_title(args.task)
    if not task:
        print_error(f"Task '{args.task}' not found in project '{args.project}'.")
        return
    changed = False
    if args.status:
        try:
            task.status = args.status
            changed = True
        except ValueError as exc:
            print_error(str(exc))
            return
    if args.assign:
        task.assigned_to = args.assign
        changed = True
    if changed:
        save_projects(projects)
        print_success(f"Task '{args.task}' updated.")
    else:
        print_info("Nothing to update. Provide --status or --assign.")


def cmd_search_projects(args, users, projects):
    """Search projects by keyword in title or description."""
    kw = args.keyword.lower()
    results = [
        p for p in projects
        if kw in p.title.lower() or kw in p.description.lower()
    ]
    print_projects_table(results, title=f"Search results for '{args.keyword}'")


# ── Parser setup ─────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """Build and return the top-level argument parser with all subcommands."""
    parser = argparse.ArgumentParser(
        prog="project-tracker",
        description="CLI Project Management Tool",
    )
    sub = parser.add_subparsers(dest="command", metavar="<command>")
    sub.required = True

    # add-user
    p_add_user = sub.add_parser("add-user", help="Create a new user")
    p_add_user.add_argument("--name", required=True, help="User's full name")
    p_add_user.add_argument("--email", required=True, help="User's email address")

    # list-users
    sub.add_parser("list-users", help="List all users")

    # delete-user
    p_del_user = sub.add_parser("delete-user", help="Delete a user by name")
    p_del_user.add_argument("--name", required=True, help="Name of the user to delete")

    # add-project
    p_add_proj = sub.add_parser("add-project", help="Add a project to a user")
    p_add_proj.add_argument("--user", required=True, help="Owner's name")
    p_add_proj.add_argument("--title", required=True, help="Project title")
    p_add_proj.add_argument("--description", default="", help="Short description")
    p_add_proj.add_argument("--due-date", default="", help="Due date (YYYY-MM-DD)")

    # list-projects
    p_list_proj = sub.add_parser("list-projects", help="List projects")
    p_list_proj.add_argument("--user", default="", help="Filter by user name")

    # delete-project
    p_del_proj = sub.add_parser("delete-project", help="Delete a project by title")
    p_del_proj.add_argument("--title", required=True, help="Project title")

    # add-task
    p_add_task = sub.add_parser("add-task", help="Add a task to a project")
    p_add_task.add_argument("--project", required=True, help="Project title")
    p_add_task.add_argument("--title", required=True, help="Task title")
    p_add_task.add_argument("--assign", default="unassigned", help="Assignee name")

    # list-tasks
    p_list_tasks = sub.add_parser("list-tasks", help="List tasks for a project")
    p_list_tasks.add_argument("--project", required=True, help="Project title")

    # complete-task
    p_complete = sub.add_parser("complete-task", help="Mark a task as complete")
    p_complete.add_argument("--project", required=True, help="Project title")
    p_complete.add_argument("--task", required=True, help="Task title")

    # update-task
    p_update = sub.add_parser("update-task", help="Update a task's status or assignee")
    p_update.add_argument("--project", required=True, help="Project title")
    p_update.add_argument("--task", required=True, help="Task title")
    p_update.add_argument(
        "--status",
        choices=["pending", "in-progress", "complete"],
        help="New status",
    )
    p_update.add_argument("--assign", default="", help="New assignee name")

    # search-projects
    p_search = sub.add_parser("search-projects", help="Search projects by keyword")
    p_search.add_argument("--keyword", required=True, help="Keyword to search for")

    return parser


# ── Dispatch table ────────────────────────────────────────────────────────────

COMMAND_MAP = {
    "add-user": cmd_add_user,
    "list-users": cmd_list_users,
    "delete-user": cmd_delete_user,
    "add-project": cmd_add_project,
    "list-projects": cmd_list_projects,
    "delete-project": cmd_delete_project,
    "add-task": cmd_add_task,
    "list-tasks": cmd_list_tasks,
    "complete-task": cmd_complete_task,
    "update-task": cmd_update_task,
    "search-projects": cmd_search_projects,
}


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    """Load data, parse arguments, and dispatch to the correct handler."""
    parser = build_parser()
    args = parser.parse_args()

    users = load_users()
    projects = load_projects()

    handler = COMMAND_MAP.get(args.command)
    if handler:
        handler(args, users, projects)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
