"""
Main entry point for the todo CLI application.

Handles command-line argument parsing and command dispatch.
"""

import argparse
import sys
from .services.task_service import TaskService
from .cli import commands


# Global service instance (persists to ~/.todo-cli/tasks.json)
_service = TaskService()


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure the argument parser.

    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog="todo",
        description="Phase I: Python CLI Todo App - In-memory task management",
        epilog="Part of Hackathon II - The Evolution of Todo"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", help="Task title (required)")
    add_parser.add_argument("description", nargs="?", default="", help="Task description (optional)")

    # View command
    view_parser = subparsers.add_parser("view", help="View all tasks")

    # Complete command
    complete_parser = subparsers.add_parser("complete", help="Mark a task as complete")
    complete_parser.add_argument("id", type=int, help="Task ID")

    # Uncomplete command
    uncomplete_parser = subparsers.add_parser("uncomplete", help="Mark a task as incomplete")
    uncomplete_parser.add_argument("id", type=int, help="Task ID")

    # Update command
    update_parser = subparsers.add_parser("update", help="Update task details")
    update_parser.add_argument("id", type=int, help="Task ID")
    update_parser.add_argument("--title", help="New task title")
    update_parser.add_argument("--description", help="New task description")

    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("id", type=int, help="Task ID")

    return parser


def main():
    """
    Main entry point for the CLI application.

    Parses arguments and dispatches to appropriate command handler.
    """
    parser = create_parser()
    args = parser.parse_args()

    # Show help if no command provided
    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Dispatch to command handlers
    try:
        if args.command == "add":
            commands.add_command(_service, args.title, args.description)
        elif args.command == "view":
            commands.view_command(_service)
        elif args.command == "complete":
            commands.complete_command(_service, args.id)
        elif args.command == "uncomplete":
            commands.uncomplete_command(_service, args.id)
        elif args.command == "update":
            commands.update_command(_service, args.id, args.title, args.description)
        elif args.command == "delete":
            commands.delete_command(_service, args.id)
        else:
            print(f"Error: Unknown command '{args.command}'", file=sys.stderr)
            print("Use 'todo --help' for available commands", file=sys.stderr)
            sys.exit(1)

    except (ValueError, KeyError) as e:
        # Business logic errors (validation, not found, etc.)
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        # Unexpected errors
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
