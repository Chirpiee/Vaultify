# Vaultify — Access Control & Permission Management Simulator

Vaultify is a Role-Based Access Control (RBAC) and security monitoring simulator built with a **C++ standard-library backend** and a **Python Raylib GUI frontend**. It loads users and role-by-resource permissions, evaluates access decisions, detects suspicious activity, scores user risk, tracks locked accounts, performs hand-written search and sort operations, and exports structured security reports.

---

See [the verification report](docs/VERIFICATION.md), [file formats](docs/file_formats.md) and [demo answer key](docs/expected_results.md). Close any older running instance before launching this version. Use fictional data only.

## 1. Folder Structure

```text
Vaultify/
├── include/
│   └── vaultify.h          Shared constants, enums, structs, and function prototypes
├── src/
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
├── backend.py              Python backend adapter (loads vaultify_engine.dll via ctypes)
└── README.md               Build, run, and usage guide
```

---

## 2. Building the C++ Backend

### Option A: Build the C++ DLL for the Raylib GUI (GCC / MinGW-w64)

From the repository root:

```powershell
g++ -std=c++17 -Wall -Wextra -Werror -pedantic -shared -static -o vaultify_engine.dll src/*.cpp
```

This creates `vaultify_engine.dll` with static C/C++ runtime linkage (no external MinGW runtime DLLs required), which `backend.py` automatically loads via Python's built-in `ctypes`.

The current entry point is the Python GUI. There is no standalone C++ executable entry point in this workspace. Older vaultify_backend.dll and vaultify_gui.dll builds do not provide the current analysis interface. Rebuild vaultify_engine.dll after changing the bridge or when copying source to another computer.

## 3. Running the Raylib GUI Frontend

1. Create a Python virtual environment and install dependencies from `requirements.txt`:
   ```powershell
   python -m venv venv
   .\venv\Scripts\pip.exe install -r requirements.txt
   ```
2. Build `vaultify_engine.dll` using the `g++` command in Section 2 (Option A).
3. Launch the GUI:
   ```powershell
   .\venv\Scripts\python.exe main.py
   ```

---

## 4. Walkthrough

The window can be resized or maximized. The dashboard expands to fill the available width and height while text and characters scale proportionally. The sign-in and introduction screens retain their centered proportions.

A single background worker handles local operations such as sign-in, saves, batch runs and report generation. The window displays pending feedback immediately and animated placeholders while waiting. Sidebar navigation stays available. Account edits show a pending row until the save finishes. The backend confirms login and access results before the interface shows a grant. Empty lists display the four existing sprites in motion.


- Sign in using a fictional account and its matching role. Administrators can register a user with a password or set a replacement through Edit User.
- Check Access supports searching by name or ID, scrolling and paging. Admins and managers can simulate checks for others. Employees and guests can check their own account.
- Access History shows saved checks newest first. Click All to restore a cleared view. Three labeled examples appear automatically when the log is empty.
- **Data Files** lets you select a file to preview rows. Passwords stay hidden. **File issues** lists skipped lines. Admins can reload inputs after saving or discarding matrix edits. A failed reload keeps the current data. A successful reload keeps the last batch as a snapshot until you run another one.
- **Process Requests** previews requests.txt before the first run. **Run Demo** processes the bundled 25 requests against fictional accounts U001?U008. **Run User File** processes rows whose IDs match the Users screen. For example, a line of `09:15:00,U004,PublicLobby` tests U004. The button is disabled when no IDs match. **Replay History** retests saved checks using today's registered roles and saved permissions. It does not change the original decisions. All three options simulate permission checks independently of existing locks. Choose **View Report** to open the last successful run.
- **Heatmap** switches between interactive checks and the latest batch. The five standard resource names correspond to the GUI aliases in [file formats](docs/file_formats.md).
- **Alerts** shows live detections and locks. **Users / Check Lock by ID** searches the sorted locked list. A score of 10 locks sign-in and manual resource access. Three failed logins also lock an account. **Reset Attempts** clears failed login and denial counters. **Review & Reset Risk** requires a second click and resets active risk for all accounts while preserving history. Neither action clears the other type of lock.
- **Reports** exports interactive history and six report sections. **Run Demo Batch** remains a shortcut to process the demo.

## 5. Regression tests

Run from the project root after building the DLL.

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests use temporary accounts and files. The event loop test substitutes drawing and input devices.
