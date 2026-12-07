# VAULTIFY: DESIGN

Design decisions for how Vaultify looks, behaves and decides. Exact formats and constants are in `SHARED_AGREEMENTS.md`.

---

## 1. Design Principles

1. **Never crash.** Any bad input or bad file gives a message, not a failure.
2. **Explainable security.** Every decision and alert has a short reason a human can read.
3. **Simple and checkable.** Rules are simple enough to calculate by hand and compare with program output.
4. **Least privilege by default.** Anything not explicitly allowed is denied.

## 2. Console Interface

**Main menu**

```
========================================
        VAULTIFY - ACCESS CONTROL
========================================
 1. Load data
 2. Register user
 3. Change user role
 4. Check access
 5. Process requests and detect
 6. Risk scores and locked users
 7. Search
 8. Sort users
 9. Access heatmap
10. Export security report
11. Exit
Enter your choice (1-11):
```

Conventions:

- Prompts always show the allowed range.
- Errors start with a clear phrase, for example "Invalid input." followed by what is expected.
- Section headers use a line of `=` characters.
- Tables use aligned columns with a header row and a separator row.

## 3. Input Validation Design

All keyboard input goes through two functions: `readInteger` and `readNonEmptyText`.

Checks in order for `readInteger`:

1. Read the whole line (`getline`). If reading fails, report end of input.
2. Trim spaces.
3. Reject empty.
4. Reject longer than the maximum length.
5. Reject any non-digit character.
6. Convert digit by digit, rejecting overflow.
7. Reject outside the minimum and maximum.
8. On any rejection, print a message and ask again.

| Input | Result |
|-------|--------|
| `5` | accepted |
| `  5  ` | accepted as 5 |
| `abc`, `5abc`, `3.5`, `-1`, `2 5` | rejected |
| empty | rejected |
| `99999999999999999999` | rejected |
| `0` or `12` at a 1 to 11 prompt | rejected as out of range |

## 4. Permission Design

Role by resource matrix. 1 means allowed.

| Role | PUBLIC_NOTICES | GENERAL_DOCS | EMPLOYEE_RECORDS | FINANCIAL_REPORTS | SYSTEM_SETTINGS |
|------|:-:|:-:|:-:|:-:|:-:|
| ADMIN | 1 | 1 | 1 | 1 | 1 |
| MANAGER | 1 | 1 | 1 | 1 | 0 |
| EMPLOYEE | 1 | 1 | 0 | 0 | 0 |
| GUEST | 1 | 0 | 0 | 0 | 0 |

Design decisions:

- The matrix starts all-denied, then `permissions.txt` sets allowed cells.
- An out-of-range role or resource is treated as DENIED.
- Each decision returns a reason such as "EMPLOYEE has no permission for FINANCIAL_REPORTS".

## 5. Detection Design

Requests are processed **in file order**. Times are converted to seconds since midnight. Each rule raises **at most one alert per user**.

| Rule | Parameters | Raises an alert when |
|------|------------|----------------------|
| REPEATED_DENIALS | n, w | the user has at least n denied requests within the last w seconds, including the current one |
| PRIVILEGE_PROBING | n, w | the user was denied on at least n different resources within the last w seconds |
| OFF_HOURS | a, b | a sensitive resource is requested at hour h with a <= h < b |

Sensitive resources: EMPLOYEE_RECORDS, FINANCIAL_REPORTS, SYSTEM_SETTINGS.

**Small illustration (made-up numbers, not the project's answer key)**

Rule `REPEATED_DENIALS 3 120 HIGH`. A user is denied at 09:00:00, 09:01:00 and 09:01:50.

- At 09:01:50 the window is the last 120 seconds, which starts at 08:59:50.
- All three denials fall inside it, so three denials are inside the window and an alert is raised with severity HIGH and reason "3 denials within 120 s".

If the third denial were at 09:02:30, the window would start at 09:00:30 and contain only two denials, so no alert.

The real expected results for the sample data are calculated by hand by Member 3 and stored in `docs/expected_results.md`.

## 6. Risk and Locking Design

| Severity | Points |
|----------|--------|
| LOW | 1 |
| MEDIUM | 3 |
| HIGH | 5 |
| CRITICAL | 10 |

- A user's score is the sum of the points of all their alerts.
- A user at or above `LOCK_THRESHOLD` (10) is locked.
- The locked list is kept in ascending ID order so binary search is valid.

## 7. Heatmap Design

Rows are the five resources. Columns are six 4-hour blocks.

```
RESOURCE              00-03 04-07 08-11 12-15 16-19 20-23
PUBLIC_NOTICES            .     .     .     .     .     .
GENERAL_DOCS              .     .     .     .     .     .
EMPLOYEE_RECORDS          .     .     .     .     .     .
FINANCIAL_REPORTS         .     .     .     .     .     .
SYSTEM_SETTINGS           .     .     .     .     .     .
```

Block index = hour divided by 4 (whole number division), checked to be between 0 and 5 before counting.

## 8. Search and Sort Design

| Operation | Algorithm | Notes |
|-----------|-----------|-------|
| Find user by ID | linear search | returns index or -1 |
| Find user by name | linear search | all matches |
| Is user locked | binary search | only on the sorted locked list |
| Sort users | bubble or insertion sort | key chosen by caller: ID, role, failed count, risk score |
| Sort alerts | bubble or insertion sort | severity high first, then time ascending |

Edge cases handled: empty list, one element, not found, duplicates.

## 9. Report Design (`security_report.txt`)

Sections in order:

1. Summary counts (users, requests, alerts, locked users)
2. User table
3. Alerts (sorted)
4. Risk table
5. Locked users
6. Heatmap

A report with no alerts still contains every section, with the alert section empty.

## 10. Message Style Guide

| Situation | Example wording |
|-----------|-----------------|
| Invalid number | "Invalid input. Enter a whole number between 1 and 11." |
| Missing file | "Cannot open data/users.txt. Skipping." |
| Skipped line | "Line 7 skipped: wrong number of fields." |
| Load summary | "users.txt: 12 loaded, 2 skipped." |
| Not found | "User 105 not found." |
| Access denied | "ACCESS DENIED. EMPLOYEE has no permission for FINANCIAL_REPORTS." |
| Empty data | "No requests loaded. Load data first." |

## 11. Out of Scope for Design

No colours, no screen clearing with `system()`, no sound, no GUI. Keep the output plain text.
