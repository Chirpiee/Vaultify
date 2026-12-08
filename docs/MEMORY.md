# VAULTIFY: PROJECT MEMORY

The team's shared memory: who we are, what we decided, where we are, and what is still open. **Update this file at the end of every meeting.** Decisions written only in chat get forgotten.

---

## 1. Team

| Member | Name | Reg. no. | GitHub | Branch | Role |
|--------|------|----------|--------|--------|------|
| Member 1 | _fill in_ | _fill in_ | _fill in_ | `Member1` | Input and Files |
| Member 2 | _fill in_ | _fill in_ | _fill in_ | `Member2` | Users and Permissions |
| Member 3 | _fill in_ | _fill in_ | _fill in_ | `Member3` | Detection and Analysis |
| Member 4 | _fill in_ | _fill in_ | _fill in_ | `Member4` | Menu, Search, Sort and Report |

**Instructor:** Iram Fatima Hashmi
**Repository:** Vaultify (GitHub, owner Chirpiee)
**Meeting time:** _fill in_
**Group chat:** _fill in_

## 2. Project in One Paragraph

Vaultify is a console C++ simulation of access control. It loads users, a role by resource permission matrix, access requests and detection rules from files. It decides each request, detects suspicious behaviour (repeated denials, privilege probing, off-hours access), scores user risk, locks risky users, and exports a security report. It uses made-up data only.

## 3. Decision Log

| # | Date | Decision | Why |
|---|------|----------|-----|
| D1 | 2026-12-02 | Project idea is Option 1, Access Control, named **Vaultify** | Most natural fit for the course concepts; manageable to finish and explain |
| D2 | 2026-12-02 | Second-choice idea for the proposal is the Network Traffic Analyzer | Brief asks for a first and a second choice |
| D3 | 2026-12-02 | Added log-style detection, risk scoring and locking on top of basic Option 1 | Marking is relative; the plain version is the easiest idea |
| D4 | 2026-12-02 | Four members, 10 functions each (40 total) | Equal load; far above the R2 minimum of 8 |
| D5 | 2026-12-02 | Five resources, including PUBLIC_NOTICES | So GUEST and EMPLOYEE have different permissions |
| D6 | 2026-12-02 | Three detection rules; DENIED_THEN_GRANTED dropped | Keeps the load manageable for first-semester students |
| D7 | 2026-12-02 | Member 2 delivers header types first; Member 4 delivers menu skeleton first | Others depend on them |
| D8 | 2026-12-02 | Review rotation 1→2→3→4→1; Member 4 merges | Everyone reads another module before the viva |
| D9 | 2026-12-02 | All shared formats, constants and the permission table live in `SHARED_AGREEMENTS.md` | One source of truth |
| D10 | 2026-12-02 | No classes, no `system()`, no sockets, no external libraries, no AI-written code | Course rules |

Add new decisions below with the next number.

## 4. Status Board

| Item | Status |
|------|--------|
| GitHub repository created | Done |
| Folder skeleton on `main` (`data`, `docs`, `include`, `src`) | Done |
| Four member branches (`Member1` to `Member4`) | Done |
| Requirements documents uploaded to `docs` | Done |
| Missing source placeholder files created | Done (confirm all 9 `.cpp` files are in `src`) |
| Member branches synced with `main` | Done (confirm no "behind main" message) |
| Group meeting to agree `SHARED_AGREEMENTS.md` | Not done |
| Header types (Member 2) | Not started |
| Menu skeleton (Member 4) | Not started |
| `readInteger` (Member 1) | Not started |
| Sample data and expected results (Member 3) | Not started |
| Proposal submitted | _fill in_ |

Change the status words as work moves: Not started, In progress, In review, Done.

## 5. Changes From Earlier Plans

| Earlier plan | Now | Reason |
|--------------|-----|--------|
| 4 resources | 5 resources (added PUBLIC_NOTICES) | Distinguish GUEST from EMPLOYEE |
| 4 detection rules | 3 rules | Reduce load |
| About 15 functions per member | 10 per member | Easier to finish and explain |
| `docs/notes.txt` placeholder | Replace with real documents | Cleanup |
| Stray 6th branch | Investigate and delete if unused | Cleanup |

## 6. Open Questions

| # | Question | Owner | Answer |
|---|----------|-------|--------|
| Q1 | Does the instructor allow a group of 4 (the brief says 3)? | Group | _fill in_ |
| Q2 | Has any other group already chosen Access Control? | Group | _fill in_ |
| Q3 | Final permission table: agreed? | All | _fill in_ |
| Q4 | Working-hours window for OFF_HOURS (default 0 to 6)? | Member 3 | _fill in_ |
| Q5 | Is name search case-sensitive? | Member 4 | _fill in_ |
| Q6 | Final zip structure: nested folders or flat? | Member 4 | _fill in_ |

## 7. Glossary

| Term | Meaning |
|------|---------|
| RBAC | Role-based access control: permissions belong to roles, users get roles |
| Least privilege | A user gets only the access they need |
| Privilege probing | Trying many resources to find one that is not protected |
| Off-hours access | Access at times when it is unusual for the organisation |
| Risk score | Number summarising how suspicious a user's behaviour is |
| Locked user | User whose risk score reached the threshold |
| Stub | A placeholder function that only prints "not implemented yet" |
| Reference parameter | A function parameter that changes the caller's variable |

## 8. Meeting Notes Template

Copy this block for every meeting.

```
### Meeting: YYYY-MM-DD
Present:
Decisions (add to the Decision Log):
Done since last meeting:
Next tasks (who, what, by when):
Blockers:
```

## 9. Problems Faced (feeds the report)

Keep short entries here, or in `docs/problems_log.md`. At least 3 are needed for the report.

| # | Problem | Who | How we fixed it |
|---|---------|-----|-----------------|
| P1 | _fill in as it happens_ | | |

## 10. AI Use Log (feeds the declaration)

| Date | Member | What was asked | Purpose (concept or error explanation only) |
|------|--------|----------------|----------------------------------------------|
| | | | |
