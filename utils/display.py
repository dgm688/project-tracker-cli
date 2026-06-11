"""
utils/display.py
Pretty-printing helpers using `tabulate` and `colorama` (both pre-installed).
"""

from tabulate import tabulate
from colorama import init, Fore, Style

init(autoreset=True)


def print_success(message: str):
    """Print a green success message."""
    print(Fore.GREEN + Style.BRIGHT + f"✔  {message}")


def print_error(message: str):
    """Print a red error message."""
    print(Fore.RED + Style.BRIGHT + f"✘  {message}")


def print_info(message: str):
    """Print a cyan informational message."""
    print(Fore.CYAN + message)


def print_users_table(users):
    """Render a table of all users."""
    if not users:
        print_info("No users found.")
        return
    headers = ["ID", "Name", "Email", "Projects"]
    rows = [
        [u.user_id, u.name, u.email, len(u.project_titles)]
        for u in users
    ]
    print(Fore.YELLOW + Style.BRIGHT + "\n── Users ──")
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline"))


def print_projects_table(projects, title: str = "Projects"):
    """Render a table of projects."""
    if not projects:
        print_info("No projects found.")
        return
    headers = ["ID", "Title", "Owner", "Due Date", "Tasks", "Done"]
    rows = []
    for p in projects:
        done = sum(1 for t in p.tasks if t.status == "complete")
        rows.append([p.project_id, p.title, p.owner, p.due_date or "—", len(p.tasks), done])
    print(Fore.YELLOW + Style.BRIGHT + f"\n── {title} ──")
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline"))


def print_tasks_table(project):
    """Render a table of tasks inside a project."""
    print(Fore.YELLOW + Style.BRIGHT + f"\n── Project: {project.title} (owner: {project.owner}) ──")
    if not project.tasks:
        print_info("  No tasks yet.")
        return
    status_colors = {
        "pending": Fore.YELLOW,
        "in-progress": Fore.CYAN,
        "complete": Fore.GREEN,
    }
    headers = ["ID", "Title", "Assigned To", "Status"]
    rows = [
        [
            t.task_id,
            t.title,
            t.assigned_to,
            status_colors.get(t.status, "") + t.status + Style.RESET_ALL,
        ]
        for t in project.tasks
    ]
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline"))
