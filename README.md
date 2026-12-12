# Vaultify — Access Control & Permission Management Simulator

Vaultify is a Role-Based Access Control (RBAC) and security monitoring simulator built with a **C++ standard-library backend** and a **Python Raylib GUI frontend**. It loads users and role-by-resource permissions, evaluates access decisions, detects suspicious activity, scores user risk, tracks locked accounts, performs hand-written search and sort operations, and exports structured security reports.

---

## 1. Folder Structure

```text
Vaultify/
├── include/
│   └── vaultify.h          Shared constants, enums, structs, and function prototypes
├── src/
│   ├── main.cpp            Console entry point / integration shell (Member 4)
│   ├── validation.cpp      Input validation and line parsing (Member 1)
│   ├── files.cpp           File loaders and locked-user writer (Member 1)
│   ├── users.cpp           User registration, role change, access check (Member 2)
│   ├── permissions.cpp     Permission matrix, conversions, history (Member 2)
│   ├── detection.cpp       Request processing and detection rules (Member 3)
│   ├── analysis.cpp        Risk scoring, locking, heatmap calculation (Member 3)
│   ├── search_sort.cpp     Hand-written linear/binary search & insertion sort (Member 4)
│   ├── reports.cpp         Aligned display tables & security report writer (Member 4)
│   └── gui_bridge.cpp      C-ABI DLL bridge connecting C++ backend to Python GUI (Member 4)
├── data/                   Fictional sample data files (users.txt, permissions.txt, etc.)
├── assets/                 GUI sprites and images
├── docs/                   PRD, architecture, design, shared agreements, member specs
├── main.py                 Raylib GUI frontend
├── backend.py              Python backend adapter (loads vaultify_backend.dll via ctypes)
└── README.md               Build, run, and usage guide
```

---

## 2. Building the C++ Backend

### Option A: Build the C++ DLL for the Raylib GUI (GCC / MinGW-w64)

From the repository root:

```powershell
g++ -std=c++17 -Wall -Wextra -Werror -pedantic -shared -static -o vaultify_backend.dll src/search_sort.cpp src/reports.cpp src/gui_bridge.cpp
```

This creates `vaultify_backend.dll` with static C/C++ runtime linkage (no external MinGW runtime DLLs required), which `backend.py` automatically loads via Python's built-in `ctypes`.

### Option B: Compile Standalone C++ Console Modules

- **GCC (from repository root):**
  ```powershell
  g++ -std=c++17 -Wall -Wextra src/*.cpp -o vaultify
  ```
  *(Exclude `src/gui_bridge.cpp` if compiling a standalone console executable without DLL exports.)*

- **Visual Studio (MSVC):**
  1. Create an **Empty C++ Console Project**.
  2. Add the `.cpp` files from `src/` (excluding `gui_bridge.cpp`) and `include/vaultify.h`.
  3. All `.cpp` files use `#include "../include/vaultify.h"`, so no extra include-path flags are required.
  4. Build (`Ctrl+Shift+B`) and run (`Ctrl+F5`) from the repository root so relative `data/` paths resolve cleanly.

---

## 3. Running the Raylib GUI Frontend

1. Create a Python virtual environment and install dependencies from `requirements.txt`:
   ```powershell
   python -m venv venv
   .\venv\Scripts\pip.exe install -r requirements.txt
   ```
2. Build `vaultify_backend.dll` using the `g++` command in Section 2 (Option A).
3. Launch the GUI:
   ```powershell
   .\venv\Scripts\python.exe main.py
   ```

---

## 4. File Formats (Fictional Data Only)

### C++ Backend Formats (`docs/SHARED_AGREEMENTS.md`)
- `data/users.txt` — `id,name,role` (e.g., `101,Ahmed,EMPLOYEE`)
- `data/permissions.txt` — `role,resource,0_or_1` (e.g., `MANAGER,FINANCIAL_REPORTS,1`)
- `data/requests.txt` — `HH:MM:SS,userId,resource` (e.g., `09:15:20,101,FINANCIAL_REPORTS`)
- `data/rules.txt` — `RULE_NAME param1 param2 SEVERITY` (e.g., `REPEATED_DENIALS 3 120 HIGH`)

### Outputs
- `security_report.txt` — 6-section report: Summary counts, Users table, Sorted alerts, Risk table, Locked users, and 2-D Access Heatmap.
- `access_history.txt` — Logged access decisions.
- `locked_users.txt` — Sorted IDs of locked users.

---

## 5. Features & Module Guide

| Feature / Menu Option | Description | Owner |
|---|---|---|
| 1. Load Data | Load users, permissions, requests, and rules with malformed-line skipping | Member 1 / Member 4 |
| 2. Register User | Add a new user with validated unique ID and role | Member 2 |
| 3. Change User Role | Update a user's RBAC role | Member 2 |
| 4. Check Access | Evaluate permission matrix and log decision | Member 2 |
| 5. Process & Detect | Run `REPEATED_DENIALS`, `PRIVILEGE_PROBING`, and `OFF_HOURS` rules | Member 3 |
| 6. Risk & Locked Users | Calculate risk scores and maintain sorted locked-ID list | Member 3 |
| 7. Search | Hand-written linear search (by ID / name) and binary search (locked IDs) | Member 4 |
| 8. Sort Users & Alerts | Hand-written insertion sort by ID, role, failed count, risk score, and alert severity/time | Member 4 |
| 9. Access Heatmap | 5 resources × 6 four-hour time blocks (`00-03` to `20-23`) | Member 3 / Member 4 |
| 10. Export Security Report | Write full 6-section `security_report.txt` with safe error handling | Member 4 |
| 11. Exit | Clean shutdown | Member 4 |
