@'
# Vaultify — Member 1 Technical Report
**Course:** CS-111 Programming Fundamentals (Air University)  
**Project:** Vaultify — Access Control & Insider-Threat Detection System  
**Role:** Member 1 — Input Validation, CSV Parsing & File I/O (`include/vaultify.h`, `src/validation.cpp`, `src/files.cpp`)  
**Branch:** `Member1`  

---

## 1. Module Overview & Responsibilities
Member 1 is responsible for the foundational data-ingestion and input-sanitization layer of **Vaultify**. Every user record, role-permission matrix entry, access request, and detection rule enters the C++ engine through Member 1's functions. All functions strictly adhere to procedural C++ standards (no classes, no raw pointers/dynamic allocation, no magic numbers, and full bounds checking).

### Deliverables Owned
* **`include/vaultify.h`:** Shared system constants (`NUM_ROLES`, `NUM_RESOURCES`, `SECONDS_PER_HOUR`, `SECONDS_PER_DAY`, `MAX_NAME_LENGTH`, `MAX_INPUT_LENGTH`, `MAX_FIELDS`, `LOCK_THRESHOLD`), core enumerations (`Role`, `Resource`, `Decision`, `Severity`), core data structures (`User`, `AccessRequest`, `Alert`, `Rule`), and Member 1 function declarations.
* **`src/validation.cpp`:** Whitespace sanitization, non-interactive and interactive bounds-checked integer/text validation, `HH:MM:SS` timestamp parsing, and delimiter-based CSV line splitting.
* **`src/files.cpp`:** Fault-tolerant CSV file loaders for users, role-resource permission matrices, access requests, and detection rules, plus persistence of locked user IDs.

---

## 2. Implemented Functions & Technical Design

| Function | File | Purpose & Defensive Design |
| :--- | :--- | :--- |
| `trimSpaces` | `src/validation.cpp` | Strips leading and trailing spaces, tabs (`\t`), carriage returns (`\r`), and newlines (`\n`) to prevent Windows CRLF line-ending issues. |
| `isValidInteger` | `src/validation.cpp` | Validates that a string represents a pure integer within `[minVal, maxVal]` without trailing characters or overflow, outputting to `result`. |
| `isValidText` | `src/validation.cpp` | Trims whitespace and verifies non-empty text within `maxLen` characters, outputting to `result`. |
| `readInteger` | `src/validation.cpp` | Prompts the user via `std::getline` and loops using `isValidInteger` until valid bounded numeric input is entered. |
| `readNonEmptyText` | `src/validation.cpp` | Prompts the user via `std::getline` and loops using `isValidText` until valid non-empty text within `maxLen` is entered. |
| `parseTimeToSeconds` | `src/validation.cpp` | Validates strict `HH:MM:SS` format (`00–23` hours, `00–59` minutes, `00–59` seconds) and outputs seconds from midnight (`0–86399`) via `secondsOut`. |
| `splitLine` | `src/validation.cpp` | Splits a CSV line into a fixed-size `std::string fields[]` array bounded by `maxFields` (`MAX_FIELDS = 6`), trimming whitespace from every token. |
| `loadUsers` | `src/files.cpp` | Reads `data/users.txt` into `std::vector<User>`, validating IDs, roles (`ADMIN`, `MANAGER`, `EMPLOYEE`, `GUEST`), and counters while skipping malformed rows. |
| `loadPermissions` | `src/files.cpp` | Populates the `int matrix[NUM_ROLES][NUM_RESOURCES]` access-control matrix from `data/permissions.txt` with bounds checks on role and resource indices. |
| `loadRequests` | `src/files.cpp` | Reads `data/requests.txt` into `std::vector<AccessRequest>`, converting `HH:MM:SS` timestamps via `parseTimeToSeconds` and validating `Resource` and `Decision` values. |
| `loadRules` | `src/files.cpp` | Reads `data/rules.txt` into `std::vector<Rule>`, validating rule parameters (`firstNumber`, `secondNumber`) and `Severity` levels. |
| `saveLockedUsers` | `src/files.cpp` | Writes locked user IDs (`const std::vector<int>& lockedIds`) cleanly to disk when users reach `LOCK_THRESHOLD`. |

---

## 3. Coding Standards & Constraints Compliance
* **Zero Magic Numbers:** All array dimensions, time conversions (`SECONDS_PER_HOUR = 3600`, `SECONDS_PER_DAY = 86400`), menu ranges (`MIN_MENU_CHOICE`, `MAX_MENU_CHOICE`), and risk thresholds (`LOCK_THRESHOLD = 10`) use named `const int` constants.
* **Strict Bounds Checking:** `splitLine` enforces `maxFields`, `loadPermissions` checks `0 <= role < NUM_ROLES` and `0 <= resource < NUM_RESOURCES`, and text inputs enforce `MAX_NAME_LENGTH` / `MAX_INPUT_LENGTH`.
* **Graceful Error Recovery:** Missing files or malformed CSV rows log clear diagnostics and skip invalid entries without crashing the program.
* **Clean Compilation:** Verified with `g++ -Wall -Wextra -c src/validation.cpp src/files.cpp` with **0 errors and 0 warnings**.

---

## 4. Verification & Test Cases

| Test ID | Target Function | Input / Scenario | Expected Output | Actual Output | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T1.1** | `trimSpaces` | `"  \t admin_01 \r\n "` | `"admin_01"` | `"admin_01"` | Pass |
| **T1.2** | `isValidInteger` | `"7"`, `"abc"`, `"25"`, `""` (range `1–11`) | `true` (`7`) for `"7"`; `false` for invalid/out-of-range | Matched expected boolean & value | Pass |
| **T1.3** | `isValidText` | `"  Alice  "` vs `"   "` (`MAX_NAME_LENGTH = 30`) | `true` (`"Alice"`) vs `false` | Matched expected boolean & trimmed text | Pass |
| **T1.4** | `parseTimeToSeconds` | `"02:30:15"` vs `"25:00:00"` | `true` (`secondsOut = 9015`) vs `false` | Returned `9015` and rejected `"25:00:00"` | Pass |
| **T1.5** | `splitLine` | `"101, alice , ADMIN , 0 , 5"` (`MAX_FIELDS = 6`) | Returns `5` with trimmed fields | Returned `5` trimmed tokens | Pass |
| **T1.6** | `loadUsers` / `loadPermissions` / `loadRequests` / `loadRules` | Schema-mismatched `users.txt`/`permissions.txt` & missing `requests.txt`/`rules.txt` | Logs diagnostics, skips invalid/missing files safely without crashing | Handled all edge cases cleanly | Pass |
| **T1.7** | `saveLockedUsers` | `lockedIds = {102, 105}` | Persists locked user IDs to output file | Returned `true`; file written accurately | Pass |
'@ | Set-Content -Path "C:\Vaultify\docs\MEMBER1_REPORT.md" -Encoding UTF8

code docs\MEMBER1_REPORT.md