# Quick Start Guide: Phase I - Python CLI Todo App

**Feature**: Phase I - Python CLI Todo App
**Purpose**: Setup, run, and validate the CLI todo application
**Audience**: Developers, testers, hackathon judges

## Prerequisites

Before starting, ensure you have:
- Python 3.13+ installed
- UV package manager installed
- Terminal/command-line access
- Git (for version control)

**Check versions**:
```bash
python --version  # Should show 3.13 or higher
uv --version      # Should show UV package manager
```

## Setup Instructions

### Step 1: Navigate to Project Directory

```bash
cd todo-cli
```

### Step 2: Initialize UV Project (if not already done)

```bash
uv init
```

### Step 3: Install Dependencies (None for Phase I)

Phase I uses only Python standard library, so no external dependencies to install.

### Step 4: Verify Project Structure

Ensure the following structure exists:
```text
todo-cli/
├── src/
│   └── todo_cli/
│       ├── __init__.py
│       ├── main.py
│       ├── models/
│       ├── services/
│       ├── storage/
│       └── cli/
└── pyproject.toml
```

## Running the Application

### Basic Usage

```bash
# From todo-cli directory
python -m src.todo_cli.main <command> [arguments]
```

Or create an alias for convenience:
```bash
alias todo="python -m src.todo_cli.main"
```

Then use:
```bash
todo <command> [arguments]
```

### Available Commands

| Command | Usage | Description |
|---------|-------|-------------|
| `add` | `todo add "Title" ["Description"]` | Add a new task |
| `view` | `todo view` | View all tasks |
| `update` | `todo update <id> --title "New" --description "New desc"` | Update task details |
| `delete` | `todo delete <id>` | Delete a task |
| `complete` | `todo complete <id>` | Mark task as complete |
| `uncomplete` | `todo uncomplete <id>` | Mark task as incomplete |

### Getting Help

```bash
todo --help                # Show all commands
todo add --help            # Show help for specific command
```

## Validation Scenarios

These scenarios correspond to acceptance criteria from [spec.md](spec.md). Follow these steps to validate Phase I implementation.

### User Story 1 - Add and View Tasks (Priority P1)

**Scenario 1.1**: Add task with title only
```bash
# Command
todo add "Buy groceries"

# Expected Output
Task #1 added successfully

# Validation
todo view
# Should show:
# ID | Title          | Description | Status
# ---|----------------|-------------|----------
# 1  | Buy groceries  |             | Incomplete
```

**Scenario 1.2**: Add task with title and description
```bash
# Command
todo add "Write report" "Q4 financial summary"

# Expected Output
Task #2 added successfully

# Validation
todo view
# Should show both tasks with task #2 having description
```

**Scenario 1.3**: View multiple tasks
```bash
# Setup: Add 3 tasks
todo add "Task One" "Description 1"
todo add "Task Two" "Description 2"
todo add "Task Three" "Description 3"

# Command
todo view

# Expected Output (table format)
# ID | Title      | Description   | Status
# ---|------------|---------------|----------
# 1  | Task One   | Description 1 | Incomplete
# 2  | Task Two   | Description 2 | Incomplete
# 3  | Task Three | Description 3 | Incomplete
```

**Scenario 1.4**: View empty task list
```bash
# Setup: Fresh start (no tasks added yet)

# Command
todo view

# Expected Output
No tasks found. Add one with: todo add "Task title"
```

### User Story 2 - Mark Tasks Complete (Priority P2)

**Scenario 2.1**: Mark task as complete
```bash
# Setup
todo add "Buy groceries"

# Command
todo complete 1

# Expected Output
Task #1 marked as complete

# Validation
todo view
# Should show task #1 with Status: Complete
```

**Scenario 2.2**: Mark completed task as incomplete
```bash
# Setup (continuing from 2.1)
# Command
todo uncomplete 1

# Expected Output
Task #1 marked as incomplete

# Validation
todo view
# Should show task #1 with Status: Incomplete
```

**Scenario 2.3**: View mixed complete and incomplete tasks
```bash
# Setup
todo add "Task A"
todo add "Task B"
todo add "Task C"
todo complete 2

# Command
todo view

# Expected Output (clearly distinguished statuses)
# ID | Title  | Description | Status
# ---|--------|-------------|----------
# 1  | Task A |             | Incomplete
# 2  | Task B |             | Complete      ← clearly marked
# 3  | Task C |             | Incomplete
```

### User Story 3 - Update and Delete Tasks (Priority P3)

**Scenario 3.1**: Update task title
```bash
# Setup
todo add "Buy groceries"

# Command
todo update 1 --title "Buy groceries and cook dinner"

# Expected Output
Task #1 updated successfully

# Validation
todo view
# Should show task #1 with new title
```

**Scenario 3.2**: Update task description
```bash
# Setup
todo add "Write report" "Q4 report"

# Command
todo update 1 --description "Q4 financial summary with charts"

# Expected Output
Task #1 updated successfully

# Validation
todo view
# Should show task #1 with new description
```

**Scenario 3.3**: Delete task
```bash
# Setup
todo add "Completed project"

# Command
todo delete 1

# Expected Output
Task #1 deleted successfully

# Validation
todo view
# Should NOT show task #1 anymore
```

**Scenario 3.4**: Error handling - delete non-existent task
```bash
# Command
todo delete 999

# Expected Output (error message to stderr)
Error: Task #999 not found

# Exit code should be 1 (error)
```

### Edge Cases Validation

**Edge Case 1**: Empty title
```bash
# Command
todo add ""

# Expected Output (error message)
Error: Title cannot be empty

# Exit code should be 1
```

**Edge Case 2**: Update non-existent task
```bash
# Command
todo update 999 --title "New title"

# Expected Output (error message)
Error: Task #999 not found

# Exit code should be 1
```

**Edge Case 3**: Complete non-existent task
```bash
# Command
todo complete 999

# Expected Output (error message)
Error: Task #999 not found

# Exit code should be 1
```

**Edge Case 4**: Invalid command
```bash
# Command
todo invalidcommand

# Expected Output (error message)
Error: Unknown command 'invalidcommand'
Use 'todo --help' for available commands

# Exit code should be 1
```

**Edge Case 5**: Data persistence check (in-memory verification)
```bash
# Step 1: Add tasks
todo add "Task 1"
todo add "Task 2"

# Step 2: Exit application
exit

# Step 3: Restart application and view tasks
todo view

# Expected Output
No tasks found. Add one with: todo add "Task title"

# ✅ Validation: Data should be lost (in-memory only, per FR-009)
```

**Edge Case 6**: Long description
```bash
# Command (description > 1000 characters)
todo add "Task with long description" "Lorem ipsum dolor sit amet... [1000+ chars]"

# Expected Output
Task #1 added successfully

# Validation
todo view
# Should display task with full description (may truncate in table view for readability)
```

## Performance Validation

### SC-003: 100+ Tasks Performance

```bash
# Create test script: create_100_tasks.sh
for i in {1..100}; do
  todo add "Task $i" "Description for task $i"
done

# Execute script
bash create_100_tasks.sh

# Test performance
time todo view  # Should complete in < 1 second

# Test update performance
time todo update 50 --title "Updated Task 50"  # Should complete in < 1 second

# Test delete performance
time todo delete 50  # Should complete in < 1 second
```

**Success Criteria**: All operations complete in under 1 second (SC-003).

### SC-001: Add and View Task Speed

```bash
# Time the complete workflow
time (todo add "Test task" && todo view)

# Expected: < 10 seconds (SC-001)
```

### SC-006: Complete Workflow Speed

```bash
# Time complete workflow: add → complete → delete
time (todo add "Workflow test" && todo complete 1 && todo delete 1)

# Expected: < 30 seconds (SC-006)
```

## Success Checklist

Use this checklist to validate Phase I completion:

### Core Functionality
- [ ] Can add task with title only
- [ ] Can add task with title and description
- [ ] Can view all tasks in readable format
- [ ] Can mark task as complete
- [ ] Can mark task as incomplete
- [ ] Can update task title
- [ ] Can update task description
- [ ] Can delete task

### Error Handling
- [ ] Empty title rejected with clear error message
- [ ] Non-existent task ID handled gracefully (update/delete/complete)
- [ ] Invalid commands show helpful error message
- [ ] All errors display to stderr (not stdout)

### Data Management
- [ ] Tasks stored in memory during session
- [ ] Sequential IDs assigned correctly (1, 2, 3...)
- [ ] Data clears on application restart
- [ ] Deleted task IDs not reused

### Performance
- [ ] Handles 100+ tasks without slowdown
- [ ] All operations respond in < 1 second
- [ ] Add + view workflow < 10 seconds
- [ ] Add + complete + delete workflow < 30 seconds

### Output Quality
- [ ] Task list formatted as readable table
- [ ] Status clearly shows Complete vs Incomplete
- [ ] Success messages clear and informative
- [ ] Error messages helpful and actionable

## Troubleshooting

### Issue: "Module not found" error

**Solution**: Ensure you're running from the correct directory and using the right Python path:
```bash
cd todo-cli
python -m src.todo_cli.main <command>
```

### Issue: "Command not recognized"

**Solution**: Check command spelling and arguments:
```bash
todo --help  # See all available commands
```

### Issue: Tasks not persisting

**Expected Behavior**: Phase I uses in-memory storage. Tasks are lost when application exits. This is correct per FR-009 and SC-005.

### Issue: Performance slow with many tasks

**Check**: Are you testing with significantly more than 100 tasks? Performance should be acceptable up to 100+ tasks per SC-003.

## Demo Script (for Hackathon Judges)

Quick demonstration of all features:

```bash
# 1. Show empty state
todo view

# 2. Add tasks
todo add "Prepare presentation" "Slides and demo"
todo add "Review code" "Final quality check"
todo add "Deploy application" "Phase I to demo environment"

# 3. View all tasks
todo view

# 4. Complete first task
todo complete 1
todo view

# 5. Update second task
todo update 2 --title "Complete code review" --description "All modules checked"
todo view

# 6. Delete third task
todo delete 3
todo view

# 7. Show error handling
todo delete 999  # Error: Task not found

# 8. Restart and verify data cleared
exit
todo view  # Should be empty
```

**Expected Duration**: 2-3 minutes for complete demo.

## Next Steps

After validating Phase I:

1. **Document Results**: Note any issues or deviations in validation results
2. **Prepare for Phase II**: Review Phase II requirements (web UI, database, auth)
3. **Archive Phase I**: Tag the working Phase I implementation before starting Phase II
4. **Evolution Planning**: Plan migration strategy from in-memory to database storage

## References

- **Specification**: [spec.md](spec.md) - User stories and requirements
- **Implementation Plan**: [plan.md](plan.md) - Architecture and design decisions
- **Data Model**: [data-model.md](data-model.md) - Task entity specification
- **Constitution**: [../../.specify/memory/constitution.md](../../.specify/memory/constitution.md) - Project principles
