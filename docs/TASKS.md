# VAULTIFY: MASTER TASK LIST

One checklist for the whole project. Tick items as they are merged into `main`. Detailed task lists per member are in `MEMBERx_REQUIREMENTS.md`.

Legend: `[ ]` not done, `[x]` done.

---

## Phase 0: Setup

- [x] Create the GitHub repository
- [x] Folder skeleton on `main`
- [x] Create `Member1` to `Member4` branches
- [x] Upload requirements documents to `docs`
- [ ] Create placeholder files: `validation.cpp`, `files.cpp`, `detection.cpp`, `analysis.cpp`, `search_sort.cpp`
- [ ] Add these six documents to `docs`: `PRD.md`, `ARCHITECTURE.md`, `Rules.md`, `DESIGN.md`, `MEMORY.md`, `TASKS.md`
- [ ] Delete `docs/notes.txt`
- [ ] Sync all four member branches with `main`
- [ ] Each member fills in name, registration number and GitHub username in their file and in `MEMORY.md`
- [ ] Each member clones the repository and checks out their branch
- [ ] First group meeting: agree `SHARED_AGREEMENTS.md`, permission table, meeting time
- [ ] Confirm with the instructor that a 4-member group is allowed
- [ ] Submit the proposal (Week 1 after mids)

## Phase 1: Foundations (must come first)

| Owner | Task | Done |
|-------|------|------|
| Member 2 | Enums, structs, constants in `vaultify.h` with include guards and marked sections | [ ] |
| Member 4 | `MenuOption` enum, `displayMenu`, menu loop with a stub for every option | [ ] |
| Member 1 | `trimSpaces`, `readInteger` tested alone | [ ] |
| Member 3 | Sample data files in `data/` | [ ] |
| Member 3 | Hand-calculated expected results in `docs/expected_results.md` | [ ] |
| All | Project compiles with `g++ src/*.cpp -o vaultify` | [ ] |

## Phase 2: Core Modules

**Member 1: Input and Files**

- [ ] `readNonEmptyText`
- [ ] `parseTimeToSeconds`
- [ ] `splitLine`
- [ ] `loadUsers`
- [ ] `loadPermissions`
- [ ] `loadRequests`
- [ ] `loadRules`
- [ ] `saveLockedUsers`
- [ ] `docs/file_formats.md`

**Member 2: Users and Permissions**

- [ ] `textToRole`, `textToResource`, `roleToText`, `resourceToText`
- [ ] `checkAccess`
- [ ] `getUserPointer`
- [ ] `registerUser`
- [ ] `changeUserRole`
- [ ] `handleCheckAccess`
- [ ] `saveAccessHistory`

**Member 3: Detection and Analysis**

- [ ] `processRequests`
- [ ] `countDeniedPerResource`
- [ ] `addAlert`
- [ ] `detectRepeatedDenials`
- [ ] `detectPrivilegeProbing`
- [ ] `detectOffHours`
- [ ] `runDetection`
- [ ] `calculateRiskScores`
- [ ] `buildLockedList`
- [ ] `buildHeatmap`

**Member 4: Menu, Search, Sort and Report**

- [ ] `linearSearchUserById`
- [ ] by-name search
- [ ] `binarySearchLockedId`
- [ ] `sortUsers`
- [ ] `sortAlerts`
- [ ] `displayUsers`
- [ ] `displayAlerts`
- [ ] `displayHeatmap`
- [ ] `writeSecurityReport`
- [ ] Wire options 1 to 11

## Phase 3: Integration

- [ ] All 11 menu options work together
- [ ] Output matches `docs/expected_results.md` exactly
- [ ] All bad-input and bad-file test cases pass
- [ ] No compiler warnings that nobody can explain
- [ ] No memory leaks, all indexes and pointers checked
- [ ] Every function has a comment; no magic numbers
- [ ] `README.md` written (compile and run, folders, formats, menu guide)
- [ ] Test on a second computer with GCC and Visual Studio

## Phase 4: Testing and Report

- [ ] At least 8 documented test cases (input, expected, actual, screenshot) including invalid input
- [ ] At least 3 problems faced written down
- [ ] Limitations written
- [ ] Flowchart and design section
- [ ] R1 to R9 mapping table (where in the code each is met)
- [ ] Half a page on the security concept learned
- [ ] AI-use declaration
- [ ] Task division section
- [ ] Report exported to PDF

## Phase 5: Submission and Viva

- [ ] Final zip: `.cpp` files, header, sample data, README
- [ ] Zip compiles and runs without changes on another computer
- [ ] Report PDF and zip uploaded to GCR (Week 15)
- [ ] Viva practice: each member explains another member's module once
- [ ] Each member can explain their own code line by line
- [ ] Demo run rehearsed (Week 16)

## Dependencies at a Glance

| This task | Waits for |
|-----------|-----------|
| Any struct or enum use | Member 2's header types |
| `loadUsers` and other loaders | Member 2's structs and `textToRole`, `textToResource` |
| Detection rules | Member 2's `checkAccess` and Member 1's loaders (or hard-coded test data) |
| `buildLockedList` | Member 4's `sortUsers` |
| Report | Member 3's alerts, scores, heatmap |
| Testing against answer key | Member 3's `expected_results.md` |

## Suggested Weekly Rhythm

| Week | Focus | Fill in dates |
|------|-------|---------------|
| 1 | Setup, meeting, proposal, header types, menu skeleton, `readInteger`, sample data | |
| 2 | Arrays, search, sort, conversions, access check | |
| 3 | File loaders, users, pointers | |
| 4 | Detection rules, risk, heatmap | |
| 5 | Display, report, integration | |
| 6 | Testing, bug fixing, README, report draft | |
| 7 | Cross-computer test, report final, viva practice | |

Adjust the number of weeks to match the real calendar, and keep one full week for integration and testing before Week 15.
