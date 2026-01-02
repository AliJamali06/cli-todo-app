# Manual Test Scenarios: Phase I - Python CLI Todo App

**Purpose**: Manual validation procedures for Phase I implementation
**Reference**: Based on `specs/001-phase1-cli-todo/quickstart.md` and `specs/001-phase1-cli-todo/spec.md`
**Date**: 2026-01-02

## Prerequisites

- Python 3.13+ installed
- todo-cli installed (`pip install -e .` from todo-cli directory)
- Terminal/command-line access

## Test Execution Notes

- ✅ = Test passed
- ❌ = Test failed
- ⚠️ = Partial pass / needs investigation

## User Story 1: Add and View Tasks (Priority P1)

### Scenario 1.1: Add task with title only

**Steps**:
```bash
cd todo-cli
python -m src.todo_cli.main add "Buy groceries"
```

**Expected Output**:
```
✓ Task #1 added successfully
```

**Validation**:
```bash
python -m src.todo_cli.main view
```

**Expected**:
- Task #1 displayed
- Title: "Buy groceries"
- Description: empty
- Status: Incomplete

**Result**: [ ] ✅ / [ ] ❌

---

### Scenario 1.2: Add task with title and description

**Steps**:
```bash
python -m src.todo_cli.main add "Write report" "Q4 financial summary"
```

**Expected Output**:
```
✓ Task #2 added successfully
```

**Validation**:
```bash
python -m src.todo_cli.main view
```

**Expected**:
- Task #2 displayed with description "Q4 financial summary"

**Result**: [ ] ✅ / [ ] ❌

---

### Scenario 1.3: View multiple tasks

**Steps**:
```bash
python -m src.todo_cli.main add "Task One" "Description 1"
python -m src.todo_cli.main add "Task Two" "Description 2"
python -m src.todo_cli.main add "Task Three"
python -m src.todo_cli.main view
```

**Expected Output**:
```
ID | Title      | Description   | Status
---|------------|---------------|----------
1  | Task One   | Description 1 | Incomplete
2  | Task Two   | Description 2 | Incomplete
3  | Task Three |               | Incomplete
```

**Result**: [ ] ✅ / [ ] ❌

---

### Scenario 1.4: View empty task list

**Steps** (on fresh start):
```bash
python -m src.todo_cli.main view
```

**Expected Output**:
```
No tasks found. Add one with: todo add "Task title"
```

**Result**: [ ] ✅ / [ ] ❌

---

## User Story 2: Mark Tasks Complete (Priority P2)

### Scenario 2.1: Mark task as complete

**Steps**:
```bash
python -m src.todo_cli.main add "Buy groceries"
python -m src.todo_cli.main complete 1
```

**Expected Output**:
```
✓ Task #1 marked as complete
```

**Validation**:
```bash
python -m src.todo_cli.main view
```

**Expected**:
- Task #1 status shows "✓ Complete"

**Result**: [ ] ✅ / [ ] ❌

---

### Scenario 2.2: Mark completed task as incomplete

**Steps** (continuing from 2.1):
```bash
python -m src.todo_cli.main uncomplete 1
python -m src.todo_cli.main view
```

**Expected**:
- Task #1 status shows "Incomplete"

**Result**: [ ] ✅ / [ ] ❌

---

### Scenario 2.3: View mixed complete and incomplete tasks

**Steps**:
```bash
python -m src.todo_cli.main add "Task A"
python -m src.todo_cli.main add "Task B"
python -m src.todo_cli.main add "Task C"
python -m src.todo_cli.main complete 2
python -m src.todo_cli.main view
```

**Expected**:
- Task 1: Incomplete
- Task 2: ✓ Complete (clearly distinguished)
- Task 3: Incomplete

**Result**: [ ] ✅ / [ ] ❌

---

## User Story 3: Update and Delete Tasks (Priority P3)

### Scenario 3.1: Update task title

**Steps**:
```bash
python -m src.todo_cli.main add "Buy groceries"
python -m src.todo_cli.main update 1 --title "Buy groceries and cook dinner"
python -m src.todo_cli.main view
```

**Expected**:
- Task #1 title updated to "Buy groceries and cook dinner"

**Result**: [ ] ✅ / [ ] ❌

---

### Scenario 3.2: Update task description

**Steps**:
```bash
python -m src.todo_cli.main add "Write report" "Q4 report"
python -m src.todo_cli.main update 1 --description "Q4 financial summary with charts"
python -m src.todo_cli.main view
```

**Expected**:
- Task #1 description updated

**Result**: [ ] ✅ / [ ] ❌

---

### Scenario 3.3: Delete task

**Steps**:
```bash
python -m src.todo_cli.main add "Completed project"
python -m src.todo_cli.main delete 1
python -m src.todo_cli.main view
```

**Expected**:
- Task #1 no longer appears in list
- Output: "✓ Task #1 deleted successfully"

**Result**: [ ] ✅ / [ ] ❌

---

## Edge Cases

### Edge Case 1: Empty title

**Steps**:
```bash
python -m src.todo_cli.main add ""
```

**Expected Output** (to stderr):
```
Error: Title cannot be empty
```

**Exit code**: 1

**Result**: [ ] ✅ / [ ] ❌

---

### Edge Case 2: Update non-existent task

**Steps**:
```bash
python -m src.todo_cli.main update 999 --title "New title"
```

**Expected Output** (to stderr):
```
Error: Task #999 not found
```

**Exit code**: 1

**Result**: [ ] ✅ / [ ] ❌

---

### Edge Case 3: Complete non-existent task

**Steps**:
```bash
python -m src.todo_cli.main complete 999
```

**Expected Output** (to stderr):
```
Error: Task #999 not found
```

**Exit code**: 1

**Result**: [ ] ✅ / [ ] ❌

---

### Edge Case 4: Delete non-existent task

**Steps**:
```bash
python -m src.todo_cli.main delete 999
```

**Expected Output** (to stderr):
```
Error: Task #999 not found
```

**Exit code**: 1

**Result**: [ ] ✅ / [ ] ❌

---

### Edge Case 5: Data persistence check (in-memory verification)

**Steps**:
1. Add tasks
```bash
python -m src.todo_cli.main add "Task 1"
python -m src.todo_cli.main add "Task 2"
```

2. Exit application (close terminal or Ctrl+C)

3. Start new session
```bash
python -m src.todo_cli.main view
```

**Expected Output**:
```
No tasks found. Add one with: todo add "Task title"
```

**Validation**: Data should be lost (in-memory only per FR-009, SC-005)

**Result**: [ ] ✅ / [ ] ❌

---

### Edge Case 6: Long description (>1000 characters)

**Steps**:
```bash
python -m src.todo_cli.main add "Task with long description" "Lorem ipsum dolor sit amet... [add 1000+ chars]"
python -m src.todo_cli.main view
```

**Expected**:
- Task added successfully
- Description may be truncated in table view for readability

**Result**: [ ] ✅ / [ ] ❌

---

## Performance Tests

### SC-003: 100+ Tasks Performance

**Steps**:
Create test script `create_100_tasks.sh`:
```bash
#!/bin/bash
for i in {1..100}; do
  python -m src.todo_cli.main add "Task $i" "Description for task $i"
done
```

Execute and measure:
```bash
chmod +x create_100_tasks.sh
./create_100_tasks.sh
time python -m src.todo_cli.main view
time python -m src.todo_cli.main update 50 --title "Updated Task 50"
time python -m src.todo_cli.main delete 50
```

**Expected**: All operations complete in < 1 second

**Results**:
- View 100 tasks: [ ] < 1 second ✅ / [ ] >= 1 second ❌
- Update task: [ ] < 1 second ✅ / [ ] >= 1 second ❌
- Delete task: [ ] < 1 second ✅ / [ ] >= 1 second ❌

---

### SC-001: Add and View Task Speed

**Steps**:
```bash
time (python -m src.todo_cli.main add "Test task" && python -m src.todo_cli.main view)
```

**Expected**: < 10 seconds

**Result**: [ ] < 10s ✅ / [ ] >= 10s ❌

---

### SC-006: Complete Workflow Speed

**Steps**:
```bash
time (python -m src.todo_cli.main add "Workflow test" && python -m src.todo_cli.main complete 1 && python -m src.todo_cli.main delete 1)
```

**Expected**: < 30 seconds

**Result**: [ ] < 30s ✅ / [ ] >= 30s ❌

---

## Success Criteria Validation

Mark each as ✅ when validated:

- [ ] **SC-001**: Users can add a new task and view it in under 10 seconds
- [ ] **SC-002**: All 5 core operations (add, view, update, delete, mark complete) function correctly without errors
- [ ] **SC-003**: Application handles 100+ tasks without performance degradation (response time under 1 second)
- [ ] **SC-004**: Invalid operations provide clear error messages 100% of the time
- [ ] **SC-005**: Application starts cleanly with no data from previous sessions
- [ ] **SC-006**: Users can complete a full workflow in under 30 seconds
- [ ] **SC-007**: Output is clearly formatted and readable in standard terminal environments

## Functional Requirements Validation

Mark each as ✅ when validated:

- [ ] **FR-001**: System allows adding tasks with title (required) and description (optional)
- [ ] **FR-002**: System assigns each task a unique identifier automatically
- [ ] **FR-003**: System displays all tasks showing ID, title, description, and completion status
- [ ] **FR-004**: System allows marking tasks as complete or incomplete by ID
- [ ] **FR-005**: System allows updating task title and/or description by ID
- [ ] **FR-006**: System allows deleting tasks by ID
- [ ] **FR-007**: System validates that task titles are not empty
- [ ] **FR-008**: System provides clear error messages for invalid operations
- [ ] **FR-009**: System stores all data in-memory only (no file or database persistence)
- [ ] **FR-010**: System provides a command-line interface accepting text commands
- [ ] **FR-011**: System displays formatted, human-readable output for all operations
- [ ] **FR-012**: System handles application restart by starting with an empty task list

---

## Test Summary

**Date Tested**: ___________
**Tester**: ___________

**Results**:
- Total Scenarios: 20
- Passed: _____ / 20
- Failed: _____ / 20
- Success Criteria Met: _____ / 7
- Functional Requirements Met: _____ / 12

**Overall Status**: [ ] ✅ PASS / [ ] ❌ FAIL

**Notes**:
_______________________________________________________________
_______________________________________________________________
_______________________________________________________________
