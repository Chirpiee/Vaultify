# VAULTIFY
## MEMBER 3: REQUIREMENTS DOCUMENT + DEVELOPMENT TASKS

**Assigned Modules:**
1. Request Processing and Suspicious-Behaviour Detection
2. Risk Scoring, Locked Users and Access Heatmap

**Project:** Vaultify
**Role:** Feature Developer, Member 3
**Branch:** `Member3`
**Development Model:** Individual feature branch
**Language:** C++ (standard library only), console program
**Source files owned:** `src/detection.cpp`, `src/analysis.cpp`
**Shared reference:** read `SHARED_AGREEMENTS.md` first (menu, constants, file formats, permission table, rule definitions)

| Field | Value |
|---|---|
| Name | _fill in_ |
| Registration no. | _fill in_ |
| GitHub | [@username](https://github.com/username) |

---

# PART 1: PROJECT RESPONSIBILITY

## 1.1 Role and Ownership

Member 3 turns raw access requests into alerts, risk scores, locked users and a heatmap. Member 3 also creates the sample data and the hand-calculated answer key that the whole team tests against.

Member 3 owns:

- Processing every loaded request through the permission matrix.
- The three detection rules: REPEATED_DENIALS, PRIVILEGE_PROBING, OFF_HOURS.
- The alert list.
- Risk scores and the locked-user list.
- The 1-D array of denied counts per resource.
- The 2-D heatmap table (calculation only).
- Menu options 5, 6 and the calculation part of 9.
- The sample data files and `docs/expected_results.md`.

Member 3 must NOT:

- Change the menu numbers, rule definitions or file formats without a group decision.
- Write loaders (Member 1), types and access check (Member 2), or search, sort, display and report code (Member 4).
- Use classes and objects, `system()`, sockets, external libraries or library sort and search functions.
- Use real names, real passwords, real IP addresses or other real data in the sample files.
- Modify another member's files without coordination.

---

# PART 2: REQUIREMENTS

## 2.1 Sample Data and Answer Key

**FR-01: Sample data files**

Create in `data/`: `users.txt`, `permissions.txt`, `requests.txt`, `rules.txt`, following `SHARED_AGREEMENTS.md`. Requirements:

- At least 8 users covering all four roles.
- At least 25 request lines, in time order, covering all resources.
- Cases that trigger each of the three rules, and cases that deliberately do not (for example, one denial short of the threshold).
- At least one user who reaches the lock threshold.
- Deliberate bad lines (missing field, unknown role, letters in a number, impossible time) kept in a separate file such as `data/bad_requests.txt` so the main sample stays clean.
- Only made-up data.

**FR-02: Hand-calculated expected results**

Before writing detection code, calculate on paper and save in `docs/expected_results.md`: which alerts fire and in what order, each user's risk score, who is locked, the denied-per-resource counts, and the full heatmap table. This is the answer key for all testing.

## 2.2 Request Processing

**FR-03: Process requests**

Option 5, step 1. For every request, in file order, find the user, look up the decision with Member 2's access check, store the decision in the request, and increase the user's `failedCount` when denied. Requests from unknown users are skipped and counted.

**FR-04: Denied counts per resource**

Fill a 1-D array (size `NUM_RESOURCES`) with the number of denied requests for each resource. The array and its size are passed in.

## 2.3 Detection Rules

**FR-05: REPEATED_DENIALS**

At a denied request, if the same user has at least n denied requests within the last w seconds (including this one), raise an alert. Parameters n and w come from the loaded rule.

**FR-06: PRIVILEGE_PROBING**

At a denied request, if the same user has been denied on at least n different resources within the last w seconds, raise an alert.

**FR-07: OFF_HOURS**

At a request for a sensitive resource (EMPLOYEE_RECORDS, FINANCIAL_REPORTS, SYSTEM_SETTINGS), if the hour h satisfies a <= h < b, raise an alert. Parameters a and b come from the loaded rule.

**FR-08: One alert per user per rule**

Each rule raises at most one alert per user. The alert stores the rule name, user ID, severity (from the rule), the time of the triggering request, and a short reason text such as "3 denials within 120 s".

**FR-09: Run detection**

Option 5, step 2. Clear any old alerts, then apply every loaded rule, then report how many alerts were raised. If no requests or no rules are loaded, print a clear message instead of failing.

## 2.4 Risk Scoring and Locking

**FR-10: Risk scores**

Option 6. Reset every user's score, then add points per alert (LOW 1, MEDIUM 3, HIGH 5, CRITICAL 10, as named constants) to the alert's user.

**FR-11: Locked-user list**

Users at or above `LOCK_THRESHOLD` are locked. Build the list of locked IDs in ascending ID order. To do this, call Member 4's sort to order the users by ID first, then collect the IDs. The list is then ready for Member 4's binary search and for Member 1's `saveLockedUsers`.

## 2.5 Heatmap

**FR-12: Heatmap calculation**

Option 9. Fill a 2-D table (rows = resources, columns = 4-hour time blocks, sizes `NUM_RESOURCES` by `NUM_TIME_BLOCKS`) with the number of requests. Convert each time to a block index and check that the index is in range before counting. Member 4 displays the table.

---

# PART 3: FUNCTION REQUIREMENTS (10 functions)

Names and purposes only. You design the code yourself.

| # | Function | Purpose | Inputs | Result |
|---|----------|---------|--------|--------|
| 1 | `processRequests` | Decide every request and update failed counts | **reference** to requests, **reference** to users, matrix | number of unknown-user requests skipped |
| 2 | `countDeniedPerResource` | Fill a 1-D array of denied counts | requests, array, array size | none |
| 3 | `detectRepeatedDenials` | Apply the REPEATED_DENIALS rule | requests, rule, **reference** to alerts | none |
| 4 | `detectPrivilegeProbing` | Apply the PRIVILEGE_PROBING rule | requests, rule, **reference** to alerts | none |
| 5 | `detectOffHours` | Apply the OFF_HOURS rule | requests, rule, **reference** to alerts | none |
| 6 | `addAlert` | Add one alert unless the user already has one for that rule | **reference** to alerts, rule name, user ID, severity, time, reason | `true` if added |
| 7 | `runDetection` | Option 5 handler: clear alerts, apply every rule | requests, rules, **reference** to alerts | number of alerts |
| 8 | `calculateRiskScores` | Option 6: add points per alert to each user | alerts, **reference** to users | none |
| 9 | `buildLockedList` | Collect locked IDs in ascending order | users, **reference** to the IDs vector | none |
| 10 | `buildHeatmap` | Option 9: fill the 2-D count table | requests, table, row and column sizes | none |

**Design tip:** the three rule functions share one shape (loop over requests, test a condition, call `addAlert`). Write `detectRepeatedDenials` completely, then adapt it. Keep every threshold, point value and block size as a named constant.

**Course requirements this module covers:** R3 (1-D array and 2-D heatmap, passed with sizes), R6 (vectors, references), R7 (structs and enums in use), R8 (window and block index checks), R9 (named constants, comments).

---

# PART 4: CONSOLE BEHAVIOUR REQUIREMENTS

Example alert line after Member 4 sorts and prints (wording is yours):

```
[HIGH] 09:20:15 REPEATED_DENIALS user 104 - 3 denials within 120 s
```

Rules:
- Empty data (no requests, no rules, no users) always gives a clear message, never a crash.
- Output order and values must match `docs/expected_results.md` exactly.
- Messages say how many alerts, how many unknown-user requests, and how many users locked.

---

# PART 5: DEVELOPMENT TASKS

## TASK 1: Repository Setup

- [ ] Pull the latest `main` into the `Member3` branch.
- [ ] Read `SHARED_AGREEMENTS.md` fully.
- [ ] Create `src/detection.cpp` and `src/analysis.cpp`.
- [ ] Add your prototype section in `vaultify.h` under `// ===== MEMBER 3 PROTOTYPES =====`.

**Deliverable:** Branch ready, files created, compiles.

## TASK 2: Sample Data and Answer Key

- [ ] Write `users.txt`, `permissions.txt`, `requests.txt`, `rules.txt` in `data/`.
- [ ] Write a separate bad-lines file for malformed-line testing.
- [ ] Calculate expected alerts, scores, locked users, denied counts and heatmap on paper.
- [ ] Save the results in `docs/expected_results.md`.
- [ ] Share the files with Member 1 so the loaders can be tested.

**Deliverable:** Sample data and answer key.

## TASK 3: Request Processing

- [ ] Implement `processRequests`.
- [ ] Implement `countDeniedPerResource`.
- [ ] Test with known users, unknown users and an empty request list.

**Deliverable:** Requests decided and counted correctly.

## TASK 4: Detection Rules

- [ ] Implement `addAlert` with the one-alert-per-user-per-rule check.
- [ ] Implement `detectRepeatedDenials`.
- [ ] Implement `detectPrivilegeProbing`.
- [ ] Implement `detectOffHours`.
- [ ] Implement `runDetection`.
- [ ] Compare the alerts with `docs/expected_results.md`.

**Deliverable:** Alerts match the answer key.

## TASK 5: Risk Scores and Locking

- [ ] Implement `calculateRiskScores`.
- [ ] Implement `buildLockedList` using Member 4's sort by ID.
- [ ] Test a user exactly at the threshold and one point below.

**Deliverable:** Scores and locked list match the answer key.

## TASK 6: Heatmap

- [ ] Implement `buildHeatmap` with a block index check.
- [ ] Test times 00:00:00 and 23:59:59 and block boundaries (03:59:59 and 04:00:00).
- [ ] Compare with the answer key.

**Deliverable:** Heatmap table matches the answer key.

## TASK 7: Integration and Testing

- [ ] Work with Member 4 so options 5, 6 and 9 are wired into the menu.
- [ ] Work with Member 1 so `saveLockedUsers` receives your list.
- [ ] Run every test case in Part 8.
- [ ] Send results to Member 1 for the test table.

**Deliverable:** Tested Member 3 modules.

## TASK 8: Report Duties

- [ ] Write the limitations section of the report (with input from everyone).
- [ ] Write 3 to 4 sentences on detecting privilege probing and anomalous access as a security idea for the report.
- [ ] Add your real "problems faced" to `docs/problems_log.md`.

**Deliverable:** Limitations section and report text.

---

# PART 6: ACCEPTANCE CRITERIA

Member 3's work is accepted when:

1. Sample data files exist, are fictional, and load without errors.
2. `docs/expected_results.md` exists and was calculated before the code was finished.
3. Every request is decided using the permission matrix.
4. Requests from unknown users are skipped, counted and reported.
5. REPEATED_DENIALS, PRIVILEGE_PROBING and OFF_HOURS each raise exactly the alerts in the answer key.
6. No rule raises more than one alert per user.
7. Risk scores match the answer key.
8. A user exactly at the threshold is locked, and one point below is not.
9. The locked list is in ascending order.
10. The denied-per-resource array matches the answer key.
11. The heatmap matches the answer key, including block boundaries.
12. Empty data produces a clear message and no crash.
13. All thresholds and points are named constants, and every function has a comment.
14. The code compiles with `g++ src/*.cpp -o vaultify` together with the other modules.
15. You can explain every rule function line by line in the viva.

---

# PART 7: HANDOFF TO OTHER MEMBERS

| To | What Member 3 provides |
|---|---|
| Everyone | Sample data files and `docs/expected_results.md` |
| Member 1 | Locked ID list for `saveLockedUsers`, sample files for loader testing |
| Member 4 | Alerts vector, scores, locked list, denied counts, heatmap table for display and report |

| From | What Member 3 needs |
|---|---|
| Member 1 | Loaded users, requests, rules and matrix |
| Member 2 | Types, `checkAccess`, `getUserPointer` |
| Member 4 | `sortUsers` (by ID, for the locked list) and `sortAlerts` |

---

# PART 8: TEST CASES TO RUN

| # | Input or situation | Expected |
|---|---|---|
| 1 | Empty request list, then run detection | Clear message, no alerts, no crash |
| 2 | No rules loaded, then run detection | Clear message, no alerts |
| 3 | User with exactly n denials inside the window | REPEATED_DENIALS alert |
| 4 | User with n minus 1 denials | No alert |
| 5 | n denials but spread wider than w seconds | No alert |
| 6 | Same user triggers a rule twice | Only one alert for that rule |
| 7 | User denied on n different resources inside the window | PRIVILEGE_PROBING alert |
| 8 | Sensitive resource at hour a, and at hour b | Alert at a, no alert at b |
| 9 | General document access at an off hour | No OFF_HOURS alert |
| 10 | Request from an unknown user | Skipped and counted |
| 11 | User at exactly `LOCK_THRESHOLD` | Locked |
| 12 | User one point below the threshold | Not locked |
| 13 | Request at 00:00:00 and 23:59:59 | Both counted in valid heatmap blocks |
| 14 | Request at 03:59:59 and 04:00:00 | Different heatmap blocks |

---

# PART 9: VIVA PREPARATION

Be ready to answer without notes:

- Walk through one rule on the sample data.
- Why only one alert per user per rule?
- How do you calculate the time window, and what happens at its edges?
- What does each heatmap cell mean, and how does a time map to a column?
- Why must the locked list be sorted?
- What happens if there are no requests?
- Explain the 1-D array: what does each index mean?

---

# PART 10: OUT OF SCOPE

Not Member 3's responsibility:

- Input validation and file loaders (Member 1).
- Enums, structs, access check, register and change role (Member 2).
- Search, sort, menu loop, display tables, report, README, merging (Member 4).

---

# PART 11: DEFINITION OF DONE

A feature is complete only when:

- Its output matches the hand-calculated answer key exactly.
- It works with the shared project and compiles with `g++ src/*.cpp -o vaultify`.
- Empty and invalid data are handled safely.
- Every function has a comment (purpose, inputs, result).
- No magic numbers, no uninitialised variables, no unchecked indexes.
- Changes are committed to the `Member3` branch and a pull request is open.
- The feature is tested and the test cases are recorded.

**Final Deliverable:** Two fully working Vaultify modules: Request Processing and Detection, and Risk Scoring, Locked Users and Heatmap.
