#include "../include/vaultify.h"

#include <cstddef>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>

namespace {

const int SECONDS_PER_MINUTE = 60;
const int COL_WIDTH_ID = 8;
const int COL_WIDTH_NAME = 18;
const int COL_WIDTH_ROLE = 12;
const int COL_WIDTH_COUNT = 8;
const int COL_WIDTH_STATUS = 10;
const int COL_WIDTH_SEVERITY = 10;
const int COL_WIDTH_TIME = 10;
const int COL_WIDTH_RULE = 20;
const int COL_WIDTH_RESOURCE = 20;
const int COL_WIDTH_BLOCK = 7;
const int SEPARATOR_WIDTH = 74;
const std::size_t MAX_REPORT_PATH_LENGTH = 260;

const char* const TIME_BLOCK_LABELS[NUM_TIME_BLOCKS] = {
    "00-03", "04-07", "08-11", "12-15", "16-19", "20-23"
};

// Purpose: Convert a Role enum value into a display string safely.
// Inputs: role (Role enum).
// Result: String label for the role, or "UNKNOWN" if out of range.
std::string roleLabel(Role role) {
    switch (role) {
        case ADMIN:
            return "ADMIN";
        case MANAGER:
            return "MANAGER";
        case EMPLOYEE:
            return "EMPLOYEE";
        case GUEST:
            return "GUEST";
        default:
            return "UNKNOWN";
    }
}

// Purpose: Convert a Resource enum value into a display string safely.
// Inputs: resource (Resource enum).
// Result: String label for the resource, or "UNKNOWN" if out of range.
std::string resourceLabel(Resource resource) {
    switch (resource) {
        case PUBLIC_NOTICES:
            return "PUBLIC_NOTICES";
        case GENERAL_DOCS:
            return "GENERAL_DOCS";
        case EMPLOYEE_RECORDS:
            return "EMPLOYEE_RECORDS";
        case FINANCIAL_REPORTS:
            return "FINANCIAL_REPORTS";
        case SYSTEM_SETTINGS:
            return "SYSTEM_SETTINGS";
        default:
            return "UNKNOWN";
    }
}

// Purpose: Convert a Severity enum value into a display string safely.
// Inputs: severity (Severity enum).
// Result: String label for the severity, or "UNKNOWN" if out of range.
std::string severityLabel(Severity severity) {
    switch (severity) {
        case LOW:
            return "LOW";
        case MEDIUM:
            return "MEDIUM";
        case HIGH:
            return "HIGH";
        case CRITICAL:
            return "CRITICAL";
        default:
            return "UNKNOWN";
    }
}

// Purpose: Format seconds since midnight as HH:MM:SS with bounds validation.
// Inputs: totalSeconds (int seconds since midnight).
// Result: "HH:MM:SS" string, or "INVALID" if out of [0, SECONDS_PER_DAY).
std::string formatTimeSeconds(int totalSeconds) {
    if (totalSeconds < 0 || totalSeconds >= SECONDS_PER_DAY) {
        return "INVALID";
    }

    int hours = totalSeconds / SECONDS_PER_HOUR;
    int minutes = (totalSeconds % SECONDS_PER_HOUR) / SECONDS_PER_MINUTE;
    int seconds = totalSeconds % SECONDS_PER_MINUTE;

    std::ostringstream oss;
    oss << std::setfill('0') << std::setw(2) << hours << ":"
        << std::setw(2) << minutes << ":"
        << std::setw(2) << seconds;
    return oss.str();
}

// Purpose: Print a horizontal divider line of a given character and width.
// Inputs: out (output stream), ch (fill char), width (int length).
// Result: Writes the divider line followed by a newline.
void writeDivider(std::ostream& out, char ch, int width) {
    for (int i = 0; i < width; ++i) {
        out << ch;
    }
    out << '\n';
}

// Purpose: Write the aligned users table to any output stream.
// Inputs: out (output stream), users (const vector of User), lockedIds (const sorted vector of int).
// Result: Outputs the formatted users table or an empty-list message.
void writeUsersTable(std::ostream& out, const std::vector<User>& users, const std::vector<int>& lockedIds) {
    if (users.empty()) {
        out << "No users available.\n";
        return;
    }

    out << std::left
        << std::setw(COL_WIDTH_ID) << "ID"
        << std::setw(COL_WIDTH_NAME) << "NAME"
        << std::setw(COL_WIDTH_ROLE) << "ROLE"
        << std::setw(COL_WIDTH_COUNT) << "FAILED"
        << std::setw(COL_WIDTH_COUNT) << "RISK"
        << std::setw(COL_WIDTH_STATUS) << "STATUS" << '\n';
    writeDivider(out, '-', SEPARATOR_WIDTH);

    for (std::size_t i = 0; i < users.size(); ++i) {
        bool isLocked = (binarySearchLockedId(lockedIds, users[i].id) != -1);
        out << std::left
            << std::setw(COL_WIDTH_ID) << users[i].id
            << std::setw(COL_WIDTH_NAME) << users[i].name
            << std::setw(COL_WIDTH_ROLE) << roleLabel(users[i].role)
            << std::setw(COL_WIDTH_COUNT) << users[i].failedCount
            << std::setw(COL_WIDTH_COUNT) << users[i].riskScore
            << std::setw(COL_WIDTH_STATUS) << (isLocked ? "LOCKED" : "ACTIVE") << '\n';
    }
}

// Purpose: Write the sorted alerts table to any output stream.
// Inputs: out (output stream), alerts (const vector of Alert).
// Result: Outputs sorted alerts (severity desc, time asc) or an empty-list message.
void writeAlertsTable(std::ostream& out, const std::vector<Alert>& alerts) {
    if (alerts.empty()) {
        out << "No alerts recorded.\n";
        return;
    }

    std::vector<Alert> sortedAlerts = alerts;
    sortAlerts(sortedAlerts);

    out << std::left
        << std::setw(COL_WIDTH_SEVERITY) << "SEVERITY"
        << std::setw(COL_WIDTH_TIME) << "TIME"
        << std::setw(COL_WIDTH_RULE) << "RULE"
        << std::setw(COL_WIDTH_ID) << "USER_ID"
        << "REASON" << '\n';
    writeDivider(out, '-', SEPARATOR_WIDTH);

    for (std::size_t i = 0; i < sortedAlerts.size(); ++i) {
        out << std::left
            << std::setw(COL_WIDTH_SEVERITY) << severityLabel(sortedAlerts[i].severity)
            << std::setw(COL_WIDTH_TIME) << formatTimeSeconds(sortedAlerts[i].time)
            << std::setw(COL_WIDTH_RULE) << sortedAlerts[i].ruleName
            << std::setw(COL_WIDTH_ID) << sortedAlerts[i].userId
            << sortedAlerts[i].reason << '\n';
    }
}

// Purpose: Write the bounds-checked 2-D heatmap table to any output stream.
// Inputs: out (output stream), heatmap (2-D int array), numRows (int), numCols (int).
// Result: Outputs aligned resource-by-time-block counts safely.
void writeHeatmapTable(std::ostream& out, const int heatmap[][NUM_TIME_BLOCKS], int numRows, int numCols) {
    if (numRows <= 0 || numCols <= 0) {
        out << "Heatmap data is empty.\n";
        return;
    }

    int safeRows = (numRows < NUM_RESOURCES) ? numRows : NUM_RESOURCES;
    int safeCols = (numCols < NUM_TIME_BLOCKS) ? numCols : NUM_TIME_BLOCKS;

    out << std::left << std::setw(COL_WIDTH_RESOURCE) << "RESOURCE";
    for (int col = 0; col < safeCols; ++col) {
        out << std::right << std::setw(COL_WIDTH_BLOCK) << TIME_BLOCK_LABELS[col];
    }
    out << '\n';
    writeDivider(out, '-', COL_WIDTH_RESOURCE + safeCols * COL_WIDTH_BLOCK);

    for (int row = 0; row < safeRows; ++row) {
        out << std::left << std::setw(COL_WIDTH_RESOURCE)
            << resourceLabel(static_cast<Resource>(row));
        for (int col = 0; col < safeCols; ++col) {
            out << std::right << std::setw(COL_WIDTH_BLOCK) << heatmap[row][col];
        }
        out << '\n';
    }
}

// Purpose: Write the risk ranking table (sorted by risk score descending) to an output stream.
// Inputs: out (output stream), users (const vector of User), lockedIds (const sorted vector of int).
// Result: Outputs users ranked by risk score.
void writeRiskTable(std::ostream& out, const std::vector<User>& users, const std::vector<int>& lockedIds) {
    if (users.empty()) {
        out << "No users available for risk ranking.\n";
        return;
    }

    std::vector<User> rankedUsers = users;
    sortUsers(rankedUsers, SORT_BY_RISK_SCORE);

    out << std::left
        << std::setw(COL_WIDTH_ID) << "ID"
        << std::setw(COL_WIDTH_NAME) << "NAME"
        << std::setw(COL_WIDTH_COUNT) << "RISK"
        << std::setw(COL_WIDTH_STATUS) << "STATUS" << '\n';
    writeDivider(out, '-', SEPARATOR_WIDTH);

    for (std::size_t i = 0; i < rankedUsers.size(); ++i) {
        bool isLocked = (binarySearchLockedId(lockedIds, rankedUsers[i].id) != -1);
        out << std::left
            << std::setw(COL_WIDTH_ID) << rankedUsers[i].id
            << std::setw(COL_WIDTH_NAME) << rankedUsers[i].name
            << std::setw(COL_WIDTH_COUNT) << rankedUsers[i].riskScore
            << std::setw(COL_WIDTH_STATUS) << (isLocked ? "LOCKED" : "ACTIVE") << '\n';
    }
}

// Purpose: Validate that a report output filename is non-empty, within path length limits,
//          free of path traversal sequences (".."), and free of control characters.
// Inputs: filename (const string path).
// Result: True if filename passes safety checks, false otherwise.
bool isSafeReportFilename(const std::string& filename) {
    if (filename.empty() || filename.size() > MAX_REPORT_PATH_LENGTH) {
        return false;
    }
    if (filename.find("..") != std::string::npos) {
        return false;
    }
    for (std::size_t i = 0; i < filename.size(); ++i) {
        unsigned char ch = static_cast<unsigned char>(filename[i]);
        if (ch < 32 || ch == 127) {
            return false;
        }
    }
    return true;
}

}  // namespace

// Purpose: Display all users in an aligned table including locked status.
// Inputs: users (const vector of User), lockedIds (const sorted vector of int).
// Result: Prints the formatted users table to standard output.
void displayUsers(const std::vector<User>& users, const std::vector<int>& lockedIds) {
    writeUsersTable(std::cout, users, lockedIds);
}

// Purpose: Display alerts with severity, HH:MM:SS time, rule name, user ID, and reason.
// Inputs: alerts (const vector of Alert).
// Result: Prints the sorted alerts table to standard output.
void displayAlerts(const std::vector<Alert>& alerts) {
    writeAlertsTable(std::cout, alerts);
}

// Purpose: Display the 2-D access heatmap table with bounds checks.
// Inputs: heatmap (2-D int array), numRows (int), numCols (int).
// Result: Prints the aligned resource-by-time-block heatmap to standard output.
void displayHeatmap(const int heatmap[][NUM_TIME_BLOCKS], int numRows, int numCols) {
    writeHeatmapTable(std::cout, heatmap, numRows, numCols);
}

// Purpose: Write the full security report (summary, users, alerts, risk, locked users, heatmap) to a file.
// Inputs: users, requests, alerts, lockedIds, heatmap, numRows, numCols, filename.
// Result: Returns true if the report file was written successfully, false on error.
bool writeSecurityReport(
    const std::vector<User>& users,
    const std::vector<AccessRequest>& requests,
    const std::vector<Alert>& alerts,
    const std::vector<int>& lockedIds,
    const int heatmap[][NUM_TIME_BLOCKS],
    int numRows,
    int numCols,
    const std::string& filename
) {
    if (!isSafeReportFilename(filename)) {
        std::cerr << "Error: Invalid report filename.\n";
        return false;
    }

    std::ofstream outFile(filename.c_str());
    if (!outFile.is_open()) {
        std::cerr << "Error: Cannot open report file '" << filename << "' for writing.\n";
        return false;
    }

    writeDivider(outFile, '=', SEPARATOR_WIDTH);
    outFile << "VAULTIFY SECURITY REPORT\n";
    writeDivider(outFile, '=', SEPARATOR_WIDTH);

    outFile << "\n[1. SUMMARY]\n";
    outFile << "Total Users:        " << users.size() << '\n';
    outFile << "Total Requests:     " << requests.size() << '\n';
    outFile << "Total Alerts:       " << alerts.size() << '\n';
    outFile << "Total Locked Users: " << lockedIds.size() << '\n';

    outFile << "\n[2. USERS]\n";
    writeUsersTable(outFile, users, lockedIds);

    outFile << "\n[3. ALERTS]\n";
    writeAlertsTable(outFile, alerts);

    outFile << "\n[4. RISK TABLE]\n";
    writeRiskTable(outFile, users, lockedIds);

    outFile << "\n[5. LOCKED USERS]\n";
    if (lockedIds.empty()) {
        outFile << "None\n";
    } else {
        for (std::size_t i = 0; i < lockedIds.size(); ++i) {
            int idx = linearSearchUserById(users, lockedIds[i]);
            if (idx != -1) {
                outFile << "- ID " << lockedIds[i] << " (" << users[static_cast<std::size_t>(idx)].name << ")\n";
            } else {
                outFile << "- ID " << lockedIds[i] << " (Unknown user)\n";
            }
        }
    }

    outFile << "\n[6. ACCESS HEATMAP]\n";
    writeHeatmapTable(outFile, heatmap, numRows, numCols);

    outFile.flush();
    bool writeOk = !outFile.fail();
    outFile.close();
    return writeOk;
}
