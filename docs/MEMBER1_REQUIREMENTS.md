# VAULTIFY
## MEMBER 1: REQUIREMENTS DOCUMENT + DEVELOPMENT TASKS

**Assigned Modules:**
1. Input Validation
2. File Loading and Saving

**Project:** Vaultify
**Role:** Feature Developer, Member 1
**Branch:** `Member1`
**Development Model:** Individual feature branch
**Language:** C++ (standard library only), console program
**Source files owned:** `src/validation.cpp`, `src/files.cpp`
**Shared reference:** read `SHARED_AGREEMENTS.md` first (menu, constants, file formats, permission table)

| Field | Value |
|---|---|
| Name | _fill in_ |
| Registration no. | _fill in_ |
| GitHub | [@username](https://github.com/username) |

---

# PART 1: PROJECT RESPONSIBILITY

## 1.1 Role and Ownership

Member 1 is responsible for making sure nothing unsafe enters Vaultify and that every file is read and written correctly. Every other module depends on the validated input and loaded data that Member 1 provides.

Member 1 owns:

- Safe reading of typed input (numbers and text).
- Parsing and validating times and comma-separated lines.
- Loading `users.txt`, `permissions.txt`, `requests.txt` and `rules.txt`.
- Saving `locked_users.txt`.
- Reporting which lines were skipped and why.

Member 1 must NOT:

- Change the menu numbers or the file formats without a group decision.
- Define the enums or structs (Member 2 owns them; use them as given).
- Write detection, search, sort or report logic.
- Modify another member's files without coordination.
- Use classes and objects, `system()`, sockets, external libraries or library sort and search functions.
- Use real names, real passwords, real IP addresses or other real data in sample files.

---

# PART 2: REQUIREMENTS

## 2.1 Input Validation

**FR-01: Safe integer input**

The program must read a whole number from the keyboard safely.

Required behaviour:
- Read the whole line as text, never with `cin >>`.
- Trim leading and trailing spaces.
- Reject empty input.
- Reject input longer than `MAX_INPUT_LENGTH`.
- Reject any non-digit character (this rejects `abc`, `3.5`, `-1`, `5abc`, `2 5`).
- Convert to a number digit by digit, and reject values that would overflow.
- Reject values outside the minimum and maximum given by the caller.
- Print a clear message and ask again after every rejection.
- Return failure (not loop forever) when the input stream ends (Ctrl+Z on Windows, Ctrl+D on Linux).

**FR-02: Safe text input**

The program must read a name or word safely: non-empty after trimming, no longer than the maximum given, and no comma (commas would break the file format).

**FR-03: Time parsing**

A time written as `HH:MM:SS` must be converted to seconds since midnight. Reject wrong format, non-digit characters, hours above 23, minutes or seconds above 59.

**FR-04: Line splitting**

A comma-separated line must be split into fields. The function must never write beyond the array it is given and must report how many fields it found.

## 2.2 File Loading

**FR-05: Load users**

Read `users.txt` into the users vector. A line is valid only if it has exactly 3 fields, the ID is a positive number, the name is valid, the role is known, and the ID is not already loaded.

**FR-06: Load permissions**

Start from an all-denied matrix, then read `permissions.txt` and set each valid cell. A line is valid only if it has 3 fields, the role and resource are known, and the value is 0 or 1.

**FR-07: Load requests**

Read `requests.txt` into the requests vector. A line is valid only if it has 3 fields, the time is valid, the user ID is a number and the resource is known. The decision field starts as DENIED and is set later by Member 3.

**FR-08: Load rules**

Read `rules.txt` into the rules vector (space-separated fields). Reject unknown rule names, non-numeric or negative numbers, and unknown severities.

**FR-09: Skipped-line reporting**

Every loader must:
- Print a message and return safely if the file is missing or cannot be opened.
- Skip blank lines silently.
- Skip malformed lines, count them, and print the line number of each skipped line.
- Print a summary: how many lines loaded, how many skipped.
- Work correctly on an empty file.

**FR-10: Save locked users**

Write the locked user IDs (already in ascending order from Member 3) to `locked_users.txt`, one per line. Report a failure to open the file without crashing. An empty list writes an empty file.

## 2.3 File Formats Owned

You document these in `docs/file_formats.md` with one example line each. See `SHARED_AGREEMENTS.md` section 4.

| File | Example line |
|---|---|
| `users.txt` | `101,Ahmed,EMPLOYEE` |
| `permissions.txt` | `MANAGER,FINANCIAL_REPORTS,1` |
| `requests.txt` | `09:15:20,101,FINANCIAL_REPORTS` |
| `rules.txt` | `REPEATED_DENIALS 3 120 HIGH` |
| `locked_users.txt` | `101` |

---

# PART 3: FUNCTION REQUIREMENTS (10 functions)

Names and purposes only. You design the code yourself.

| # | Function | Purpose | Inputs | Result |
|---|----------|---------|--------|--------|
| 1 | `trimSpaces` | Remove leading and trailing spaces | a string | the cleaned string |
| 2 | `readInteger` | Prompt, read a line, validate, range-check | prompt, minimum, maximum, **reference** to the result | `true` if valid, `false` if input ended |
| 3 | `readNonEmptyText` | Read a safe name or word | prompt, maximum length, **reference** to the text | `true` or `false` |
| 4 | `parseTimeToSeconds` | Convert `HH:MM:SS` to seconds | time text, **reference** to the seconds | `true` if valid |
| 5 | `splitLine` | Split a comma-separated line | line, array of fields, array size | number of fields found |
| 6 | `loadUsers` | Fill the users vector from a file | file name, **reference** to the vector | number of skipped lines |
| 7 | `loadPermissions` | Fill the 2-D matrix from a file | file name, matrix, row and column sizes | number of skipped lines |
| 8 | `loadRequests` | Fill the requests vector from a file | file name, **reference** to the vector | number of skipped lines |
| 9 | `loadRules` | Fill the rules vector from a file | file name, **reference** to the vector | number of skipped lines |
| 10 | `saveLockedUsers` | Write locked IDs to a file | file name, vector of IDs | `true` if written |

**Design tip:** the four loaders share one pattern (open, check, read line by line, split, validate, store or skip). Build `loadUsers` carefully, test it hard, then adapt it.

**Conversion functions you need but do not write:** `textToRole` and `textToResource` come from Member 2. Until they exist, stub them locally and replace later.

**Course requirements this module covers:** R1 (validated input), R2 (reference parameters, header prototypes), R3 (matrix passed with its sizes), R5 (files, missing file, malformed lines), R6 (vectors), R8 (bounds checks, validation before trust), R9 (comments, named constants).

---

# PART 4: CONSOLE BEHAVIOUR REQUIREMENTS

Messages must be clear and consistent. Examples of the style (wording is yours):

- Invalid number: "Invalid input. Enter a whole number between 1 and 11."
- Missing file: "Cannot open data/users.txt. Skipping."
- Skipped line: "Line 7 skipped: wrong number of fields."
- Summary: "users.txt: 12 loaded, 2 skipped."

Rules:
- The user is never left with a silent failure.
- The program never crashes on bad input or a bad file.
- Rejected input always leads to a new prompt, not to program exit.

---

# PART 5: DEVELOPMENT TASKS

## TASK 1: Repository Setup

- [ ] Pull the latest `main` into the `Member1` branch.
- [ ] Read `SHARED_AGREEMENTS.md` fully.
- [ ] Confirm the folder structure exists (`include`, `src`, `data`, `docs`).
- [ ] Create `src/validation.cpp` and `src/files.cpp`.
- [ ] Add your prototype section in `vaultify.h` under `// ===== MEMBER 1 PROTOTYPES =====`.

**Deliverable:** Branch ready, files created, compiles.

## TASK 2: Integer and Text Input

- [ ] Implement `trimSpaces`.
- [ ] Implement `readInteger` with every rule in FR-01.
- [ ] Test `readInteger` alone with a temporary `main`.
- [ ] Implement `readNonEmptyText`.
- [ ] Push to your branch and tell Member 4 that `readInteger` is ready.

**Deliverable:** Working, tested `readInteger` and `readNonEmptyText`.

## TASK 3: Time and Line Parsing

- [ ] Implement `parseTimeToSeconds`.
- [ ] Implement `splitLine` with an array-bound check.
- [ ] Test with good lines, too many fields, too few fields, empty lines.

**Deliverable:** Working parsing helpers.

## TASK 4: File Formats

- [ ] Write `docs/file_formats.md` with one example line per file.
- [ ] Get Member 3's sample data files and check they match your formats.
- [ ] Agree with Member 2 on how `textToRole` and `textToResource` report failure.

**Deliverable:** Agreed file format document.

## TASK 5: Loaders

- [ ] Implement `loadUsers` including duplicate ID rejection.
- [ ] Test with a missing file, an empty file, a bad line and a good file.
- [ ] Implement `loadPermissions`, starting from an all-denied matrix.
- [ ] Implement `loadRequests`.
- [ ] Implement `loadRules`.
- [ ] Print the skipped-line report from every loader.

**Deliverable:** Four working loaders.

## TASK 6: Saving

- [ ] Implement `saveLockedUsers`.
- [ ] Test with an empty list and with several IDs.
- [ ] Test when the file cannot be opened.

**Deliverable:** Working `locked_users.txt` output.

## TASK 7: Integration and Testing

- [ ] Work with Member 4 so option 1 calls all four loaders.
- [ ] Run every test case in Part 8 and record input, expected, actual and a screenshot.
- [ ] Hand your test table to the report.
- [ ] Fix issues in your own modules after review.
- [ ] Compile on a second computer with GCC and Visual Studio if possible.

**Deliverable:** Tested Member 1 modules and a test table.

## TASK 8: Report Duties

- [ ] Own the test case table (at least 8 cases, with screenshots) for the whole project.
- [ ] Write 3 to 4 sentences on input validation as a security idea for the report.
- [ ] Add your real "problems faced" to `docs/problems_log.md` as they happen.

**Deliverable:** Test table and report text.

---

# PART 6: ACCEPTANCE CRITERIA

Member 1's work is accepted when:

1. `readInteger` rejects `abc`, empty input, `-1`, `3.5`, `5abc`, out-of-range and huge numbers, and accepts valid numbers with spaces around them.
2. End of input never causes an infinite loop.
3. `parseTimeToSeconds` rejects impossible times such as `25:61:00`.
4. `splitLine` never writes outside its array.
5. A missing file produces a message and no crash.
6. Malformed lines are skipped, counted and reported with line numbers.
7. An empty file loads zero records without error.
8. Duplicate user IDs are rejected.
9. Valid sample files load with the exact counts you expect.
10. `locked_users.txt` is written correctly.
11. All code uses named constants and comments on every function.
12. All variables are initialised and every index is checked.
13. The code compiles with `g++ src/*.cpp -o vaultify` together with the other modules.
14. You can explain every line in the viva.

---

# PART 7: HANDOFF TO OTHER MEMBERS

| To | What Member 1 provides |
|---|---|
| Member 2 | `readInteger`, `readNonEmptyText`, loaded users and permissions matrix |
| Member 3 | Loaded requests and rules, `saveLockedUsers`, `parseTimeToSeconds` |
| Member 4 | All loaders and `readInteger` for the menu |

| From | What Member 1 needs |
|---|---|
| Member 2 | Enums, structs, constants, `textToRole`, `textToResource` |
| Member 3 | Sample data files in `data/` |

---

# PART 8: TEST CASES TO RUN

| # | Input or situation | Expected |
|---|---|---|
| 1 | `abc` at a number prompt | Rejected, asks again |
| 2 | Empty line | Rejected, asks again |
| 3 | `0` and `11` at a 1 to 10 prompt | Rejected as out of range |
| 4 | `-1`, `3.5`, `5abc` | Rejected |
| 5 | `  3  ` with spaces | Accepted as 3 |
| 6 | `99999999999999999999` | Rejected, no crash |
| 7 | End of input | Clean failure return, no infinite loop |
| 8 | `users.txt` missing | Message shown, program continues |
| 9 | Line with a missing field | Skipped, line number reported |
| 10 | Unknown role in `users.txt` | Skipped |
| 11 | Duplicate user ID | Second one skipped |
| 12 | Time `25:61:00` in `requests.txt` | Skipped |
| 13 | `permissions.txt` with value `2` | Skipped |
| 14 | `rules.txt` with an unknown rule name | Skipped |
| 15 | Empty file | Zero loaded, no error |

---

# PART 9: VIVA PREPARATION

Be ready to answer without notes:

- Why `getline` and not `cin >>`?
- What happens if a file is missing, and how does your code know?
- How do you decide a line is malformed?
- Why does `readInteger` return a `bool` and fill a reference?
- How do you stop a huge number from overflowing?
- How does `splitLine` avoid writing outside the array?
- Walk through `loadUsers` line by line.

---

# PART 10: OUT OF SCOPE

Not Member 1's responsibility:

- Enums, structs and the permission check (Member 2).
- Register user, change role, access history file (Member 2).
- Detection rules, alerts, risk scores, heatmap calculation (Member 3).
- Search, sort, menu loop, report, README, merging (Member 4).

---

# PART 11: DEFINITION OF DONE

A feature is complete only when:

- It works with the shared project and compiles with `g++ src/*.cpp -o vaultify`.
- Validation and error handling work for bad input and bad files.
- Every function has a comment (purpose, inputs, result).
- No magic numbers, no uninitialised variables, no unchecked indexes.
- Changes are committed to the `Member1` branch and a pull request is open.
- The feature is tested and the test cases are recorded.
- The next member can use your functions without asking you how.

**Final Deliverable:** Two fully working Vaultify modules: Input Validation and File Loading and Saving.
