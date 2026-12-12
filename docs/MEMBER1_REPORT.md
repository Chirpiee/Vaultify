# Vaultify — Member 1 Technical Report
**Course:** CS-111 Programming Fundamentals (Air University)  
**Project:** Vaultify — Access Control & Insider-Threat Detection System  
**Role:** Member 1 — Input Validation, CSV Parsing & File I/O (`include/vaultify.h`, `src/validation.cpp`, `src/files.cpp`)  
**Branch:** `Member1`  
**Student Name:** [Enter Your Full Name]  
**Roll Number:** [Enter Your Roll Number]  

---

## 1. Module Overview & Responsibilities
Member 1 is responsible for the foundational data-ingestion and input-sanitization layer of **Vaultify**. Every user record, permission mapping, access request, and detection rule enters the C++ engine through Member 1's functions. To guarantee stability and zero runtime crashes, all functions strictly follow procedural C++ standards (no classes, no raw pointers/dynamic allocation, no magic numbers, and full bounds checking).

### Deliverables Owned
* **`include/vaultify.h`:** Shared system constants (`MAX_USERS`, `MAX_PERMISSIONS`, `MAX_REQUESTS`, `MAX_RULES`, `MAX_CSV_FIELDS`, `MAX_LINE_LENGTH`), core enumerations (`Role`, `ResourceType`, `RequestStatus`, `Severity`), core data structures (`User`, `Permission`, `AccessRequest`, `DetectionRule`), and Member 1 function declarations.
* **`src/validation.cpp`:** String sanitization, safe bounds-checked numeric and text input readers, `HH:MM:SS` timestamp parsing, and delimiter-based CSV line splitting.
* **`src/files.cpp`:** Fault-tolerant CSV file loaders for users, permissions, access requests, and detection rules, plus atomic persistence of locked user accounts.

---

## 2. Implemented Functions & Technical Design

| Function | File | Purpose & Defensive Design |
| :--- | :--- | :--- |
| `trimSpaces` | `src/validation.cpp` | Strips leading and trailing spaces, tabs (`\t`), carriage returns (`\r`), and newlines (`\n`) to prevent Windows CRLF line-ending bugs. |
| `readInteger` | `src/validation.cpp` | Reads line-based integer input via `std::getline`, rejects empty strings, trailing characters, non-digits, overflow (`std::out_of_range`), and enforces `[minVal, maxVal]` bounds. |
| `readNonEmptyText` | `src/validation.cpp` | Loops until the user provides non-whitespace text within `maxLength` characters. |
| `parseTimeToSeconds` | `src/validation.cpp` | Validates strict `HH:MM:SS` format (`00–23` hours, `00–59` minutes, `00–59` seconds) and converts timestamps into seconds from midnight (`0–86399`) for anomaly window comparisons. |
| `splitLine` | `src/validation.cpp` | Splits a CSV line by a delimiter (`,`) into a fixed-size `std::string fields[]` array bounded by `maxFields`, trimming whitespace from every field. |
| `loadUsers` | `src/files.cpp` | Reads `data/users.txt` (`userId,username,role,isLocked,failedAttempts`), skips blank/malformed lines and out-of-range roles safely, and enforces `maxUsers`. |
| `loadPermissions` | `src/files.cpp` | Reads `data/permissions.txt` (`role,resource,canRead,canWrite,canDelete`), validates boolean flags (`0`/`1`), and enforces `maxPermissions`. |
| `loadRequests` | `src/files.cpp` | Reads `data/requests.txt` (`requestId,userId,resource,action,timestamp,status`), validates timestamps via `parseTimeToSeconds`, and enforces `maxRequests`. |
| `loadRules` | `src/files.cpp` | Reads `data/rules.txt` (`ruleId,ruleName,threshold,timeWindowSec,severity,enabled`), validates positive thresholds/windows, and enforces `maxRules`. |
| `saveLockedUsers` | `src/files.cpp` | Writes updated user records (`isLocked`, `failedAttempts`) back to disk after lockout events occur. |

---

## 3. Coding Standards & Constraints Compliance
* **Zero Magic Numbers:** All buffer sizes, field counts, time conversions (`SECONDS_PER_HOUR = 3600`, `SECONDS_PER_MINUTE = 60`), and column indices use named `const int` identifiers.
* **Strict Bounds Checking:** Every array write checks `count < maxCapacity` before insertion, preventing buffer overflows even if input files exceed system limits.
* **Graceful Error Recovery:** Malformed CSV rows, missing files, or invalid numeric fields log descriptive warnings to `std::cerr` and skip the corrupted record rather than terminating the program.
* **Clean Compilation:** Verified with `g++ -Wall -Wextra -c src/validation.cpp src/files.cpp` with **0 errors and 0 warnings**.

---

## 4. Verification & Test Cases

| Test ID | Target Function | Input / Scenario | Expected Output | Actual Output | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T1.1** | `trimSpaces` | `"  \t admin_01 \r\n "` | `"admin_01"` | `"admin_01"` | Pass |
| **T1.2** | `readInteger` | `"abc"`, `""`, `"-5"`, `"999999999999"` (range `1–10`) | Rejects invalid/overflow input and re-prompts | Rejected all invalid inputs cleanly | Pass |
| **T1.3** | `parseTimeToSeconds` | `"02:30:15"` vs `"25:00:00"` | `9015` vs `-1` | `9015` and `-1` | Pass |
| **T1.4** | `splitLine` | `"U01, alice , 1 , 0 , 2"` (`maxFields = 5`) | Returns `5`, trims all tokens | Returned `5` trimmed tokens | Pass |
| **T1.5** | `loadUsers` | `data/users.txt` + 1 malformed line (`"U99,bad_row"`) | Skips malformed row, loads valid users | Warning logged; valid users loaded | Pass |
| **T1.6** | `loadRequests` | `data/requests.txt` with invalid timestamp `"99:99:99"` | Skips corrupted request entry | Warning logged; valid requests loaded | Pass |
| **T1.7** | `saveLockedUsers` | User `U03` locked (`isLocked = true`, `failedAttempts = 3`) | Persists updated lock state to file | File updated accurately | Pass |

*(Attach terminal test output screenshots in `assets/` and link them here if required by your instructor.)*
