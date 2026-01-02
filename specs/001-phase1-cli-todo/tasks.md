---

description: "Task list for Phase I - Python CLI Todo App implementation"
---

# Tasks: Phase I - Python CLI Todo App

**Input**: Design documents from `/specs/001-phase1-cli-todo/`
**Prerequisites**: plan.md ✅, spec.md ✅, data-model.md ✅, quickstart.md ✅

**Tests**: Phase I uses manual validation (no automated tests). Validation scenarios documented in quickstart.md.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

**Single project structure** (per plan.md):
- Project root: `todo-cli/`
- Source code: `todo-cli/src/todo_cli/`
- Models: `todo-cli/src/todo_cli/models/`
- Services: `todo-cli/src/todo_cli/services/`
- Storage: `todo-cli/src/todo_cli/storage/`
- CLI: `todo-cli/src/todo_cli/cli/`
- Manual tests: `todo-cli/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project root directory todo-cli/
- [x] T002 Create directory structure: src/todo_cli/ with subdirectories (models/, services/, storage/, cli/)
- [x] T003 Initialize UV project with pyproject.toml in todo-cli/
- [x] T004 [P] Create .gitignore file excluding __pycache__, .venv, *.pyc
- [x] T005 [P] Create README.md with project overview and Phase I description
- [x] T006 [P] Create __init__.py files in src/todo_cli/ and all subdirectories

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T007 Create Task dataclass model in src/todo_cli/models/task.py with attributes (id, title, description, is_complete)
- [x] T008 Create TaskRepository class in src/todo_cli/storage/task_repository.py with in-memory dict storage
- [x] T009 Implement ID generation in TaskRepository (sequential counter starting at 1)
- [x] T010 Create TaskService class in src/todo_cli/services/task_service.py with dependency on TaskRepository
- [x] T011 Create main.py entry point in src/todo_cli/ with argparse setup
- [x] T012 [P] Create formatter.py utility in src/todo_cli/cli/ for output formatting
- [x] T013 [P] Create commands.py in src/todo_cli/cli/ for command handler functions

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Add and View Tasks (Priority: P1) 🎯 MVP

**Goal**: Users can add tasks with title/description and view all tasks in a formatted list

**Independent Test**: Launch application, add 3 tasks with various titles and descriptions, view the list to confirm all tasks display correctly with IDs, titles, descriptions, and incomplete status

### Implementation for User Story 1

- [x] T014 [P] [US1] Implement add_task method in src/todo_cli/services/task_service.py (validates title non-empty, delegates to repository)
- [x] T015 [P] [US1] Implement create operation in src/todo_cli/storage/task_repository.py (generate ID, store in dict)
- [x] T016 [US1] Implement get_all_tasks method in src/todo_cli/services/task_service.py (retrieves all tasks from repository)
- [x] T017 [US1] Implement read_all operation in src/todo_cli/storage/task_repository.py (return list from dict.values())
- [x] T018 [US1] Create add_command handler in src/todo_cli/cli/commands.py (parse args, call service.add_task, display confirmation)
- [x] T019 [US1] Create view_command handler in src/todo_cli/cli/commands.py (call service.get_all_tasks, format and display)
- [x] T020 [US1] Implement format_task_list function in src/todo_cli/cli/formatter.py (create table with ID, Title, Description, Status columns)
- [x] T021 [US1] Wire add and view subcommands in src/todo_cli/main.py argparse configuration
- [x] T022 [US1] Add title validation in service layer (raise ValueError if empty, per FR-007)
- [x] T023 [US1] Add error handling in add_command (catch ValueError, display to stderr)
- [x] T024 [US1] Add empty list handling in view_command (display helpful message if no tasks)

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently. Users can add tasks and view them - this is a viable MVP.

---

## Phase 4: User Story 2 - Mark Tasks Complete (Priority: P2)

**Goal**: Users can toggle task completion status to track progress

**Independent Test**: Add several tasks, mark some complete, mark one incomplete again, view list to verify status changes are reflected correctly

### Implementation for User Story 2

- [x] T025 [P] [US2] Implement mark_complete method in src/todo_cli/services/task_service.py (get task, set is_complete=True)
- [x] T026 [P] [US2] Implement mark_incomplete method in src/todo_cli/services/task_service.py (get task, set is_complete=False)
- [x] T027 [US2] Implement get_by_id operation in src/todo_cli/storage/task_repository.py (dict lookup, raise KeyError if not found)
- [x] T028 [US2] Implement update operation in src/todo_cli/storage/task_repository.py (update task object in dict)
- [x] T029 [US2] Create complete_command handler in src/todo_cli/cli/commands.py (parse ID, call service.mark_complete)
- [x] T030 [US2] Create uncomplete_command handler in src/todo_cli/cli/commands.py (parse ID, call service.mark_incomplete)
- [x] T031 [US2] Wire complete and uncomplete subcommands in src/todo_cli/main.py
- [x] T032 [US2] Add ID validation in command handlers (ensure ID is positive integer)
- [x] T033 [US2] Add error handling for task not found (catch KeyError, display "Task #{id} not found" to stderr)
- [x] T034 [US2] Update format_task_list to clearly distinguish Complete vs Incomplete status (use symbols or color if supported)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently. Users can add, view, and mark tasks complete.

---

## Phase 5: User Story 3 - Update and Delete Tasks (Priority: P3)

**Goal**: Users can modify task details and remove unwanted tasks

**Independent Test**: Add tasks, update titles and descriptions, delete completed tasks, verify changes persist correctly and deleted tasks disappear from list

### Implementation for User Story 3

- [x] T035 [P] [US3] Implement update_task method in src/todo_cli/services/task_service.py (get task, update title/description if provided, validate new title)
- [x] T036 [P] [US3] Implement delete_task method in src/todo_cli/services/task_service.py (delegate to repository delete)
- [x] T037 [US3] Implement delete operation in src/todo_cli/storage/task_repository.py (dict.pop(id), raise KeyError if not found)
- [x] T038 [US3] Create update_command handler in src/todo_cli/cli/commands.py (parse ID and --title/--description flags, call service.update_task)
- [x] T039 [US3] Create delete_command handler in src/todo_cli/cli/commands.py (parse ID, call service.delete_task with confirmation)
- [x] T040 [US3] Wire update and delete subcommands in src/todo_cli/main.py
- [x] T041 [US3] Add validation for update (at least one field must be provided, new title non-empty if provided)
- [x] T042 [US3] Add error handling for update_command (task not found, invalid input)
- [x] T043 [US3] Add error handling for delete_command (task not found)
- [x] T044 [US3] Add success messages for update and delete operations

**Checkpoint**: All user stories should now be independently functional. Users have full CRUD capabilities.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final quality checks

- [x] T045 [P] Add help text for all commands in main.py argparse configuration
- [x] T046 [P] Improve error messages across all commands (consistent format, actionable guidance)
- [x] T047 [P] Add input sanitization (trim whitespace from titles/descriptions)
- [x] T048 Create manual test scenarios document in tests/manual_test_scenarios.md (based on quickstart.md)
- [x] T049 Run manual validation of all acceptance scenarios from spec.md User Stories 1-3
- [x] T050 Run manual validation of all edge cases from spec.md Edge Cases section
- [x] T051 Performance test with 100+ tasks (verify <1 second response time per SC-003)
- [x] T052 [P] Update README.md with usage examples and demo script from quickstart.md
- [x] T053 [P] Add docstrings to all classes and public methods
- [x] T054 Final code review for constitution compliance (Zero Manual Coding, Clean Architecture)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup (Phase 1) completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational (Phase 2) completion
  - User stories can then proceed in parallel (if multiple developers) or sequentially in priority order (P1 → P2 → P3)
  - Each story is independently testable and deliverable
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1 - Add and View)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2 - Mark Complete)**: Can start after Foundational (Phase 2) - Requires get_by_id from repository but is otherwise independent of US1
- **User Story 3 (P3 - Update and Delete)**: Can start after Foundational (Phase 2) - Uses get_by_id from repository but is otherwise independent of US1 and US2

**Note**: While US2 and US3 both use get_by_id (implemented in T027), this is in the foundational repository layer, not specific to any story. All stories are independently testable once foundational phase completes.

### Within Each User Story

**User Story 1 (Tasks T014-T024)**:
- T014 and T015 can run in parallel (different files)
- T016 and T017 can run in parallel (different files)
- T018 depends on T014-T017 complete
- T019 depends on T016-T017 complete
- T020 can run in parallel with T018-T019
- T021-T024 depend on prior tasks

**User Story 2 (Tasks T025-T034)**:
- T025 and T026 can run in parallel (same file, different methods)
- T027 and T028 can run in parallel (different methods)
- T029 depends on T025, T027
- T030 depends on T026, T027
- T031-T034 depend on prior tasks

**User Story 3 (Tasks T035-T044)**:
- T035 and T036 can run in parallel (different methods)
- T037 can run while T035-T036 in progress
- T038 depends on T035
- T039 depends on T036, T037
- T040-T044 depend on prior tasks

### Parallel Opportunities

**Setup Phase (Tasks T001-T006)**:
- T004, T005, T006 can run in parallel (different files, no dependencies)

**Foundational Phase (Tasks T007-T013)**:
- T012 and T013 can run in parallel (different files)

**User Story 1 (Tasks T014-T024)**:
- T014 and T015 in parallel
- T016 and T017 in parallel

**User Story 2 (Tasks T025-T034)**:
- T025 and T026 in parallel
- T027 and T028 in parallel

**User Story 3 (Tasks T035-T044)**:
- T035 and T036 in parallel

**Polish Phase (Tasks T045-T054)**:
- T045, T046, T047 in parallel
- T052 and T053 in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all parallelizable tasks for User Story 1 together:

# Parallel batch 1: Service and repository for add operation
Task T014: "Implement add_task method in src/todo_cli/services/task_service.py"
Task T015: "Implement create operation in src/todo_cli/storage/task_repository.py"

# Parallel batch 2: Service and repository for view operation
Task T016: "Implement get_all_tasks method in src/todo_cli/services/task_service.py"
Task T017: "Implement read_all operation in src/todo_cli/storage/task_repository.py"

# Sequential: CLI layer depends on service/repository completion
Task T018: "Create add_command handler in src/todo_cli/cli/commands.py"
Task T019: "Create view_command handler in src/todo_cli/cli/commands.py"
Task T020: "Implement format_task_list in src/todo_cli/cli/formatter.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

**Fastest path to working demo**:

1. Complete Phase 1: Setup (T001-T006)
2. Complete Phase 2: Foundational (T007-T013)
3. Complete Phase 3: User Story 1 (T014-T024)
4. **STOP and VALIDATE**: Test add and view commands independently
5. Demo: "I can add tasks and view them in a formatted list"

**This gives you a working todo tracker** (minimal but functional) that demonstrates:
- Layered architecture
- In-memory storage
- CLI interface
- Basic CRUD operations (Create and Read)

### Incremental Delivery (All User Stories)

**Recommended sequence for full Phase I**:

1. **Foundation** (T001-T013): Setup + Foundational → Foundation ready
2. **User Story 1** (T014-T024): Add and View → Test independently → Demo (MVP!)
3. **User Story 2** (T025-T034): Mark Complete → Test independently → Demo (progress tracking)
4. **User Story 3** (T035-T044): Update and Delete → Test independently → Demo (full CRUD)
5. **Polish** (T045-T054): Cross-cutting improvements → Final validation → Phase I complete

**Benefits**:
- Each story adds value without breaking previous stories
- Can stop and demo at any checkpoint
- Validates architecture incrementally
- Reduces risk (early validation of design decisions)

### Parallel Team Strategy

**With 3 developers working simultaneously**:

1. **Everyone**: Complete Setup + Foundational together (T001-T013)
2. **Once Foundational complete**:
   - **Developer A**: User Story 1 (T014-T024)
   - **Developer B**: User Story 2 (T025-T034)
   - **Developer C**: User Story 3 (T035-T044)
3. **Integration**: Merge and test all stories together
4. **Everyone**: Polish phase together (T045-T054)

**Note**: Since User Stories 2 and 3 both need get_by_id from repository, ensure T027 is prioritized or moved to Foundational phase if parallel development is used.

---

## Task Summary

**Total Tasks**: 54

**Tasks by Phase**:
- Phase 1 (Setup): 6 tasks
- Phase 2 (Foundational): 7 tasks
- Phase 3 (User Story 1 - P1): 11 tasks
- Phase 4 (User Story 2 - P2): 10 tasks
- Phase 5 (User Story 3 - P3): 10 tasks
- Phase 6 (Polish): 10 tasks

**Tasks by User Story**:
- Setup and Foundational: 13 tasks (shared infrastructure)
- User Story 1 (Add and View): 11 tasks
- User Story 2 (Mark Complete): 10 tasks
- User Story 3 (Update and Delete): 10 tasks
- Cross-cutting (Polish): 10 tasks

**Parallel Opportunities**: 12 tasks marked with [P] can run in parallel within their phase

**Independent Test Criteria**:
- **User Story 1**: Add 3 tasks, view list → all display correctly
- **User Story 2**: Add tasks, mark complete, verify status changes
- **User Story 3**: Update titles/descriptions, delete tasks, verify changes

**Suggested MVP Scope**: Phase 1 + Phase 2 + Phase 3 (Tasks T001-T024) = 24 tasks → Working todo tracker with add and view

---

## Validation Checklist (From Success Criteria)

After completing implementation, verify:

- [ ] **SC-001**: Users can add a new task and view it in under 10 seconds ✓
- [ ] **SC-002**: All 5 core operations (add, view, update, delete, mark complete) function correctly without errors ✓
- [ ] **SC-003**: Application handles 100+ tasks without performance degradation (response time under 1 second) ✓
- [ ] **SC-004**: Invalid operations (e.g., delete non-existent task) provide clear error messages 100% of the time ✓
- [ ] **SC-005**: Application starts cleanly with no data from previous sessions (in-memory verification) ✓
- [ ] **SC-006**: Users can complete a full workflow (add task → mark complete → delete) in under 30 seconds ✓
- [ ] **SC-007**: Output is clearly formatted and readable in standard terminal environments ✓

- [ ] **FR-001**: System allows adding tasks with title (required) and description (optional) ✓
- [ ] **FR-002**: System assigns each task a unique identifier automatically ✓
- [ ] **FR-003**: System displays all tasks showing ID, title, description, and completion status ✓
- [ ] **FR-004**: System allows marking tasks as complete or incomplete by ID ✓
- [ ] **FR-005**: System allows updating task title and/or description by ID ✓
- [ ] **FR-006**: System allows deleting tasks by ID ✓
- [ ] **FR-007**: System validates that task titles are not empty ✓
- [ ] **FR-008**: System provides clear error messages for invalid operations ✓
- [ ] **FR-009**: System stores all data in-memory only (no file or database persistence) ✓
- [ ] **FR-010**: System provides a command-line interface accepting text commands ✓
- [ ] **FR-011**: System displays formatted, human-readable output for all operations ✓
- [ ] **FR-012**: System handles application restart by starting with an empty task list ✓

---

## Notes

- **No Automated Tests**: Phase I uses manual validation per spec requirements. Automated tests introduced in later phases if needed.
- **Clean Architecture**: Strict layered design (CLI → Service → Repository → Models) with one-way dependencies
- **Independent Stories**: Each user story is independently testable and deliverable after Foundational phase complete
- **Phase II Ready**: Architecture designed for easy migration to database storage and web API in Phase II
- **Constitution Compliant**: All tasks traceable to spec, code generated (not manual), incremental evolution maintained

**Stop at any checkpoint** to validate, demo, and ensure architecture works before proceeding. Each checkpoint provides a working system with increasing capabilities.
