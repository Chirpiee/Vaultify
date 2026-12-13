# Vaultify Project – Member 3 Report

**Project:** Vaultify – C++ Security and Access Control System  
**Role:** Member 3 – Request Processing, Detection Rules, and Risk Analysis

## 1. Introduction

As Member 3, I was responsible for implementing the request-processing, security-detection, and risk-analysis functionalities of the Vaultify project. My work focused on processing access requests, identifying suspicious activities, generating security alerts, calculating user risk scores, and preparing security-related data for further use by the project.

## 2. Tasks Completed

### 2.1 Request Processing
- Implemented `processRequests()` to process access requests.
- Updated user failure counts based on denied requests.
- Handled requests associated with unknown users.

### 2.2 Detection Rules

Implemented the following functions:

- `countDeniedPerResource()` – Counts denied requests for each resource.
- `detectRepeatedDenials()` – Detects repeated access denials within a configured time window.
- `detectPrivilegeProbing()` – Detects suspicious attempts involving different resources.
- `detectOffHours()` – Detects sensitive resource access during off-hours.
- `addAlert()` – Adds an alert while avoiding duplicate alerts for the same user and rule.
- `runDetection()` – Executes detection rules and generates alerts.

### 2.3 Risk Analysis

- `calculateRiskScores()` – Calculates user risk scores based on alert severity.
- `buildLockedList()` – Builds a list of locked user IDs in ascending order.
- `buildHeatmap()` – Calculates request counts by resource and time block.

## 3. Files Modified

| File | Contribution |
|---|---|
| `src/detection.cpp` | Implemented the 10 Member 3 functions. |
| `include/vaultify.h` | Added the 10 corresponding Member 3 function prototypes. |

## 4. Testing and Verification

- Compiled `src/detection.cpp` using:

  `g++ -std=c++17 -Wall -Wextra -pedantic -Iinclude -c src/detection.cpp -o detection.o`

- Compilation completed without errors or warnings.
- Used `git diff --check` to check changes for whitespace errors before committing.

**Testing note:** The compilation command checked the Member 3 source file as an individual translation unit. Full-project integration and runtime testing were not established by this compilation alone.

## 5. GitHub Contribution

The Member 3 contributions were pushed to GitHub and merged into the `main` branch through two pull requests:

1. Implemented Member 3 detection and risk-analysis functionality in `src/detection.cpp`.
2. Added the 10 Member 3 function prototypes to the shared header `include/vaultify.h`.

## 6. Conclusion

I completed the assigned Member 3 responsibilities by implementing the request-processing, detection, and risk-analysis functions and adding their corresponding declarations to the shared header. Both contributions were submitted through GitHub pull requests and successfully merged into the project's `main` branch.
