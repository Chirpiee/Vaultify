# Vaultify — Member 2 Completion & Security Audit Report

**Role:** Feature Developer & Shared Types Lead — Member 2  
**Branch:** `Member2`  
**Frontend / Backend Integration:** Python Raylib GUI (`main.py` + `backend.py`), C++ Console / DLL backend (`src/users.cpp`, `src/permissions.cpp`, `include/vaultify.h`)  
**Date:** 2026-12-11

---

## 1. Executive Summary

All Member 2 deliverables were implemented on the `Member2` branch without modifying `main`, integrated with the shared project architecture and Python GUI application (`main.py` + `backend.py`), pushed to `origin/Member2`, and verified through a complete functional and security audit. Member 2 delivered the foundational project enums, structs, and constants in `include/vaultify.h` upon which all other members depend, as well as robust user management, permission matrix checking, pointer-based lookups, manual access verification, and audit logging to `access_history.txt`.

---

## 2. Summary of All Tasks Completed (Phases 1–7)

### Phase 1: Shared Data Types & Header Definitions (`include/vaultify.h`)
- Defined shared enums: `Role` (`ADMIN`, `MANAGER`, `EMPLOYEE`, `GUEST`), `Resource` (`PUBLIC_NOTICES`, `GENERAL_DOCS`, `EMPLOYEE_RECORDS`, `FINANCIAL_REPORTS`, `SYSTEM_SETTINGS`), `Decision` (`GRANTED`, `DENIED`), and `Severity` (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) with stable values to serve as array indices.
- Defined shared structs: `User`, `AccessRequest`, `Alert`, and `Rule`.
- Defined all project named constants (`NUM_ROLES`, `NUM_RESOURCES`, `LOCK_THRESHOLD`, risk points, max input lengths, etc.) to eliminate magic numbers.
- Added include guards (`#ifndef VAULTIFY_H`) and marked sections per member.

### Phase 2: Text and Enum Conversion Functions (`src/permissions.cpp`)
- Implemented `textToRole` and `textToResource` with case-insensitive normalization and strict validation rejecting unknown or malformed input.
- Implemented `roleToText` and `resourceToText` for reliable string serialization.

### Phase 3: Permission Matrix & Access Check (`src/permissions.cpp`)
- Implemented `checkAccess(matrix, role, resource, reason)` with strict index bounds validation (`0 <= rIdx < NUM_ROLES`, `0 <= cIdx < NUM_RESOURCES`) before reading the 2-D permission matrix.
- Guaranteed out-of-range roles or resources are safely denied without out-of-bounds array reads.
- Generated clear reason descriptions for every access decision.

### Phase 4: User Operations & Pointers (`src/users.cpp`)
- Implemented `getUserPointer(users, id)` performing safe linear search by user ID, returning `User*` or `nullptr`.
- Implemented `registerUser` (Option 2 handler) supporting positive integer IDs, non-empty usernames, valid role validation, and duplicate ID rejection.
- Implemented `changeUserRole` (Option 3 handler) updating user roles in-place via safe pointer dereferencing with "User not found" handling.

### Phase 5: Manual Access Check & Audit Logging (`src/users.cpp`)
- Implemented `handleCheckAccess` (Option 4 handler) querying user and resource, evaluating access via `checkAccess`, printing formatted access request results, updating `failedCount` on denial, and recording requests.
- Implemented `saveAccessHistory(filename, requests)` appending every decision (`GRANTED`/`DENIED`) to `data/access_history.txt` with robust file-stream error checking without crashing.

### Phase 6: GUI Integration & Python Backend Bridge (`backend.py` & `main.py`)
- Wired Member 2 functions into Python backend (`backend.py`) and Raylib GUI (`main.py`):
  - **User Registration (`Screen.USERS`):** Modal form with auto-generated unique `U###` IDs (`generate_next_user_id`), CSV-injection safety (`_is_safe_field`), and duplicate checks.
  - **Role Editing (`Screen.USERS`):** Modal edit panel enforcing Admin-only access, Admin self-role change protection, and lockout prevention (preventing demotion of the last remaining Admin).
  - **Manual Access Check (`Screen.CHECK_ACCESS`):** Interactive user and resource selector displaying visual success/denial cards with reasons and updating failed attempts.
  - **Access History (`Screen.ACCESS_HISTORY`):** Real-time audit log view filtering and displaying `access_history.txt` entries.

### Phase 7: Documentation & Verification
- Validated clean compilation of all C++ source files with `g++`.
- Verified test cases covering valid registrations, duplicate ID rejections, permission matrix lookups, out-of-range safety, pointer `nullptr` checks, and `access_history.txt` generation.

---

## 3. Course Requirements Mapping (Member 2 Scope)

| Req | Requirement | How Member 2 Satisfied It |
|---|---|---|
| **R2** | Header prototypes & reference parameters | All prototypes in `include/vaultify.h` under `MEMBER 2 PROTOTYPES`; conversion functions, checkAccess, and handlers use reference parameters |
| **R3** | 2-D array passed with sizes | `checkAccess` accepts permission matrix with `NUM_RESOURCES` bounds validation |
| **R5** | Safe file I/O | `saveAccessHistory` checks `is_open()`, handles missing files without crashing |
| **R6** | Vectors & safe pointers | Uses `std::vector<User>`, returns `User*` or `nullptr`, explicitly checks every pointer before dereferencing |
| **R7** | Structs & enums | Defined `Role`, `Resource`, `Decision`, `Severity`, `User`, `AccessRequest`, `Alert`, `Rule` |
| **R8** | Bounds checks & initialization | All local variables initialized; role/resource indexes and vector pointers strictly bounds-checked |
| **R9** | Doc comments & named constants | Purpose/Inputs/Result comments on every function; zero magic numbers |

---

## 4. Security Audit & Hardening Report

### 4.1 Compiler & Static Analysis
- **C++ Compilation:** Clean compilation across `src/users.cpp` and `src/permissions.cpp` with zero warnings or errors.
- **Python Security:** Confirmed input sanitization (`_is_safe_field` rejects commas, newlines, control characters, and over-length strings), RBAC enforcement (ADMIN-only edits), self-role protection, and last-Admin demotion prevention.

### 4.2 Security Controls Verified
1. **Index Bounds Protection (`checkAccess`):** Out-of-range role or resource enums are caught immediately and denied safely without out-of-bounds matrix access.
2. **Pointer Safety (`getUserPointer`):** Returns `nullptr` when a user ID is not found, and every caller checks for `nullptr` prior to dereferencing.
3. **Duplicate ID Rejection (`registerUser`):** Prevents duplicate user IDs and invalid roles from entering the system.
4. **Audit Trail Integrity (`saveAccessHistory`):** Appends audit logs securely to `data/access_history.txt` with graceful fallback on stream errors.

---

## 5. Verification Evidence
- **Test Case 1 (Registration):** Registering with new ID, valid name, and role succeeds; duplicate ID rejected.
- **Test Case 2 (Role Change):** Changing role of existing user updates successfully; unknown user ID prints "User not found" without crashing.
- **Test Case 3 (Access Check):** EMPLOYEE requesting FINANCIAL_REPORTS correctly yields DENIED with reason and increments failed count; ADMIN requesting SYSTEM_SETTINGS yields GRANTED.
- **Test Case 4 (Audit Log):** `access_history.txt` accurately records timestamps, usernames, resources, and decisions.
