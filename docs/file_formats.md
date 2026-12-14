# Vaultify data formats

All paths are relative to the project data directory. The GUI and C++ batch loaders use separate account files. Use fictional values only.

| File | Contents |
|---|---|
| users.txt | ID, username, stored password, role, denial counter, login failure counter. Legacy five-field rows default to zero login failures. Legacy counters may include old login failures. |
| permissions.txt | Resource name followed by four bits in ADMIN, MANAGER, EMPLOYEE, GUEST order |
| access_history.txt | Date and time, username, resource, GRANTED or DENIED, user ID. Fields use a vertical bar. Old four-field rows infer the ID from the current name. |
| rules.txt | Rule name, first parameter, second parameter, severity, separated by spaces |
| demo/users.txt | U-prefixed ID (for example U001), fictional name, role |
| demo/permissions.txt | Role, standard resource, bit |
| requests.txt | HH:MM:SS, numeric or U-prefixed ID, standard resource or GUI alias. Use one account set per file |
| bad_requests.txt | Invalid examples for loader tests, excluded from the normal demo |
| security_report.txt | Generated report on saved interactive checks with a history appendix |
| demo_report.txt and demo/locked_users.txt | Batch report and sorted risk-locked IDs |

The password field for new or updated records uses PBKDF2-HMAC-SHA256 with 600,000 iterations, a random 16-byte salt and a 32-byte output. The three fields are separated by dollar signs. The legacy Caesar representation remains readable until a successful login or password replacement. Older app versions cannot read the new user format. Keep a single running instance.

| GUI resource | Batch/report resource |
|---|---|
| PublicLobby | PUBLIC_NOTICES |
| LabProjects | GENERAL_DOCS |
| HRRecords | EMPLOYEE_RECORDS |
| FinanceVault | FINANCIAL_REPORTS |
| ServerRoom | SYSTEM_SETTINGS |

The matrix uses the GUI file's own column order for manual decisions. Reporting uses the mapping above for heatmap rows and sensitive-resource classification. Unknown resources or unresolved historical user IDs prevent a complete live report. New history entries preserve the original ID through username changes.


## Analysis outputs

- The current GUI reads all four inputs at startup and when an admin reloads Data Files. It reads each batch as one simulated day in file order. The batch does not inherit live login locks or risk scores. It evaluates permissions first and computes risk on the resulting decisions.
- Interactive locks are listed in locked_users.txt as sorted numeric IDs. The review marker in risk_review.txt records the count and digest of reviewed history. Alerts and scores start after that prefix. The heatmap and history appendix cover the full log.
- A demo run replaces demo/access_history.txt, demo/locked_users.txt and demo_report.txt. A Run User File batch replaces batch_history.txt, batch_locked_users.txt and batch_report.txt. Both logs include the time, user ID, resource and decision. Neither appends batch rows to interactive access_history.txt.

- Replay History uses the saved date and time and the registered user's current role. It replaces replay_history.txt, replay_locked_users.txt and replay_report.txt. A replay is a permission simulation. It starts with no prior locks and calculates risk on its own results.
- The last successful batch stays in the current window after reloading files. Rerun it to reflect new inputs. A restart clears the in-memory preview. Saved output files remain on disk.
