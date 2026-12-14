#include "../include/vaultify.h"
#include <iostream>
#include <fstream>
#include <sstream>
#include <climits>

// Helper: converts role text to Role enum
bool textToRoleHelper(const std::string& text, Role& roleOut) {
    if (text == "ADMIN") { roleOut = ADMIN; return true; }
    if (text == "MANAGER") { roleOut = MANAGER; return true; }
    if (text == "EMPLOYEE") { roleOut = EMPLOYEE; return true; }
    if (text == "GUEST") { roleOut = GUEST; return true; }
    return false;
}

// Helper: converts resource text to Resource enum
bool textToResourceHelper(const std::string& text, Resource& resOut) {
    if (text == "PUBLIC_NOTICES") { resOut = PUBLIC_NOTICES; return true; }
    if (text == "GENERAL_DOCS") { resOut = GENERAL_DOCS; return true; }
    if (text == "EMPLOYEE_RECORDS") { resOut = EMPLOYEE_RECORDS; return true; }
    if (text == "FINANCIAL_REPORTS") { resOut = FINANCIAL_REPORTS; return true; }
    if (text == "SYSTEM_SETTINGS") { resOut = SYSTEM_SETTINGS; return true; }
    return false;
}

// Helper: converts severity text to Severity enum
bool textToSeverityHelper(const std::string& text, Severity& sevOut) {
    if (text == "LOW") { sevOut = LOW; return true; }
    if (text == "MEDIUM") { sevOut = MEDIUM; return true; }
    if (text == "HIGH") { sevOut = HIGH; return true; }
    if (text == "CRITICAL") { sevOut = CRITICAL; return true; }
    return false;
}

// Purpose: Loads users from users.txt, skipping invalid or duplicate lines.
// Inputs: filename - file path; users - vector to fill.
// Result: Returns how many bad lines were skipped.
int loadUsers(const std::string& filename, std::vector<User>& users) {
    std::ifstream file(filename);
    if (!file.is_open()) {
        std::cout << "Cannot open " << filename << ". Skipping.\n";
        return 0;
    }

    int loaded = 0;
    int skipped = 0;
    int lineNum = 0;
    std::string line = "";

    while (std::getline(file, line)) {
        lineNum++;
        if (trimSpaces(line).empty()) {
            continue;
        }

        std::string fields[MAX_FIELDS];
        if (splitLine(line, fields, MAX_FIELDS) != 3) {
            std::cout << "Line " << lineNum << " skipped: wrong number of fields.\n";
            skipped++;
            continue;
        }

        int id = 0;
        std::string name = "";
        Role role = GUEST;

        if (!isValidInteger(fields[0], 1, INT_MAX, id) ||
            !isValidText(fields[1], MAX_NAME_LENGTH, name) ||
            !textToRoleHelper(fields[2], role)) {
            std::cout << "Line " << lineNum << " skipped: invalid user data.\n";
            skipped++;
            continue;
        }

        bool duplicate = false;
        for (int i = 0; i < (int)users.size(); i++) {
            if (users[i].id == id) {
                duplicate = true;
                break;
            }
        }
        if (duplicate) {
            std::cout << "Line " << lineNum << " skipped: duplicate ID.\n";
            skipped++;
            continue;
        }

        User u = { id, name, role, 0, 0 };
        users.push_back(u);
        loaded++;
    }

    std::cout << filename << ": " << loaded << " loaded, " << skipped << " skipped.\n";
    return skipped;
}

// Purpose: Sets permission matrix to 0 and loads allowed entries from permissions.txt.
// Inputs: filename - file path; matrix - 2D array; numRoles/numResources - sizes.
// Result: Returns how many bad lines were skipped.
int loadPermissions(const std::string& filename, int matrix[NUM_ROLES][NUM_RESOURCES], int numRoles, int numResources) {
    for (int r = 0; r < numRoles && r < NUM_ROLES; r++) {
        for (int c = 0; c < numResources && c < NUM_RESOURCES; c++) {
            matrix[r][c] = 0;
        }
    }

    std::ifstream file(filename);
    if (!file.is_open()) {
        std::cout << "Cannot open " << filename << ". Skipping.\n";
        return 0;
    }

    int loaded = 0;
    int skipped = 0;
    int lineNum = 0;
    std::string line = "";

    while (std::getline(file, line)) {
        lineNum++;
        if (trimSpaces(line).empty()) {
            continue;
        }

        std::string fields[MAX_FIELDS];
        if (splitLine(line, fields, MAX_FIELDS) != 3) {
            std::cout << "Line " << lineNum << " skipped: wrong number of fields.\n";
            skipped++;
            continue;
        }

        Role role = GUEST;
        Resource res = PUBLIC_NOTICES;
        int allow = 0;

        if (!textToRoleHelper(fields[0], role) ||
            !textToResourceHelper(fields[1], res) ||
            !isValidInteger(fields[2], 0, 1, allow)) {
            std::cout << "Line " << lineNum << " skipped: invalid permission data.\n";
            skipped++;
            continue;
        }

        if ((int)role < numRoles && (int)res < numResources) {
            matrix[role][res] = allow;
            loaded++;
        }
    }

    std::cout << filename << ": " << loaded << " loaded, " << skipped << " skipped.\n";
    return skipped;
}

// Purpose: Loads access requests from requests.txt (starts all as DENIED).
// Inputs: filename - file path; requests - vector to fill.
// Result: Returns how many bad lines were skipped.
int loadRequests(const std::string& filename, std::vector<AccessRequest>& requests) {
    std::ifstream file(filename);
    if (!file.is_open()) {
        std::cout << "Cannot open " << filename << ". Skipping.\n";
        return 0;
    }

    int loaded = 0;
    int skipped = 0;
    int lineNum = 0;
    std::string line = "";

    while (std::getline(file, line)) {
        lineNum++;
        if (trimSpaces(line).empty()) {
            continue;
        }

        std::string fields[MAX_FIELDS];
        if (splitLine(line, fields, MAX_FIELDS) != 3) {
            std::cout << "Line " << lineNum << " skipped: wrong number of fields.\n";
            skipped++;
            continue;
        }

        int timeSec = 0;
        int userId = 0;
        Resource res = PUBLIC_NOTICES;

        if (!parseTimeToSeconds(fields[0], timeSec) ||
            !isValidInteger(fields[1], 1, INT_MAX, userId) ||
            !textToResourceHelper(fields[2], res)) {
            std::cout << "Line " << lineNum << " skipped: invalid request data.\n";
            skipped++;
            continue;
        }

        AccessRequest req = { timeSec, userId, res, DENIED };
        requests.push_back(req);
        loaded++;
    }

    std::cout << filename << ": " << loaded << " loaded, " << skipped << " skipped.\n";
    return skipped;
}

// Purpose: Loads space-separated detection rules from rules.txt.
// Inputs: filename - file path; rules - vector to fill.
// Result: Returns how many bad lines were skipped.
int loadRules(const std::string& filename, std::vector<Rule>& rules) {
    std::ifstream file(filename);
    if (!file.is_open()) {
        std::cout << "Cannot open " << filename << ". Skipping.\n";
        return 0;
    }

    int loaded = 0;
    int skipped = 0;
    int lineNum = 0;
    std::string line = "";

    while (std::getline(file, line)) {
        lineNum++;
        std::string clean = trimSpaces(line);
        if (clean.empty()) {
            continue;
        }

        std::istringstream iss(clean);
        std::string name = "", n1Str = "", n2Str = "", sevStr = "", extra = "";

        if (!(iss >> name >> n1Str >> n2Str >> sevStr) || (iss >> extra)) {
            std::cout << "Line " << lineNum << " skipped: wrong number of fields.\n";
            skipped++;
            continue;
        }

        bool validName = (name == "REPEATED_DENIALS" || name == "PRIVILEGE_PROBING" || name == "OFF_HOURS");
        int n1 = 0;
        int n2 = 0;
        Severity sev = LOW;

        if (!validName ||
            !isValidInteger(n1Str, 0, INT_MAX, n1) ||
            !isValidInteger(n2Str, 0, INT_MAX, n2) ||
            !textToSeverityHelper(sevStr, sev)) {
            std::cout << "Line " << lineNum << " skipped: invalid rule data.\n";
            skipped++;
            continue;
        }

        bool duplicate = false;
        for (const Rule& rule : rules) {
            if (rule.name == name) duplicate = true;
        }
        if (duplicate || (name == "OFF_HOURS" && (n1 >= n2 || n2 > 24)) ||
            (name != "OFF_HOURS" && (n1 == 0 || n2 == 0)) ||
            (name == "PRIVILEGE_PROBING" && n1 > NUM_RESOURCES)) {
            std::cout << "Line " << lineNum << " skipped: invalid rule bounds or duplicate.\n";
            ++skipped;
            continue;
        }
        Rule r = { name, n1, n2, sev };
        rules.push_back(r);
        loaded++;
    }

    std::cout << filename << ": " << loaded << " loaded, " << skipped << " skipped.\n";
    return skipped;
}

// Purpose: Writes sorted locked user IDs to locked_users.txt, one ID per line.
// Inputs: filename - file path; lockedIds - list of IDs.
// Result: Returns true if saved, false if file failed to open.
bool saveLockedUsers(const std::string& filename, const std::vector<int>& lockedIds) {
    std::ofstream file(filename);
    if (!file.is_open()) {
        std::cout << "Cannot open " << filename << " for writing.\n";
        return false;
    }

    for (int i = 0; i < (int)lockedIds.size(); i++) {
        file << lockedIds[i] << '\n';
    }
    return true;
}
