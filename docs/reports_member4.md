# Vaultify — Member 4 Completion & Security Audit Report

**Role:** Feature Developer & Integration Lead — Member 4  
**Branch:** `Member4`  
**Frontend:** Python Raylib GUI (`main.py` + `backend.py`)  
**Backend:** Standard C++17 (`include/vaultify.h`, `src/search_sort.cpp`, `src/reports.cpp`, `src/gui_bridge.cpp` → `vaultify_backend.dll`)  
**Date:** 2026-12-11

---

## 1. Executive Summary

All Member 4 deliverables were implemented across 7 structured phases on the `Member4` branch without modifying `main`, merged cleanly with Member 2's shared header types (`origin/main` PR #5), connected to the Raylib GUI (`main.py`) through a hardened C-ABI shared library (`vaultify_backend.dll` + Python `ctypes`), documented in `README.md`, pushed to `origin/Member4`, and verified through a full security audit and test suite.

---

## 2. Summary of All Tasks Completed (Phases 1–7)

### Phase 1: Branch Sync & Shared Header Setup (`include/vaultify.h`)
- Switched to branch `Member4` and fast-forwarded cleanly to `main`.
- Configured `include/vaultify.h` with `#ifndef VAULTIFY_H` include guards, `<string>` and `<vector>` headers, section markers for all four members (`MEMBER 1` to `MEMBER 4`), and exact type alignment with Member 2's structs and constants.
- Added Member 4's `MenuOption` and `UserSortKey` enums (eliminating magic numbers) and const-correct, documented prototypes for all Member 4 functions.

### Phase 2: Hand-Written Search Algorithms (`src/search_sort.cpp`)
Implemented without any standard library search functions (`std::find`, `std::binary_search`):
1. **`linearSearchUserById(users, targetId)`** — Linear scan returning the matching user index or `NOT_FOUND_INDEX` (`-1`). Handles empty vectors, missing IDs, and negative IDs safely.
2. **`linearSearchUsersByName(users, targetName)`** — Case-insensitive exact match after trimming leading/trailing ASCII whitespace; returns all matching indices. Rejects empty queries and queries exceeding `MAX_INPUT_LENGTH` (`50`).
3. **`binarySearchLockedId(lockedIds, targetId)`** — $O(\log N)$ binary search on sorted ascending `lockedIds` using overflow-safe midpoint calculation (`low + (high - low) / 2`) and signed index bounds to prevent unsigned underflow when searching below index `0`.

### Phase 3: Hand-Written Sorting Algorithms (`src/search_sort.cpp`)
Implemented without `std::sort` or any library sort:
1. **`sortUsers(users, sortKey)`** — In-place manual **insertion sort** (pass-by-reference) supporting all 4 keys via `shouldUserComeBefore`:
   - `SORT_BY_ID` (ascending)
   - `SORT_BY_ROLE` (ascending enum order, tie-break by ID)
   - `SORT_BY_FAILED_COUNT` (descending, tie-break by ID)
   - `SORT_BY_RISK_SCORE` (descending, tie-break by ID)
   - Safe fallback to `SORT_BY_ID` if an invalid enum value is passed.
2. **`sortAlerts(alerts)`** — In-place manual **insertion sort** ordering by `severity` descending (`CRITICAL` → `HIGH` → `MEDIUM` → `LOW`), then `time` ascending, then `userId` ascending.

### Phase 4: Display Tables & Security Report Writer (`src/reports.cpp`)
1. **`displayUsers(users, lockedIds)`** — Aligned table (`ID`, `NAME`, `ROLE`, `FAILED`, `RISK`, `STATUS`) with locked status verified via `binarySearchLockedId`.
2. **`displayAlerts(alerts)`** — Sorts a local copy via `sortAlerts` and formats timestamps safely as `HH:MM:SS` with bounds checking on `[0, SECONDS_PER_DAY)`.
3. **`displayHeatmap(heatmap, numRows, numCols)`** — Aligned 5-resource × 6-time-block (`00-03` to `20-23`) table clamping `numRows` to `NUM_RESOURCES` and `numCols` to `NUM_TIME_BLOCKS`.
4. **`writeSecurityReport(...)`** — Validates the output path, handles open/write failures without crashing, and writes all 6 required sections even when zero alerts exist:
   1. Summary counts
   2. Users table
   3. Sorted alerts
   4. Risk ranking table
   5. Locked users list
   6. Access heatmap

### Phase 5: Merge Member 2 & Combined Verification
- Committed Member 4's core C++ modules (`ef0e3f1`).
- Fetched `origin` and merged `origin/main` (containing Member 2's PR `#5` shared types & constants) into `Member4` (`2091dec`), resolving `include/vaultify.h` while preserving Member 2's `// ===== MEMBER 2 TYPES =====` section verbatim.
- Verified clean compilation of `search_sort.cpp`, `reports.cpp`, `users.cpp`, and `permissions.cpp`.

### Phase 6: C++ ↔ Raylib GUI Integration (`src/gui_bridge.cpp`, `backend.py` & `main.py`)
- Built a thin, hardened C-ABI bridge (`src/gui_bridge.cpp`) compiled into `vaultify_backend.dll` with static C/C++ runtime linkage (`-shared -static`).
- Exported **6 `extern "C"` endpoints** delegating directly to Member 4's C++ implementations:
  - `vaultify_linear_search_user_by_id`
  - `vaultify_linear_search_users_by_name`
  - `vaultify_binary_search_locked_id`
  - `vaultify_sort_users_order`
  - `vaultify_sort_alerts_order`
  - `vaultify_write_security_report`
- Wired `backend.py` via Python's built-in `ctypes` with strict `argtypes`/`restype` declarations and safe UTF-8 buffer lifetime management (`linear_search`, `insertion_sort`, `binary_search_by_id`, `get_sorted_flagged_users`, `export_security_report`, `get_security_report_preview_lines`).
- Wired all Member 4 controls & UX upgrades in `main.py`:
  - **Post-Login Character Fight Animation (`FIGHT_INTRO`):** Animated Powerpuff Girls vs. Mojo Jojo energy-beam clash with speed lines, sparks, shockwave, screen shake, victory pose, and `SKIP >>` / `Space` / `Enter` support.
  - **Users Tab:** Live-updating search bar (removed redundant Search & Refresh buttons), **Binary Search ID** button (`binary_search_by_id`), active-highlighted **Role / Failed Attempts / ID / Risk** sort buttons filled with their respective border colors, **Auto-ID (`U###`)** user registration (`generate_next_user_id`), and an inline **Edit User** panel showing all 4 roles with Admin self-role-change lock.
  - **Alerts Tab:** Flagged accounts sorted by **C++ `sortAlerts`** (`CRITICAL` → `HIGH` → `MEDIUM`) with severity badges.
  - **Reports Tab:** **Generate Security Report** (`writeSecurityReport`) + scrollable preview of the real 6-section C++ report (`data/security_report.txt`, including Risk Table, Locked Users, and Access Heatmap).

### Phase 7: Documentation & Remote Push (`README.md`)
- Wrote `README.md` with folder structure, GCC & Visual Studio build instructions, `vaultify_backend.dll` compilation, Python Raylib GUI setup, file formats, and feature/module guide (`62c911f`).
- Synced and pushed `Member4` cleanly to `origin/Member4` (`8d51b54`) without force-pushing and without modifying `main`.

---

## 3. Course Requirements Mapping (Member 4 Scope)

| Req | Requirement | How Member 4 Satisfied It |
|---|---|---|
| **R2** | Header prototypes & reference parameters | All prototypes in `include/vaultify.h` under `MEMBER 4 PROTOTYPES`; `sortUsers` and `sortAlerts` take `std::vector<...>&` |
| **R3** | Arrays passed with sizes | `displayHeatmap` and `writeSecurityReport` accept `heatmap[][NUM_TIME_BLOCKS], int numRows, int numCols` |
| **R4** | Hand-written search & sort | Manual linear search, manual binary search, manual insertion sort — zero `std::sort`/`std::find`/`std::binary_search` |
| **R5** | Safe file I/O | `writeSecurityReport` validates paths, checks `is_open()` and `!fail()`, handles empty alerts and unwritable paths |
| **R6** | Vectors & safe pointers | Uses `std::vector`, checks every raw FFI pointer for `nullptr` in `gui_bridge.cpp`, zero `new`/`delete` leaks |
| **R7** | Structs & enums | Uses `User`, `AccessRequest`, `Alert`, `Role`, `Resource`, `Severity`, `MenuOption`, `UserSortKey` |
| **R8** | Bounds checks & initialization | Every variable initialized; all array/vector indices and FFI dimensions bounds-checked |
| **R9** | Doc comments & named constants | Purpose/Inputs/Result comments on every function; zero magic numbers |
| **R10** | Documentation | Complete `README.md` with GCC, Visual Studio, and GUI run instructions |

---

## 4. Security Audit & Hardening Report

### 4.1 Static & Hardened Compiler Audit
All Member 4 C++ source files (`src/search_sort.cpp`, `src/reports.cpp`, `src/gui_bridge.cpp`) were audited with:
```powershell
g++ -std=c++17 -O2 -Wall -Wextra -Werror -Wpedantic -Wconversion -Wsign-conversion -Wshadow -Wformat=2 -Wnull-dereference -fstack-protector-strong
```
- **Result:** **0 errors, 0 warnings** across all translation units.
- **Forbidden / Unsafe API Scan:** Confirmed **zero** occurrences of `system()`, `strcpy`, `sprintf`, `gets`, `malloc`/`free`, `new`/`delete`, `cin >>`, `std::sort`, `std::find`, `std::binary_search`, sockets, or hardcoded credentials/IPs.

### 4.2 Endpoint-by-Endpoint Security Review

| Endpoint / Function | Security Controls Verified | Status |
|---|---|---|
| `linearSearchUserById` | Empty vector check, safe `std::size_t` iteration, returns `-1` on missing/negative IDs | PASS |
| `linearSearchUsersByName` | Trims whitespace, rejects empty & `> MAX_INPUT_LENGTH` queries, safe ASCII lowercase without locale UB | PASS |
| `binarySearchLockedId` | Overflow-safe midpoint `low + (high - low) / 2`, signed bounds prevent `< 0` underflow, `INT_MAX` size guard | PASS |
| `sortUsers` / `sortAlerts` | `size() <= 1` guard, `j > 0` guard prevents `j - 1` underflow, default fallback on invalid enum cast | PASS |
| `displayHeatmap` | Rejects `<= 0` dimensions, clamps `numRows`/`numCols` to `NUM_RESOURCES` × `NUM_TIME_BLOCKS` | PASS |
| `writeSecurityReport` | Rejects empty, `> 260`-char, control-char, and path-traversal (`..`) filenames; verifies `is_open()` and `!fail()` | PASS |
| `vaultify_*` (6 FFI endpoints, incl. `vaultify_sort_alerts_order`) | Validates all pointers (`nullptr`), caps counts (`<= 10000`), bounds C-string reads (`boundedString`), sanitizes role/severity enums and alert timestamps, guards heatmap `r * numCols + c` against overflow, wraps every endpoint in `try { ... } catch (...)` so no C++ exception crosses the C ABI | PASS |
| `backend.py` (`register_user`, `edit_user`, `change_role`, `generate_next_user_id`) | Enforces ADMIN-only user edits, blocks Admin self-role modification, blocks demotion of the last remaining Admin (lockout prevention), enforces unique `U###` auto-IDs, and rejects commas/newlines/control chars/`> 30`-char fields (CSV injection defense) | PASS |
| `backend.py` & `main.py` (`ctypes` + GUI) | Explicit `argtypes`/`restype`, retains encoded `bytes` buffers during FFI calls (no dangling `c_char_p`), zero `eval`/`exec`/`subprocess`/`os.system`, UI disables self-role buttons for Admin in addition to backend enforcement, graceful fallback if DLL missing | PASS |

### 4.3 Hardening Fixes Applied During This Audit
1. **Path Traversal & Length Protection (`src/reports.cpp`):** Added rejection of `..` path traversal sequences and paths longer than `MAX_REPORT_PATH_LENGTH` (`260`) inside `isSafeReportFilename`.
2. **Bounded C-String Ingestion (`src/gui_bridge.cpp`):** Added `boundedString(raw, maxLen)` to cap string copies from untrusted FFI pointers (`cUsers[i].name`, `targetName`, `filename`) so malformed/unterminated C strings cannot trigger unbounded heap allocations.
3. **FFI Dimension Overflow Protection (`src/gui_bridge.cpp`):** Added `numRows <= MAX_BRIDGE_ITEMS && numCols <= MAX_BRIDGE_ITEMS` and `std::size_t` arithmetic before indexing `heatmapFlat`.
4. **Vector Size Cast Protection (`src/search_sort.cpp`):** Added `lockedIds.size() > std::numeric_limits<int>::max()` check in `binarySearchLockedId`.
5. **RBAC & CSV-Injection Protection (`backend.py` & `main.py`):** Added `_is_safe_field` (rejects commas, newlines, control chars, and over-length strings), `generate_next_user_id` (collision-free `U###` IDs), and `edit_user` RBAC enforcement blocking non-Admin edits, Admin self-role changes, and demoting the last remaining Admin (enforced both in the UI and backend).

### 4.4 Security Advisory (Pre-Existing Simulation Code)
- `backend.py` uses a Caesar cipher (`caesar_encrypt` / `caesar_decrypt`) for fictional demo accounts in `data/users.txt`. This is intentionally part of the course simulation and **must not** be used for real credentials or production deployments.

---

## 5. Verification Evidence

All automated tests passed after final hardening:
- **Phase 2 Search Tests:** Empty lists, single element, first/middle/last/missing/negative IDs, duplicate names, case-insensitivity, whitespace trimming, over-length queries, binary search below-min & above-max.
- **Phase 3 Sort Tests:** Empty, single element, already sorted, reversed, duplicates, all 4 `UserSortKey` modes, out-of-range enum fallback, mixed alert severities & timestamps.
- **Phase 4 Report & Display Tests:** Empty data, out-of-bounds heatmap clamping, full 6-section report verification, zero-alert report, empty/control-char/path-traversal (`../evil.txt`)/unwritable filename rejection.
- **Phase 6 End-to-End Python ↔ C++ DLL & GUI Wiring Tests:** Verified `vaultify_backend.dll` loads in Python 3.15 (`cpp_backend_loaded == True`), executes linear search, insertion sort (`id`/`role`/`failed`/`risk`), binary search, `sortAlerts` (`CRITICAL` before `HIGH`), and 6-section report export + preview via `ctypes`, and passes `py_compile` on both `main.py` and `backend.py`.
- **Re-Audit Security Negative Tests (Post-Wiring & RBAC):** Verified all 6 FFI endpoints reject `nullptr`, negative counts (`-1`, `-3`), over-limit counts (`20000 > MAX_BRIDGE_ITEMS`), empty/over-length (`300 > 260`) filenames, and path traversal (`../evil.txt` → `Error: Invalid report filename.`); verified `generate_next_user_id` collision-free increments, CSV-injection rejection (commas, newlines, >30 chars), non-Admin edit rejection, Admin self-role-change rejection, and last-Admin demotion rejection, with **0** compiler warnings and **0** unsafe API matches across C++ and Python.
