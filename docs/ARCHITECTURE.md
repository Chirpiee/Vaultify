# VAULTIFY: ARCHITECTURE

How the program is organised: files, modules, data and who talks to whom.

---

## 1. Folder Structure

```
Vaultify/
├── include/
│   └── vaultify.h          shared types, constants, prototypes
├── src/
│   ├── main.cpp            menu loop, owns all program data        (Member 4)
│   ├── validation.cpp      safe input and parsing                  (Member 1)
│   ├── files.cpp           loaders and locked-user writer          (Member 1)
│   ├── users.cpp           register, change role, check access     (Member 2)
│   ├── permissions.cpp     matrix, conversions, access history     (Member 2)
│   ├── detection.cpp       request processing and rules            (Member 3)
│   ├── analysis.cpp        risk, locking, heatmap, denied counts   (Member 3)
│   ├── search_sort.cpp     searches and sorts                      (Member 4)
│   └── reports.cpp         display tables and report file          (Member 4)
├── data/                   sample input files (fictional)
├── docs/                   requirements and project documents
└── README.md               how to compile and run
```

## 2. Layers

```
+--------------------------------------------------+
|  UI layer           main.cpp, display functions  |
+--------------------------------------------------+
|  Logic layer        users, permissions,          |
|                     detection, analysis,         |
|                     search_sort                  |
+--------------------------------------------------+
|  Input/Output layer validation, files, reports   |
+--------------------------------------------------+
|  Data layer         structs, enums, constants    |
|                     (vaultify.h)                 |
+--------------------------------------------------+
```

Rule: a layer may call the layers below it. The data layer calls nothing.

## 3. Module Responsibilities

| Module | Files | Owner | Does |
|--------|-------|-------|------|
| Input and Files | `validation.cpp`, `files.cpp` | Member 1 | Safe input, parsing, loading four files, saving locked users |
| Users and Permissions | `users.cpp`, `permissions.cpp`, header types | Member 2 | Types, matrix check, register, change role, manual access check, access history |
| Detection and Analysis | `detection.cpp`, `analysis.cpp` | Member 3 | Decide requests, three rules, alerts, risk, locked list, heatmap |
| Menu, Search, Sort, Report | `main.cpp`, `search_sort.cpp`, `reports.cpp` | Member 4 | Menu loop, wiring, searches, sorts, display, report, README |

## 4. Data Model

**Enums**

| Enum | Values |
|------|--------|
| `Role` | ADMIN, MANAGER, EMPLOYEE, GUEST |
| `Resource` | PUBLIC_NOTICES, GENERAL_DOCS, EMPLOYEE_RECORDS, FINANCIAL_REPORTS, SYSTEM_SETTINGS |
| `Decision` | GRANTED, DENIED |
| `Severity` | LOW, MEDIUM, HIGH, CRITICAL |
| `MenuOption` | one value per menu number |

**Structs**

| Struct | Fields |
|--------|--------|
| `User` | id, name, role, failedCount, riskScore |
| `AccessRequest` | time (seconds), userId, resource, decision |
| `Alert` | ruleName, userId, severity, time (seconds), reason |
| `Rule` | name, number1, number2, severity |

**Collections and arrays (all owned by `main`)**

| Name | Type | Used for |
|------|------|----------|
| users | `vector<User>` | all users |
| requests | `vector<AccessRequest>` | all access requests |
| alerts | `vector<Alert>` | detection results |
| rules | `vector<Rule>` | loaded rules |
| lockedIds | `vector<int>` | sorted IDs of locked users |
| permission matrix | 2-D array `[NUM_ROLES][NUM_RESOURCES]` | 1 allowed, 0 denied |
| denied counts | 1-D array `[NUM_RESOURCES]` | denied requests per resource |
| heatmap | 2-D array `[NUM_RESOURCES][NUM_TIME_BLOCKS]` | requests per resource and 4-hour block |

**No global variables.** `main` owns the data and passes it to functions by reference or with array sizes.

## 5. Data Flow

```
data/users.txt ─────────┐
data/permissions.txt ───┤  Member 1 loaders   ┌───────────────┐
data/requests.txt ──────┼──────────────────▶  │ vectors and   │
data/rules.txt ─────────┘                     │ matrix in main│
                                              └───────┬───────┘
 Menu 2,3,4 (Member 2) ── register / role / check ───▶│
 Menu 5 (Member 3) ── decide requests, run rules ────▶│ alerts
 Menu 6 (Member 3) ── risk scores, locked list ──────▶│ scores, lockedIds
 Menu 9 (Member 3) ── heatmap ───────────────────────▶│ heatmap table
 Menu 7,8 (Member 4) ── search, sort ◀───────────────▶│
                                                      ▼
                         display tables, security_report.txt (Member 4)
                         access_history.txt (Member 2)
                         locked_users.txt (Member 1 writes, Member 3 supplies list)
```

## 6. Dependencies Between Members

| Needs | From | What |
|-------|------|------|
| Everyone | Member 2 | enums, structs, constants |
| Members 2, 3, 4 | Member 1 | `readInteger`, `readNonEmptyText`, loaded data |
| Member 1 | Member 2 | `textToRole`, `textToResource` |
| Member 2 | Member 4 | `linearSearchUserById` |
| Member 3 | Member 2 | `checkAccess`, `getUserPointer` |
| Member 3 | Member 4 | `sortUsers` (by ID), `sortAlerts` |
| Member 4 | Member 3 | alerts, scores, locked list, heatmap table |

## 7. Header Organisation (`vaultify.h`)

One header, marked sections, to avoid merge conflicts:

```
// ===== INCLUDE GUARD =====
// ===== CONSTANTS =====            (Member 2)
// ===== ENUMS =====                (Member 2, Member 4 for MenuOption)
// ===== STRUCTS =====              (Member 2)
// ===== MEMBER 1 PROTOTYPES =====
// ===== MEMBER 2 PROTOTYPES =====
// ===== MEMBER 3 PROTOTYPES =====
// ===== MEMBER 4 PROTOTYPES =====
```

Every `.cpp` file includes it with `#include "../include/vaultify.h"`.

## 8. Build

From the repository root:

```
g++ src/*.cpp -o vaultify
```

In Visual Studio, add all files in `src` to one project and add the `include` folder as the include path (or keep the relative include shown above).

## 9. File Formats

See `SHARED_AGREEMENTS.md` section 4 for the exact formats and example lines.

## 10. Error Handling Strategy

| Situation | Handling |
|-----------|----------|
| Invalid typed input | Message and new prompt, never exit |
| End of input | Input function returns failure, menu exits cleanly |
| Missing file | Message, continue with what is loaded |
| Malformed line | Skip, count, report with line number |
| Unknown user ID | "Not found" message |
| Out-of-range index | Checked before every access; treated as denied or skipped |
| Empty data | Clear message, no crash |
| Output file cannot open | Message, no crash |
