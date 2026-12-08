# VAULTIFY
## SHARED AGREEMENTS (read this before your own member document)

**Project:** Vaultify, Access Control and Permission Management Simulator
**Course:** Programming Fundamentals CS-111, Air University, Islamabad
**Language:** C++ (standard library only), console program
**Branches:** `Member1`, `Member2`, `Member3`, `Member4`

Every member document refers to this file. If something here must change, the whole group agrees first and this file is updated in `main`.

---

## 1. Menu (fixed numbering)

| # | Option | Owner |
|---|--------|-------|
| 1 | Load data (users, permissions, requests, rules) | Member 1 (loaders), Member 4 (handler) |
| 2 | Register user | Member 2 |
| 3 | Change user role | Member 2 |
| 4 | Check access (manual request) | Member 2 |
| 5 | Process requests and detect suspicious behaviour | Member 3 |
| 6 | Risk scores and locked users | Member 3 |
| 7 | Search | Member 4 |
| 8 | Sort users | Member 4 |
| 9 | Access heatmap | Member 3 (calculation), Member 4 (display) |
| 10 | Export security report | Member 4 |
| 11 | Exit | Member 4 |

## 2. Enums, structs and constants

**Enums (Member 2 declares them in `include/vaultify.h`):**

| Enum | Values |
|------|--------|
| `Role` | ADMIN, MANAGER, EMPLOYEE, GUEST |
| `Resource` | PUBLIC_NOTICES, GENERAL_DOCS, EMPLOYEE_RECORDS, FINANCIAL_REPORTS, SYSTEM_SETTINGS |
| `Decision` | GRANTED, DENIED |
| `Severity` | LOW, MEDIUM, HIGH, CRITICAL |
| `MenuOption` | one value per menu number (Member 4) |

**Structs (Member 2):**

| Struct | Fields |
|--------|--------|
| `User` | id, name, role, failedCount, riskScore |
| `AccessRequest` | time in seconds since midnight, userId, resource, decision |
| `Alert` | ruleName, userId, severity, time in seconds, reason text |
| `Rule` | name, first number, second number, severity |

**Named constants (no magic numbers anywhere):**

| Constant | Value | Meaning |
|----------|-------|---------|
| `NUM_ROLES` | 4 | rows of the permission matrix |
| `NUM_RESOURCES` | 5 | columns of the permission matrix and rows of the heatmap |
| `NUM_TIME_BLOCKS` | 6 | 4-hour blocks per day (00-03, 04-07, 08-11, 12-15, 16-19, 20-23) |
| `SECONDS_PER_HOUR` | 3600 | time conversion |
| `SECONDS_PER_DAY` | 86400 | upper bound for valid times |
| `MAX_NAME_LENGTH` | 30 | longest accepted name |
| `MAX_INPUT_LENGTH` | 50 | longest accepted typed line |
| `MAX_FIELDS` | 6 | most comma-separated fields on any line |
| `MIN_MENU_CHOICE` | 1 | lowest menu number |
| `MAX_MENU_CHOICE` | 11 | highest menu number |
| `LOCK_THRESHOLD` | 10 | risk score at or above which a user is locked |
| `POINTS_LOW` / `POINTS_MEDIUM` / `POINTS_HIGH` / `POINTS_CRITICAL` | 1 / 3 / 5 / 10 | points per alert |

## 3. Permission matrix (default table, group confirms)

1 means allowed, 0 means denied.

| Role | PUBLIC_NOTICES | GENERAL_DOCS | EMPLOYEE_RECORDS | FINANCIAL_REPORTS | SYSTEM_SETTINGS |
|------|:-:|:-:|:-:|:-:|:-:|
| ADMIN | 1 | 1 | 1 | 1 | 1 |
| MANAGER | 1 | 1 | 1 | 1 | 0 |
| EMPLOYEE | 1 | 1 | 0 | 0 | 0 |
| GUEST | 1 | 0 | 0 | 0 | 0 |

**Sensitive resources** (used by the OFF_HOURS rule): EMPLOYEE_RECORDS, FINANCIAL_REPORTS, SYSTEM_SETTINGS.

## 4. File formats (all data is fictional)

**Inputs (in `data/`):**

| File | One line looks like | Fields |
|------|---------------------|--------|
| `users.txt` | `101,Ahmed,EMPLOYEE` | id, name, role |
| `permissions.txt` | `MANAGER,FINANCIAL_REPORTS,1` | role, resource, 1 or 0 |
| `requests.txt` | `09:15:20,101,FINANCIAL_REPORTS` | time HH:MM:SS, user id, resource |
| `rules.txt` | `REPEATED_DENIALS 3 120 HIGH` | name, number 1, number 2, severity (space separated) |

**Outputs:**

| File | Written by | Contents |
|------|-----------|----------|
| `access_history.txt` | Member 2 | every request with its decision |
| `locked_users.txt` | Member 1 (writer), Member 3 (list) | locked user IDs, sorted ascending |
| `security_report.txt` | Member 4 | summary, users, alerts, risk table, locked users, heatmap |

**Rules file meaning:**

| Rule | Number 1 | Number 2 | Alert is raised when |
|------|----------|----------|----------------------|
| `REPEATED_DENIALS` | n (denials) | w (seconds) | a user has at least n denied requests within the last w seconds, including the current one |
| `PRIVILEGE_PROBING` | n (different resources) | w (seconds) | a user is denied on at least n different resources within w seconds |
| `OFF_HOURS` | start hour a | end hour b | a request for a sensitive resource happens at hour h with a <= h < b |

Each rule raises at most one alert per user. Requests are processed in file order and times are converted to seconds since midnight.

## 5. Risk score and locking

Each alert adds points to its user: LOW 1, MEDIUM 3, HIGH 5, CRITICAL 10. A user at or above `LOCK_THRESHOLD` is locked.

## 6. Folder structure

```
Vaultify/
├── include/   vaultify.h
├── src/       main.cpp, validation.cpp, files.cpp, users.cpp, permissions.cpp,
│              detection.cpp, analysis.cpp, search_sort.cpp, reports.cpp
├── data/      users.txt, permissions.txt, requests.txt, rules.txt (sample files)
└── docs/      requirements, design notes, expected results
```

Compile check from the repository root: `g++ src/*.cpp -o vaultify`
Use `#include "../include/vaultify.h"` in each `.cpp` file so it builds in GCC and Visual Studio without flags.

## 7. Shared header rules

`vaultify.h` is edited by everyone, so merge conflicts are likely. To avoid them:

1. Member 2 pushes the types section first.
2. Each member adds prototypes only inside their own marked section:
   `// ===== MEMBER 1 PROTOTYPES =====` and so on.
3. Never reorder or reformat another member's section.
4. Pull the latest `main` before editing the header.

## 8. Course rules that apply to everyone

- Allowed: standard library, `vector`, `string`, `fstream`, `iostream`, `iomanip`.
- Not allowed: classes and objects, sockets, `system()`, external libraries, real credentials, real personal data, real IP addresses, library sort or search functions.
- AI may explain a concept or an error message. AI must not write project code. Record any use in `docs/ai_use.md`.
- Every member must explain their own code line by line in the individual viva.
- Style: `camelCase` functions and variables, `UPPER_CASE` constants, a comment above every function (purpose, inputs, result), all variables initialised, every array index and vector access checked.

## 9. Git workflow

1. `git checkout MemberX` then `git pull origin main` to start from the latest shared code.
2. Commit small and often with clear messages, for example `R1: add integer validation`.
3. Before a pull request, merge the latest `main` into your branch and confirm it compiles.
4. Open a pull request into `main`. Reviewer rotation: Member 1 reviews Member 2, Member 2 reviews Member 3, Member 3 reviews Member 4, Member 4 reviews Member 1.
5. Never push code that does not compile.
6. Integration owner: Member 4 merges approved pull requests.

## 10. Delivery order

1. Member 2 pushes the types section of the header (enums, structs, constants).
2. Member 4 pushes the skeleton with menu loop and stubs.
3. Member 1 tests `readInteger` alone and pushes it.
4. Member 3 pushes the sample data files and the hand-calculated expected results.
5. Each member builds their own module in the order given in their document.
6. Integration and cross-computer testing at least one week before the Week 15 submission.
