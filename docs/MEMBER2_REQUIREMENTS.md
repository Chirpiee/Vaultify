# VAULTIFY
## MEMBER 2: REQUIREMENTS DOCUMENT + DEVELOPMENT TASKS

**Assigned Modules:**
1. Shared Data Types (enums, structs, constants)
2. User Management and Access Checking

**Project:** Vaultify
**Role:** Feature Developer, Member 2
**Branch:** `Member2`
**Development Model:** Individual feature branch
**Language:** C++ (standard library only), console program
**Source files owned:** types section of `include/vaultify.h`, `src/users.cpp`, `src/permissions.cpp`
**Shared reference:** read `SHARED_AGREEMENTS.md` first (menu, constants, file formats, permission table)

| Field | Value |
|---|---|
| Name | _fill in_ |
| Registration no. | _fill in_ |
| GitHub | [@username](https://github.com/username) |

---

# PART 1: PROJECT RESPONSIBILITY

## 1.1 Role and Ownership

Member 2 defines the data that the whole project shares and decides who may access what. **The types in the header are the first delivery of the whole project, because every other member needs them.** Push them within the first few days.

Member 2 owns:

- Enums `Role`, `Resource`, `Decision`, `Severity`.
- Structs `User`, `AccessRequest`, `Alert`, `Rule`.
- All shared named constants.
- The permission check against the matrix.
- Menu options 2 (Register user), 3 (Change role) and 4 (Check access).
- The pointer-based user lookup and update.
- Writing `access_history.txt`.

Member 2 must NOT:

- Change the menu numbers or file formats without a group decision.
- Write file loaders (Member 1), detection rules (Member 3), or search, sort and report code (Member 4).
- Change enum values or struct fields after others depend on them, without telling the group.
- Use classes and objects, `system()`, sockets, external libraries, real credentials or real personal data.
- Modify another member's files without coordination.

---

# PART 2: REQUIREMENTS

## 2.1 Shared Types

**FR-01: Enums**

Declare `Role`, `Resource`, `Decision` and `Severity` with the values listed in `SHARED_AGREEMENTS.md`. Keep the order stable, because the values are used as array indexes.

**FR-02: Structs**

Declare `User`, `AccessRequest`, `Alert` and `Rule` with the fields in `SHARED_AGREEMENTS.md`. Each struct models one record and is stored in a vector.

**FR-03: Constants**

Declare every constant from `SHARED_AGREEMENTS.md` as a named constant. No other member should need to type a raw number for a size, limit or score.

**FR-04: Header hygiene**

Include guards, clearly marked sections per member, and prototypes for your own functions.

## 2.2 Permission Matrix and Access Check

**FR-05: Permission matrix**

A 2-D array with one row per role and one column per resource. A value of 1 means allowed and 0 means denied. Member 1 fills it from `permissions.txt`. You write the logic that reads it.

**FR-06: Access check**

Given a role and a resource, the system decides GRANTED or DENIED and produces a short reason text, for example "EMPLOYEE has no permission for FINANCIAL_REPORTS". Both indexes must be checked to be in range before the matrix is read. An out-of-range value must be treated as DENIED.

**FR-07: Text and enum conversion**

Convert between text and enums in both directions for roles and resources. Text to enum must report failure for unknown values.

## 2.3 User Operations

**FR-08: Register user**

Option 2. Read an ID (positive number), a name (valid text) and a role. Reject duplicate IDs. Add the new user with `failedCount` 0 and `riskScore` 0.

**FR-09: Change role**

Option 3. Read a user ID, find the user through a pointer, show the current role, read the new role, update it through the pointer. Print a message if the user is not found.

**FR-10: Check access manually**

Option 4. Read a user ID and a resource, find the user through a pointer, run the access check, show the result and reason, record the request (with the current decision), and increase the user's `failedCount` through the pointer when denied.

**FR-11: User lookup by pointer**

A function returns the address of the matching user inside the vector, or `nullptr` when not found. Every caller must check for `nullptr` before using the pointer.

**FR-12: Access history file**

Write every recorded request with its decision to `access_history.txt` (one line per request). Report a failure to open the file without crashing.

---

# PART 3: FUNCTION REQUIREMENTS (10 functions)

Names and purposes only. You design the code yourself.

| # | Function | Purpose | Inputs | Result |
|---|----------|---------|--------|--------|
| 1 | `textToRole` | Convert text to a `Role` | text, **reference** to the role | `true` if valid |
| 2 | `textToResource` | Convert text to a `Resource` | text, **reference** to the resource | `true` if valid |
| 3 | `roleToText` | Convert a `Role` to text | role | text |
| 4 | `resourceToText` | Convert a `Resource` to text | resource | text |
| 5 | `checkAccess` | Look up the matrix and decide, with a reason | matrix, role, resource, **reference** to the reason | `Decision` |
| 6 | `getUserPointer` | Find a user by ID | users vector, ID | `User*` or `nullptr` |
| 7 | `registerUser` | Option 2 handler | **reference** to the users vector | none |
| 8 | `changeUserRole` | Option 3 handler (pointer update) | **reference** to the users vector | none |
| 9 | `handleCheckAccess` | Option 4 handler | users, matrix, **reference** to the requests vector | none |
| 10 | `saveAccessHistory` | Write requests and decisions to a file | file name, requests vector | `true` if written |

**Design tip:** the four conversion functions are small chains of comparisons. Write them first so Member 1 can stop using stubs.

**Course requirements this module covers:** R2 (prototypes, reference parameters), R3 (2-D matrix with sizes), R6 (vector and pointer), R7 (structs and enums), R8 (index checks, `nullptr` checks), R9 (named constants, comments).

---

# PART 4: CONSOLE BEHAVIOUR REQUIREMENTS

Example result display for option 4 (wording is yours):

```
========== ACCESS REQUEST ==========
User ID: 102
Name: Ahmed
Role: EMPLOYEE
Requested Resource: FINANCIAL_REPORTS
ACCESS DENIED
Reason: EMPLOYEE has no permission for FINANCIAL_REPORTS
====================================
```

Rules:
- Every invalid input produces a clear message and a new prompt.
- "User not found" is a normal message, never a crash.
- Use Member 1's `readInteger` and `readNonEmptyText` for all input.

---

# PART 5: DEVELOPMENT TASKS

## TASK 1: Types First

- [ ] Pull the latest `main` into the `Member2` branch.
- [ ] Declare all enums, structs and constants in `include/vaultify.h`.
- [ ] Add include guards and the marked sections for each member.
- [ ] Confirm the group agrees the permission table.
- [ ] Push to `main` through a pull request and announce it to the group.

**Deliverable:** Shared types available to everyone.

## TASK 2: Conversions

- [ ] Implement `textToRole` and `textToResource`.
- [ ] Implement `roleToText` and `resourceToText`.
- [ ] Test with valid values, unknown values, lower case and empty text.
- [ ] Tell Member 1 when these are ready.

**Deliverable:** Working conversion functions.

## TASK 3: Permission Check

- [ ] Implement `checkAccess` with index checks.
- [ ] Test every role against every resource using the default table.
- [ ] Test out-of-range role and resource values.

**Deliverable:** Working `checkAccess`.

## TASK 4: Users and Pointers

- [ ] Implement `getUserPointer`.
- [ ] Implement `registerUser` including duplicate ID check.
- [ ] Implement `changeUserRole` using the pointer.
- [ ] Test not-found, duplicate and invalid input cases.

**Deliverable:** Options 2 and 3 working.

## TASK 5: Manual Access Check and History

- [ ] Implement `handleCheckAccess`.
- [ ] Update `failedCount` through the pointer on denial.
- [ ] Implement `saveAccessHistory`.
- [ ] Test granted, denied and unknown-user cases.

**Deliverable:** Option 4 working and `access_history.txt` written.

## TASK 6: Integration and Testing

- [ ] Work with Member 4 so options 2, 3 and 4 are wired into the menu.
- [ ] Work with Member 1 so loaded users and the matrix feed your functions.
- [ ] Run every test case in Part 8.
- [ ] Send results to Member 1 for the test table.

**Deliverable:** Tested Member 2 modules.

## TASK 7: Report Duties

- [ ] Write the design section of the report: flowchart by functions, structs, enums, arrays and file formats.
- [ ] Write the table mapping R1 to R9 to places in the code (collect locations from all members).
- [ ] Write 3 to 4 sentences on role-based access and least privilege for the report.
- [ ] Add your real "problems faced" to `docs/problems_log.md`.

**Deliverable:** Design section and R1 to R9 mapping table.

---

# PART 6: ACCEPTANCE CRITERIA

Member 2's work is accepted when:

1. All enums, structs and constants exist in the header and every member can use them.
2. The header compiles with include guards and no duplicate definitions.
3. The access check gives the correct decision for every role and resource pair.
4. Out-of-range role or resource values are denied safely without reading outside the matrix.
5. Registering a user with a duplicate ID or unknown role is rejected.
6. Changing the role of an unknown user prints "not found" and does not crash.
7. Every pointer is checked for `nullptr` before use.
8. A denied manual request increases the user's `failedCount`.
9. `access_history.txt` is written correctly.
10. All input goes through Member 1's validation functions.
11. All code uses named constants and comments on every function.
12. The code compiles with `g++ src/*.cpp -o vaultify` together with the other modules.
13. You can explain every line and draw the matrix in the viva.

---

# PART 7: HANDOFF TO OTHER MEMBERS

| To | What Member 2 provides |
|---|---|
| Everyone | Enums, structs, constants (first delivery) |
| Member 1 | `textToRole`, `textToResource` |
| Member 3 | `checkAccess`, the matrix layout, `getUserPointer` |
| Member 4 | `roleToText`, `resourceToText`, handlers for options 2, 3 and 4 |

| From | What Member 2 needs |
|---|---|
| Member 1 | `readInteger`, `readNonEmptyText`, loaders |
| Member 4 | `linearSearchUserById` for the duplicate ID check (or write your own check) |

---

# PART 8: TEST CASES TO RUN

| # | Input or situation | Expected |
|---|---|---|
| 1 | Register user with new ID, valid name and role | Added, count increases |
| 2 | Register with an existing ID | Rejected |
| 3 | Register with an unknown role | Rejected |
| 4 | Register with a name that is empty or too long | Rejected |
| 5 | Change role of an existing user | Role updated |
| 6 | Change role of an unknown user ID | "User not found" |
| 7 | EMPLOYEE requests FINANCIAL_REPORTS | DENIED with reason, failed count + 1 |
| 8 | ADMIN requests SYSTEM_SETTINGS | GRANTED |
| 9 | GUEST requests GENERAL_DOCS | DENIED |
| 10 | Manual check for an unknown user | "User not found" |
| 11 | Role value out of range passed to `checkAccess` | DENIED, no out-of-range read |
| 12 | `access_history.txt` cannot be opened | Message shown, no crash |

---

# PART 9: VIVA PREPARATION

Be ready to answer without notes:

- Why a 2-D array for permissions?
- What does `nullptr` mean here, and how do you check for it?
- Why does `getUserPointer` return a pointer and not a copy?
- Why an enum instead of plain numbers?
- What stops an invalid role from reading outside the matrix?
- Why do enum values need a stable order?
- Walk through option 4 from input to file output.

---

# PART 10: OUT OF SCOPE

Not Member 2's responsibility:

- Input validation helpers and file loaders (Member 1).
- Detection rules, alerts, risk scores, heatmap calculation (Member 3).
- Search, sort, menu loop, display tables, report, README, merging (Member 4).

---

# PART 11: DEFINITION OF DONE

A feature is complete only when:

- It works with the shared project and compiles with `g++ src/*.cpp -o vaultify`.
- Validation and error handling work, and every pointer and index is checked.
- Every function has a comment (purpose, inputs, result).
- No magic numbers and no uninitialised variables.
- Changes are committed to the `Member2` branch and a pull request is open.
- The feature is tested and the test cases are recorded.
- Other members can use your types and functions without asking how.

**Final Deliverable:** Two fully working Vaultify modules: Shared Data Types and User Management and Access Checking.
