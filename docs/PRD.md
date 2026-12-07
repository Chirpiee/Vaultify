# VAULTIFY: PRODUCT REQUIREMENTS DOCUMENT (PRD)

**Course:** Programming Fundamentals CS-111, Fall 2026, Air University, Islamabad
**Department:** Cyber Security
**Instructor:** Iram Fatima Hashmi
**Team:** 4 members (see `MEMORY.md` for names)
**Language:** C++ (standard library only), console program

---

## 1. Overview

Vaultify is a console-based simulation of an **access control and permission management system**. It models how an organisation decides which employees may open which resources, records every request, detects suspicious access behaviour, scores the risk of each user, locks risky users, and produces a security report.

It is a **simulation**. It works on made-up data from files or from the user. It does not use real networks, real credentials or real personal data.

## 2. Problem Statement

Organisations store sensitive resources such as employee records, financial reports and system settings. Two security problems appear again and again:

1. **Over-permission:** users can open resources they do not need (violating least privilege).
2. **Unnoticed probing:** a user repeatedly tries resources they are not allowed to open, or accesses sensitive resources at odd hours, and nobody notices.

Vaultify demonstrates how role-based access control (RBAC) and simple log analysis address both problems.

## 3. Goals

| # | Goal |
|---|------|
| G1 | Enforce role-based permissions through a role by resource matrix |
| G2 | Record every access request and its decision |
| G3 | Detect suspicious behaviour with explainable rules |
| G4 | Score user risk and lock users at a threshold |
| G5 | Present results as tables, a heatmap and a report file |
| G6 | Meet every course requirement R1 to R10 meaningfully |

## 4. Users

| User | Needs |
|------|-------|
| Security administrator | Load data, register users, change roles, review alerts and locked users, export a report |
| Instructor and examiners | Run the program from the zip, test invalid input, read the code in the viva |

## 5. Scope

**In scope**

- Users with roles (ADMIN, MANAGER, EMPLOYEE, GUEST)
- Five resources (PUBLIC_NOTICES, GENERAL_DOCS, EMPLOYEE_RECORDS, FINANCIAL_REPORTS, SYSTEM_SETTINGS)
- Permission matrix loaded from file
- Manual access check and batch request processing
- Three detection rules: REPEATED_DENIALS, PRIVILEGE_PROBING, OFF_HOURS
- Risk scores, lock threshold, locked-user list
- Search (linear and binary), sort (bubble or insertion), heatmap
- File input and output with safe handling of missing and malformed files

**Out of scope**

- Real authentication, passwords or encryption
- Operating-system permissions
- Networking, sockets, `system()`, external libraries
- Classes and objects (not covered in the course)
- Any real or personal data

## 6. Features (one per menu option)

| # | Feature | Description |
|---|---------|-------------|
| 1 | Load data | Read users, permissions, requests and rules; report skipped lines with line numbers |
| 2 | Register user | Add a user with a unique ID and a valid role |
| 3 | Change role | Update a user's role through a pointer |
| 4 | Check access | Manual request: GRANTED or DENIED with a reason, recorded in history |
| 5 | Process and detect | Decide every loaded request, then apply all detection rules |
| 6 | Risk and locking | Score users from alerts, lock users at or above the threshold |
| 7 | Search | By ID (linear), by name (linear), is-locked check (binary) |
| 8 | Sort users | By ID, role, failed attempts or risk score (own sort) |
| 9 | Heatmap | 2-D table of requests by resource and 4-hour time block |
| 10 | Export report | Write `security_report.txt` |
| 11 | Exit | Confirm and leave cleanly |

## 7. Course Requirements Mapping (R1 to R10)

| Req | Requirement | How Vaultify meets it | Owner |
|-----|-------------|-----------------------|-------|
| R1 | Menu loop and validated input | 11-option menu loop; `readInteger` rejects letters, empty, negative, decimal, out-of-range, huge values | M4, M1 |
| R2 | 8+ functions, header file, reference parameter | 40 functions, `vaultify.h`, many reference parameters | All |
| R3 | 1-D and 2-D arrays passed with sizes | 2-D permission matrix and heatmap; 1-D denied counts per resource | M2, M3 |
| R4 | Own search and sort | Linear search, binary search, bubble or insertion sort | M4 |
| R5 | File read and write, missing and malformed files | Four input files, three output files, skipped-line report | M1, M2, M4 |
| R6 | `std::vector` and pointer use | Vectors of users, requests, alerts, rules; `User*` from `getUserPointer` | M2, All |
| R7 | Struct as record, enum | `User`, `AccessRequest`, `Alert`, `Rule`; `Role`, `Resource`, `Decision`, `Severity`, `MenuOption` | M2 |
| R8 | Safe coding | Every index checked, input validated before use, variables initialised | All |
| R9 | Clean code | Comments, names, named constants | All |
| R10 | README and sample files | `README.md` and `data/` samples included in the zip | M4, M3 |

## 8. Non-Functional Requirements

- Must compile and run **without changes** in Visual Studio or GCC.
- Must never crash on bad input, bad files or empty data.
- No memory leaks, no unchecked array or vector access.
- Output must match the hand-calculated expected results in `docs/expected_results.md`.
- Every member can explain their own code line by line in the viva.

## 9. Success Criteria

1. All 11 menu options work and are wired together.
2. All three detection rules produce exactly the expected alerts on the sample data.
3. Invalid input and bad files are handled with clear messages.
4. At least 8 documented test cases pass, including invalid input.
5. The final zip compiles and runs on a second computer.
6. The report is complete, including limitations and the AI-use declaration.

## 10. Milestones

| Milestone | When |
|-----------|------|
| Proposal | Week 1 after mids |
| Final submission (report PDF and zip on GCR) | Week 15 |
| Demo and viva | Week 16 |

## 11. Risks

| Risk | Mitigation |
|------|------------|
| Header merge conflicts | Marked sections per member in `vaultify.h` |
| Last-week integration problems | Merge small pieces often, integrate one week early |
| A member cannot explain their code | Review rotation and viva swap practice |
| Uneven workload | Rebalance functions early, update `MEMORY.md` |
