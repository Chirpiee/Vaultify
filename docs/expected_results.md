# Demo answer key

This answer key documents the fixture added during the review. The supplied C++ detection code predates this fixture.

Run **Reports → Run Demo Batch**. Expect 8 users, 25 requests, 16 grants, 9 denials, 4 alerts and one risk lock. The 120-second and 300-second windows include both endpoints. The off-hours interval includes midnight and excludes 06:00.

| Severity | Time | User | Rule | Explanation |
|---|---|---|---|---|
| HIGH | 08:02:00 | U004 | REPEATED_DENIALS | Denials at 08:00, 08:01 and 08:02 fall within 120 seconds. |
| HIGH | 08:02:00 | U004 | PRIVILEGE_PROBING | Those same requests cover three different resources. The fourth denial adds no duplicate alert. |
| HIGH | 09:01:00 | U003 | REPEATED_DENIALS | Three denials on one resource within one minute. |
| MEDIUM | 01:00:00 | U001 | OFF_HOURS | The system settings request counts even though permission was granted. |

User U004 scores 10 and is the only locked user (stored as numeric ID 4 in the engine?s locked file). User U003 scores 5 and user U001 scores 3. Users U002, U005, U006, U007 and U008 score zero. User U005 stops at two denials. User U002's financial request at 06:00 falls outside the interval.

| Resource | Denied | 00–03 | 04–07 | 08–11 | 12–15 | 16–19 | 20–23 |
|---|---:|---:|---:|---:|---:|---:|---:|
| PUBLIC_NOTICES | 0 | 1 | 0 | 0 | 2 | 1 | 1 |
| GENERAL_DOCS | 1 | 0 | 1 | 1 | 1 | 1 | 0 |
| EMPLOYEE_RECORDS | 3 | 0 | 0 | 4 | 0 | 1 | 0 |
| FINANCIAL_REPORTS | 3 | 0 | 1 | 3 | 0 | 1 | 1 |
| SYSTEM_SETTINGS | 2 | 1 | 0 | 2 | 1 | 0 | 1 |
