# VAULTIFY
## MEMBER 4: REQUIREMENTS DOCUMENT + DEVELOPMENT TASKS

**Assigned Modules:**
1. Menu, Integration and Repository Ownership
2. Search, Sort, Display and Security Report

**Project:** Vaultify
**Role:** Feature Developer and Integration Lead, Member 4
**Branch:** `Member4`
**Development Model:** Individual feature branch
**Language:** C++ (standard library only), console program
**Source files owned:** `src/main.cpp`, `src/search_sort.cpp`, `src/reports.cpp`, `README.md`
**Shared reference:** read `SHARED_AGREEMENTS.md` first (menu, constants, file formats, permission table)

| Field | Value |
|---|---|
| Name | _fill in_ |
| Registration no. | _fill in_ |
| GitHub | [@username](https://github.com/username) |

---

# PART 1: PROJECT RESPONSIBILITY

## 1.1 Role and Ownership

Member 4 builds the user-facing shell, the hand-written search and sort algorithms, the display tables and the final report, and keeps the repository healthy. **Build the skeleton with stubs in the first days so the other three members can plug their functions in.**

Member 4 owns:

- The `MenuOption` enum, the menu display and the menu loop.
- The `switch` that calls every module.
- Linear search and binary search, written by hand.
- Sorting of users and alerts, written by hand.
- Display of users, alerts and the heatmap.
- Menu options 7, 8, 10 and 11, and the display part of 9.
- The security report file.
- `README.md`, merging pull requests, and the final zip.

Member 4 must NOT:

- Change the menu numbers or file formats without a group decision.
- Write loaders (Member 1), types and access check (Member 2), or detection and scoring logic (Member 3).
- Use library `sort`, `find`, `binary_search` or similar functions (R4 requires your own).
- Use classes and objects, `system()`, sockets or external libraries.
- Merge code that does not compile, or that has not been reviewed.

---

# PART 2: REQUIREMENTS

## 2.1 Menu and Integration

**FR-01: Menu display and loop**

Display the 11 options from `SHARED_AGREEMENTS.md`. Run a loop that shows the menu, reads a validated choice, calls the matching function through a `switch` on the `MenuOption` enum, and repeats until Exit. The loop must end cleanly if input ends.

**FR-02: Stubs first**

Before the other modules exist, every option calls a stub that prints "Option X not implemented yet". Replace stubs as modules arrive.

**FR-03: Program state**

`main` owns the shared data: the users vector, requests vector, alerts vector, rules vector, locked IDs vector, the permission matrix, the denied-counts array and the heatmap table. These are passed to functions by reference or with their sizes, not as global variables.

**FR-04: Option 1 handler**

Call Member 1's four loaders and print the loaded and skipped counts. If a file is missing, continue with whatever loaded.

**FR-05: Handlers for other members' options**

Options 2, 3, 4 call Member 2's functions. Options 5 and 6 call Member 3's functions. Option 6 also calls `saveLockedUsers` (Member 1). Each handler is only a few lines.

**FR-06: Exit**

Option 11 asks for confirmation, then ends the loop. Nothing is lost silently: if there is unsaved history, the user is told.

## 2.2 Search

**FR-07: Linear search by ID**

Find a user by ID with a loop you write. Return the index or -1.

**FR-08: Linear search by name**

Find all users with a given name (case-sensitive is acceptable; state your choice). Handle empty list and no match.

**FR-09: Binary search on locked list**

Check whether a user ID is in the sorted locked-IDs vector with a binary search you write. It must only be used on a sorted list. Return the index or -1.

**FR-10: Search submenu (option 7)**

Offer: search by ID, search by name, check if a user is locked. Show the matching user details or "not found".

## 2.3 Sort

**FR-11: Sort users**

Bubble sort or insertion sort, written by you, with a sort key chosen by the caller: ID, role, failed count, or risk score. Handle an empty vector and a single element.

**FR-12: Sort alerts**

Sort by severity (CRITICAL first), then by time ascending, with a sort you write.

**FR-13: Sort submenu (option 8)**

Let the user choose the key, sort, and then display the users.

## 2.4 Display and Report

**FR-14: Display users**

Formatted table: ID, name, role, failed count, risk score, locked status.

**FR-15: Display alerts**

Sorted alerts with severity, time (HH:MM:SS), rule name, user ID and reason.

**FR-16: Display heatmap**

Print Member 3's 2-D table with resource names as rows and time blocks (00-03, 04-07, and so on) as columns, aligned.

**FR-17: Security report**

Option 10 writes `security_report.txt` with: summary counts, the user table, the sorted alerts, the risk table, the locked users and the heatmap. Handle a failure to open the file. A report with no alerts must still be written, with an empty alert section.

## 2.5 Repository Ownership and Documentation

**FR-18: README (R10)**

Explain how to compile and run with GCC and Visual Studio, the folder layout, the file formats, and what each menu option does.

**FR-19: Integration**

Keep `main` compiling. Merge reviewed pull requests, resolve header conflicts, and prepare the final zip so the project runs without changes. Test it on a second computer.

---

# PART 3: FUNCTION REQUIREMENTS (10 functions)

Names and purposes only. You design the code yourself.

| # | Function | Purpose | Inputs | Result |
|---|----------|---------|--------|--------|
| 1 | `displayMenu` | Print the 11 options | none | none |
| 2 | `main` | Menu loop with `switch` on `MenuOption`, owns all shared data | none | exit code |
| 3 | `linearSearchUserById` | Find a user index by ID | users vector, ID | index or -1 |
| 4 | `binarySearchLockedId` | Find an ID in the sorted locked list | sorted vector of IDs, ID | index or -1 |
| 5 | `sortUsers` | Bubble or insertion sort by chosen key | **reference** to users, sort key | none |
| 6 | `sortAlerts` | Sort by severity then time | **reference** to alerts | none |
| 7 | `displayUsers` | Print the users table | users vector, locked IDs | none |
| 8 | `displayAlerts` | Print alerts with reasons | alerts vector | none |
| 9 | `displayHeatmap` | Print the 2-D table | table, row and column sizes | none |
| 10 | `writeSecurityReport` | Write the report file | all data, file name | `true` if written |

Small option handlers (for options 1, 5, 6, 7, 8, 11) live in `main.cpp` and count as glue, not as extra functions to design. Name by-ID search and by-name search as two parts of one handler if you prefer fewer functions, but keep the by-ID version as its own function because others call it.

**Design tip:** one sort routine with a choice of key avoids writing four sorts. Write the comparison as a small helper if it makes the code easier to explain.

**Course requirements this module covers:** R1 (menu loop and validated choice), R2 (header integration, prototypes, reference parameters), R3 (2-D table displayed, arrays passed with sizes), R4 (own search and sort), R5 (report file), R6 (vectors), R7 (enum in `switch`), R8 (safe indexes), R9 (comments), R10 (README).

---

# PART 4: CONSOLE BEHAVIOUR REQUIREMENTS

Menu look (wording is yours):

```
========================================
          VAULTIFY - ACCESS CONTROL
========================================
 1. Load data
 2. Register user
 ...
11. Exit
Enter your choice (1-11):
```

Heatmap look (values come from Member 3):

```
RESOURCE              00-03 04-07 08-11 12-15 16-19 20-23
PUBLIC_NOTICES            0     0     3     2     1     0
...
```

Rules:
- Invalid menu input produces a message and a new prompt.
- Searching or sorting an empty list prints a clear message.
- Tables are aligned and readable.

---

# PART 5: DEVELOPMENT TASKS

## TASK 1: Skeleton First

- [ ] Pull the latest `main` into the `Member4` branch.
- [ ] Read `SHARED_AGREEMENTS.md` fully.
- [ ] Create `src/main.cpp`, `src/search_sort.cpp`, `src/reports.cpp`.
- [ ] Add your `MenuOption` enum and prototype section in `vaultify.h` under `// ===== MEMBER 4 PROTOTYPES =====`.
- [ ] Write `displayMenu` and the menu loop with a stub for every option.
- [ ] Push to `main` through a pull request and announce it.

**Deliverable:** Runnable skeleton that everyone can build on.

## TASK 2: Search

- [ ] Implement `linearSearchUserById` and tell Member 2.
- [ ] Implement the by-name search.
- [ ] Implement `binarySearchLockedId`.
- [ ] Test first item, last item, missing item, empty list, single item.

**Deliverable:** Working search functions.

## TASK 3: Sort

- [ ] Implement `sortUsers` for all four keys and tell Member 3 when it is ready.
- [ ] Implement `sortAlerts`.
- [ ] Test an already sorted list, a reversed list, duplicates, an empty list and one element.

**Deliverable:** Working sort functions.

## TASK 4: Display

- [ ] Implement `displayUsers`.
- [ ] Implement `displayAlerts`.
- [ ] Implement `displayHeatmap`.
- [ ] Wire the search submenu (option 7) and sort submenu (option 8).

**Deliverable:** Options 7, 8 and 9 usable.

## TASK 5: Report

- [ ] Implement `writeSecurityReport` with every section.
- [ ] Test with data, with no alerts, and with an unwritable file.

**Deliverable:** `security_report.txt` generated correctly.

## TASK 6: Wire In Other Members' Work

- [ ] Replace stubs with calls to Member 1, 2 and 3 functions as they arrive.
- [ ] Write the option 1 handler (call the four loaders, print counts).
- [ ] Wire options 2 to 6 and option 9.
- [ ] Keep `main` compiling after every merge.

**Deliverable:** All 11 options working together.

## TASK 7: README and Final Package

- [ ] Write `README.md` (compile and run, folders, formats, menu guide).
- [ ] Make sure sample files are included and the program runs immediately.
- [ ] Test the final zip on a second computer with GCC and Visual Studio.
- [ ] Confirm no absolute file paths and no external libraries.

**Deliverable:** Final zip ready for submission.

## TASK 8: Report Duties

- [ ] Write the "team and task division" and "problem and what the simulation does" sections of the report.
- [ ] Merge the AI-use declarations from all members.
- [ ] Merge each member's 3 to 4 sentences into the half-page security concept section.
- [ ] Add your real "problems faced" to `docs/problems_log.md`.

**Deliverable:** Report sections and the merged report.

---

# PART 6: ACCEPTANCE CRITERIA

Member 4's work is accepted when:

1. The menu loop runs until Exit and rejects invalid choices.
2. Input ending does not cause an infinite loop.
3. All 11 options call the correct functions.
4. Search and sort are written by you with no library search or sort.
5. Binary search is used only on a sorted list and gives correct results for first, last and missing items.
6. Sorting works for all four keys and handles empty and single-element lists.
7. Alerts are ordered by severity (highest first), then by time.
8. Users, alerts and the heatmap display as aligned tables.
9. The report file is written with every section, including when there are no alerts.
10. A failure to open the report file is handled without a crash.
11. `README.md` explains how to compile and run, and the project runs from a clean folder.
12. The final zip compiles on a second computer with GCC and Visual Studio without changes.
13. No memory leaks, no unchecked indexes, no magic numbers, comments on every function.
14. You can explain every line of your search and sort in the viva.

---

# PART 7: HANDOFF TO OTHER MEMBERS

| To | What Member 4 provides |
|---|---|
| Everyone | Runnable skeleton, menu, `README.md`, merged `main` |
| Member 2 | `linearSearchUserById` |
| Member 3 | `sortUsers`, `sortAlerts`, display functions |
| Member 1 | The option 1 handler that calls the loaders |

| From | What Member 4 needs |
|---|---|
| Member 1 | `readInteger`, loaders, `saveLockedUsers` |
| Member 2 | Types, `roleToText`, `resourceToText`, handlers for options 2, 3, 4 |
| Member 3 | Alerts, locked list, scores, heatmap table, detection functions |

---

# PART 8: TEST CASES TO RUN

| # | Input or situation | Expected |
|---|---|---|
| 1 | Menu choice `0`, `12`, `abc`, empty | Rejected, menu shown again |
| 2 | Choose each option 1 to 11 with stubs | Each shows its stub message |
| 3 | Search for an ID that does not exist | "Not found", no crash |
| 4 | Search or sort on an empty list | Clear message, no crash |
| 5 | Sort 5 known users by risk score | Correct order |
| 6 | Sort an already sorted list and a reversed list | Correct order both times |
| 7 | Binary search for first, last and missing ID | Correct results |
| 8 | Sort alerts with mixed severities and times | Severity high first, then time |
| 9 | Export report with no alerts | Report written, empty alert section |
| 10 | Export report when the file cannot be opened | Message shown, no crash |
| 11 | End of input at the menu | Clean exit |
| 12 | Final zip on a second computer | Compiles and runs without changes |

---

# PART 9: VIVA PREPARATION

Be ready to answer without notes:

- Why must the list be sorted before a binary search?
- Explain your sort step by step on 5 numbers.
- What are the exit conditions of your menu loop?
- Why a `switch` with an enum rather than a chain of `if` statements?
- What happens at the menu when input ends?
- How does `main` pass data to functions without global variables?
- How did you merge three people's header sections without conflicts?

---

# PART 10: OUT OF SCOPE

Not Member 4's responsibility:

- Input validation and file loaders (Member 1).
- Enums, structs, access check, register and change role, access history (Member 2).
- Detection rules, alerts, risk scores, heatmap calculation, sample data (Member 3).

---

# PART 11: DEFINITION OF DONE

A feature is complete only when:

- It works with the shared project and compiles with `g++ src/*.cpp -o vaultify`.
- Empty lists, missing items and bad input are handled safely.
- Every function has a comment (purpose, inputs, result).
- No magic numbers, no uninitialised variables, no unchecked indexes, no leaks.
- Changes are committed to the `Member4` branch and a pull request is open.
- The feature is tested and the test cases are recorded.
- The final zip is tested on another computer.

**Final Deliverable:** Two fully working Vaultify modules: Menu, Integration and Repository Ownership, and Search, Sort, Display and Security Report.
