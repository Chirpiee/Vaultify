# VAULTIFY: PROJECT RULES

Rules every member follows. If a rule must change, the group decides and this file is updated on `main`.

---

## 1. Academic Integrity

1. **Your own work.** Sharing code with another group counts as copying, and all concerned students receive zero.
2. **AI rule.** AI may be used to understand a concept or an error message. AI must not write project code. The viva checks that you can explain every line you submit, and code you cannot explain scores zero for that part.
3. **Declare AI use.** Write what you asked and for what purpose in `docs/ai_use.md`. This becomes the AI-use declaration in the report.
4. **Everyone explains their own code** in the individual viva. A part you cannot explain can lose its marks even if it works.

## 2. Allowed and Not Allowed

| Allowed | Not allowed |
|---------|-------------|
| C++ standard library | External libraries |
| `vector`, `string`, `fstream`, `iostream`, `iomanip`, `cstdlib` where needed | `system()`, sockets, networking functions |
| Fictional data in files | Real credentials, real personal data, real IP addresses |
| `rand()` and `srand()` with a fixed seed (if used) | Classes and objects |
| Your own search and sort | Library `sort`, `find`, `binary_search` |

Do not use the documentation IP ranges `192.0.2.x`, `198.51.100.x`, `203.0.113.x` or private ranges such as `10.x.x.x` in sample data. Vaultify has no IP addresses anyway.

## 3. Course Requirements Everyone Respects

| Req | Short rule |
|-----|------------|
| R1 | Every input validated; `getline`, never `cin >>` |
| R2 | Prototypes in `vaultify.h`; at least one reference parameter per module |
| R3 | Arrays passed together with their size |
| R4 | Own search and own sort only |
| R5 | Missing file and malformed lines never crash the program |
| R6 | Vector for unknown-size collections; pointers checked for `nullptr` |
| R7 | Records as structs, categories as enums |
| R8 | Check every array index and vector access; initialise every variable |
| R9 | Comment above every function; named constants instead of magic numbers |
| R10 | README and sample files included in the final zip |

## 4. Coding Style

1. `camelCase` for functions and variables, `UPPER_CASE` for constants and enum values, `PascalCase` for struct and enum type names.
2. One comment block above every function:
   - Purpose
   - Inputs
   - Result
3. No magic numbers. Use the named constants from `SHARED_AGREEMENTS.md`.
4. Meaningful names. No `x`, `tmp1` or `a2` except for a short loop counter.
5. Indent with 4 spaces (or one tab), consistently. Braces on every `if` and loop.
6. One job per function. If a function is longer than about 40 lines, split it.
7. No global variables. Pass data by reference or with sizes.
8. Every `new` has a matching `delete`. Prefer `vector` so you rarely need `new`.
9. Remove dead code and debugging prints before merging.

## 5. Git Rules

1. **Never work on `main` directly** for code. Work on your own branch (`Member1` to `Member4`).
2. **Pull before you start:** `git checkout MemberX` then `git pull origin main`.
3. **Commit small and often.** One logical change per commit.
4. **Commit message format:** a short prefix and a clear sentence, for example:
   - `R1: add readInteger with range check`
   - `fix: loadUsers crashes on empty file`
   - `docs: add file formats`
5. **Never push code that does not compile.** Check with `g++ src/*.cpp -o vaultify` first.
6. **Pull requests:** open a pull request into `main`. Write what changed and how you tested it.
7. **Review rotation:** Member 1 reviews Member 2, Member 2 reviews Member 3, Member 3 reviews Member 4, Member 4 reviews Member 1.
8. **Merging:** Member 4 merges approved pull requests.
9. **Do not delete** a member branch after merging.
10. **Header edits:** only inside your own marked section of `vaultify.h`. Pull the latest `main` first.
11. **Do not edit another member's file** without telling them first.

## 6. Review Checklist (reviewer uses this)

- [ ] Compiles with `g++ src/*.cpp -o vaultify`
- [ ] Every function has a comment (purpose, inputs, result)
- [ ] No magic numbers
- [ ] All variables initialised
- [ ] Every index and vector access checked
- [ ] Every pointer checked for `nullptr` before use
- [ ] Bad input and bad files handled
- [ ] Nothing from the "not allowed" list used
- [ ] Reviewer can understand the code without help

## 7. Testing Rules

1. Test your own module before opening a pull request.
2. Include invalid input in your tests: letters, empty, negative, huge, out of range.
3. Record each test as: input, expected, actual, screenshot. Give them to Member 1 for the test table.
4. At least 8 documented test cases are required for the report.

## 8. Communication Rules

1. One group chat. Decisions are written in `MEMORY.md`, not left in chat.
2. If you are blocked for more than a day, say so.
3. If you fall behind, tell the group early so work can be rebalanced.
4. Weekly meeting at a fixed time (write it in `MEMORY.md`).

## 9. Report Rules

The report needs: team and task division, problem and what the simulation does, high-level design, R1 to R9 mapping table, at least 8 test cases, at least 3 problems faced, limitations, half a page on the security concept learned, and the AI-use declaration.

Keep `docs/problems_log.md` updated as problems happen. Real bugs make the best "problems faced" entries.

## 10. Final Submission Rules

1. One zip with all `.cpp` files, the header, sample input files and README.
2. It must compile and run without changes in Visual Studio or GCC.
3. Test the zip on another computer before submitting.
4. Report PDF and zip are submitted on GCR in Week 15.
