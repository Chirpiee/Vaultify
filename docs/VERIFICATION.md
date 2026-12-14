# Vaultify verification, 14 December 2026

**GUI integration review** ? The desktop GUI is the delivery target. Earlier console-only descriptions in PRD.md and ARCHITECTURE.md are historical. The Python entry point is main.py and the tested C++ library is vaultify_engine.dll. The existing fictional sign-in remains part of the simulator. There are 11 sidebar views for admins and managers. Employee and guest navigation is intentionally limited.

## GUI checklist

| View | Implementation and evidence |
|---|---|
| Dashboard | Live counts and recent activity. The quick action opens Data Files. |
| Users | Registration, role edits, password changes, directory search, four sorts and a binary lookup of sorted locked IDs. |
| Check Access | All 20 permission cells tested with grants before lock-triggering denials. C++ decisions include a GUI explanation. Risk and login locks block access. |
| Permission Matrix | Five resources. Draft changes take effect on a successful save. Reload waits for Save or Discard edits. Logout discards drafts. |
| Access History | Saved interactive checks, filters, clear and restore. Empty logs show labeled examples. Batch logs are isolated. |
| Alerts | Live rules, login locks and risk locks. The risk reset starts a new monitoring period after admin confirmation. |
| Reports | Six C++ sections plus decision history. The copied data produced 12 users, 11 checks, 2 alerts and 1 lock. |
| Data Files | Input totals, warnings and line numbers. Tests include empty folders, invalid times, duplicate permissions, unknown roles and invalid rule bounds. |
| Process Requests | The 25-row demo produced 4 alerts and 1 lock. A second fixture verifies registered-user processing and unknown-ID skips. Batch runs use isolated snapshots. |
| Heatmap | Five resources and six time blocks. Results for all 30 demo cells matched the answer key. |
| Help / About | Usage guidance and roles. Logout and window close are separate from sidebar navigation. |

The report and user directory include both login locks and active risk locks. A temporary copy of the existing history produced a score of 10 for U1000. The review did not reset this account. An administrator can review and reset risk for all accounts from Alerts. That action preserves history.

## Repeatable verification

All 19 automated tests passed. GCC built all top-level C++ sources with C++17, warnings as errors and static runtime linkage. The DLL and Python tests ran on this Windows machine. See README.md for commands and tests/test_vaultify.py for assertions. Each test uses temporary data. The GUI test drives the application loop with simulated input and drawing functions.

| Test input | Expected result | Observed |
|---|---|---|
| New account, restart, replacement password | New credentials work, old password fails after replacement | Pass |
| Duplicate, blank, oversized, unauthorized or self-demotion request | Reject without account changes | Pass |
| Three wrong passwords, reload, admin reset | Lock survives restart, reset restores login | Pass |
| Four roles across five resources | 12 grants, 8 denials, report counts 20 checks | Pass |
| Empty log, legacy row, new check, filters | Demo only when empty, saved rows persist | Pass |
| Invalid log bytes and simulated write failures | Visible warning and rollback on failed registration | Pass |
| Sort directory and find the twelfth account | Correct ID remains searchable | Pass |
| 25-request fixture | Four alerts, one risk lock, interactive files unchanged | Pass |
| Simulated sign-in, registration, access, clear, restore, click former demo button area | Thirteenth user visible and denied check restored, typed password absent from drawn text | Pass |
| Three different denials, restart and review | Lock persists, blocks an allowed resource, clears after review, preserves history | Pass |
| Invalid inputs and missing files | Specific file and line diagnostics, no crash | Pass |
| registered-user batch with malformed and unknown rows | Only valid decisions saved and counted in the batch heatmap | Pass |
| Failed run and reload after a successful demo | Previous batch, report link and loaded data preserved | Pass |
| Saved log missing during reload | Prior checks retained and error displayed | Pass |
| Replay after permission change | Recalculated result written separately, original history unchanged | Pass |

## Window and motion checks

The scripted GUI test runs the worker queue and maps pointer events through a 1920 by 1200 viewport. Additional tests cover the pointer transform at several sizes, pending work and UI-thread callbacks, retry after an exception, and motion of all four empty-state sprites. A separate hidden Raylib smoke test used temporary accounts and real rendering. It resized the window from 1120 by 700 to 1440 by 810. Native title-bar interaction remains a manual check.

## Outstanding risks and submission evidence

- MEMBER1–4 requirements, TASKS.md and the member reports cover additional manual, integration and delivery work. The tests above do not certify every function, R1–R10, a Visual Studio build, a visible-window walkthrough, screenshots, the final PDF, the zip or a second computer.
- The GUI uses Python for account validation, input diagnostics and persistence. C++ evaluates permissions, batch requests, detection, risk, search, sorting, heatmaps and report tables. The native analysis limit is 10,000 records and 10,000 users. Local operations run in a single worker. A long batch delays subsequent actions. Drawing, live filtering and input handling stay on the UI thread. A missing rule blocks access checks until the rule data is repaired and reloaded.
- Decision D10 in MEMORY.md excludes AI-written code. Rules.md also requests an AI-use declaration. This review used Codex to inspect documentation, edit Python and C++, build a DLL, create test fixtures and tests, and write documentation. Do not claim unaided authorship. Confirm the applicable course policy before submitting.
- The simulator trusts local files and the running process. It has no independent authorization service, tamper-proof audit log, concurrent writer protection or recovery workflow if all admins are locked. Existing accounts may retain the previous shared password until replaced. Use **Edit User** to set a distinct fictional password for those accounts. A successful legacy login changes storage but preserves the password itself.
- Historical four-field rows rely on username matching. Renaming or reusing a legacy name can leave its earlier records unresolved or misattributed. Login and resource attempts are now separate, but old counters cannot be reconstructed reliably. Do not use this as a production access-control system.
