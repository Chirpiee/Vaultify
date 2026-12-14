#include "../include/vaultify.h"

#include <cstddef>
#include <string>
#include <vector>

#ifdef _WIN32
#define VAULTIFY_API __declspec(dllexport)
#else
#define VAULTIFY_API
#endif

namespace {

const int MAX_BRIDGE_ITEMS = 10000;
const int BRIDGE_ERROR = -1;
const std::size_t MAX_BRIDGE_PATH_LENGTH = 260;

// Purpose: Safely copy a null-terminated C string up to a maximum byte limit.
// Inputs: raw (const char*), maxLen (std::size_t upper bound).
// Result: Bounded std::string (empty if raw is nullptr).
std::string boundedString(const char* raw, std::size_t maxLen) {
    if (raw == nullptr) {
        return std::string("");
    }
    std::size_t len = 0;
    while (len < maxLen && raw[len] != '\0') {
        ++len;
    }
    return std::string(raw, len);
}

struct CUser {
    int id;
    const char* name;
    int role;
    int failedCount;
    int riskScore;
};

struct CAlert {
    const char* ruleName;
    int userId;
    int severity;
    int time;
    const char* reason;
};

// Purpose: Safely convert an integer severity value into a valid Severity enum.
// Inputs: rawSeverity (int).
// Result: Valid Severity enum value (defaults to LOW if out of range).
Severity sanitizeSeverity(int rawSeverity) {
    if (rawSeverity >= static_cast<int>(LOW) && rawSeverity <= static_cast<int>(CRITICAL)) {
        return static_cast<Severity>(rawSeverity);
    }
    return LOW;
}

// Purpose: Safely convert an integer role value into a valid Role enum.
// Inputs: rawRole (int).
// Result: Valid Role enum value (defaults to GUEST if out of range).
Role sanitizeRole(int rawRole) {
    if (rawRole >= static_cast<int>(ADMIN) && rawRole <= static_cast<int>(GUEST)) {
        return static_cast<Role>(rawRole);
    }
    return GUEST;
}

// Purpose: Convert a C array of CUser structs into a validated std::vector<User>.
// Inputs: cUsers (pointer to CUser array), count (int number of elements), outUsers (reference to vector).
// Result: True if conversion succeeded, false if pointer/count is invalid.
bool convertUsers(const CUser* cUsers, int count, std::vector<User>& outUsers) {
    if (count < 0 || count > MAX_BRIDGE_ITEMS) {
        return false;
    }
    if (count > 0 && cUsers == nullptr) {
        return false;
    }

    outUsers.clear();
    outUsers.reserve(static_cast<std::size_t>(count));

    for (int i = 0; i < count; ++i) {
        User u;
        u.id = cUsers[i].id;
        u.name = boundedString(cUsers[i].name, static_cast<std::size_t>(MAX_INPUT_LENGTH));
        u.role = sanitizeRole(cUsers[i].role);
        u.failedCount = (cUsers[i].failedCount >= 0) ? cUsers[i].failedCount : 0;
        u.riskScore = (cUsers[i].riskScore >= 0) ? cUsers[i].riskScore : 0;
        outUsers.push_back(u);
    }
    return true;
}

}  // namespace

extern "C" {

// Purpose: C-ABI wrapper calling Member 4's linearSearchUserById.
// Inputs: cUsers (CUser array), count (int), targetId (int).
// Result: Matching index, or -1 if not found or invalid input.
VAULTIFY_API int vaultify_linear_search_user_by_id(const CUser* cUsers, int count, int targetId) {
    try {
        std::vector<User> users;
        if (!convertUsers(cUsers, count, users)) {
            return BRIDGE_ERROR;
        }
        return linearSearchUserById(users, targetId);
    } catch (...) {
        return BRIDGE_ERROR;
    }
}

// Purpose: C-ABI wrapper calling Member 4's linearSearchUsersByName.
// Inputs: cUsers, count, targetName, outIndices (buffer), outCapacity (buffer size).
// Result: Number of written matching indices, or -1 on invalid input/error.
VAULTIFY_API int vaultify_linear_search_users_by_name(
    const CUser* cUsers,
    int count,
    const char* targetName,
    int* outIndices,
    int outCapacity
) {
    try {
        if (targetName == nullptr || outIndices == nullptr || outCapacity < 0) {
            return BRIDGE_ERROR;
        }
        std::vector<User> users;
        if (!convertUsers(cUsers, count, users)) {
            return BRIDGE_ERROR;
        }

        std::string safeQuery = boundedString(targetName, static_cast<std::size_t>(MAX_INPUT_LENGTH) + 1);
        std::vector<int> matches = linearSearchUsersByName(users, safeQuery);
        int written = 0;
        for (std::size_t i = 0; i < matches.size() && written < outCapacity; ++i) {
            outIndices[written] = matches[i];
            ++written;
        }
        return written;
    } catch (...) {
        return BRIDGE_ERROR;
    }
}

// Purpose: C-ABI wrapper calling Member 4's binarySearchLockedId.
// Inputs: lockedIds (sorted ascending int array), count (int), targetId (int).
// Result: Matching index, or -1 if not found or invalid input.
VAULTIFY_API int vaultify_binary_search_locked_id(const int* lockedIds, int count, int targetId) {
    try {
        if (count < 0 || count > MAX_BRIDGE_ITEMS) {
            return BRIDGE_ERROR;
        }
        if (count > 0 && lockedIds == nullptr) {
            return BRIDGE_ERROR;
        }

        std::vector<int> ids;
        ids.reserve(static_cast<std::size_t>(count));
        for (int i = 0; i < count; ++i) {
            ids.push_back(lockedIds[i]);
        }
        return binarySearchLockedId(ids, targetId);
    } catch (...) {
        return BRIDGE_ERROR;
    }
}

// Purpose: C-ABI wrapper calling Member 4's sortUsers and returning sorted original indices.
// Inputs: cUsers, count, sortKey (1=ID, 2=ROLE, 3=FAILED, 4=RISK), outOrder, outCapacity.
// Result: Number of sorted indices written (equals count), or -1 on error.
VAULTIFY_API int vaultify_sort_users_order(
    const CUser* cUsers,
    int count,
    int sortKey,
    int* outOrder,
    int outCapacity
) {
    try {
        if (count < 0 || count > MAX_BRIDGE_ITEMS || outCapacity < count) {
            return BRIDGE_ERROR;
        }
        if (count > 0 && (cUsers == nullptr || outOrder == nullptr)) {
            return BRIDGE_ERROR;
        }

        std::vector<User> users;
        if (!convertUsers(cUsers, count, users)) {
            return BRIDGE_ERROR;
        }

        // Preserve original index mapping before in-place sort via Member 4's sortUsers.
        std::vector<User> originalUsers = users;
        UserSortKey key = SORT_BY_ID;
        if (sortKey >= static_cast<int>(SORT_BY_ID) && sortKey <= static_cast<int>(SORT_BY_RISK_SCORE)) {
            key = static_cast<UserSortKey>(sortKey);
        }

        sortUsers(users, key);

        std::vector<bool> used(static_cast<std::size_t>(count), false);
        for (int i = 0; i < count; ++i) {
            int matchedIndex = BRIDGE_ERROR;
            for (int j = 0; j < count; ++j) {
                std::size_t idx = static_cast<std::size_t>(j);
                if (!used[idx] &&
                    originalUsers[idx].id == users[static_cast<std::size_t>(i)].id &&
                    originalUsers[idx].name == users[static_cast<std::size_t>(i)].name) {
                    used[idx] = true;
                    matchedIndex = j;
                    break;
                }
            }
            if (matchedIndex == BRIDGE_ERROR) {
                return BRIDGE_ERROR;
            }
            outOrder[i] = matchedIndex;
        }

        return count;
    } catch (...) {
        return BRIDGE_ERROR;
    }
}

// Purpose: C-ABI wrapper calling Member 4's sortAlerts and returning sorted original indices.
// Inputs: cAlerts, count, outOrder, outCapacity.
// Result: Number of sorted indices written (equals count), or -1 on error.
VAULTIFY_API int vaultify_sort_alerts_order(
    const CAlert* cAlerts,
    int count,
    int* outOrder,
    int outCapacity
) {
    try {
        if (count < 0 || count > MAX_BRIDGE_ITEMS || outCapacity < count) {
            return BRIDGE_ERROR;
        }
        if (count > 0 && (cAlerts == nullptr || outOrder == nullptr)) {
            return BRIDGE_ERROR;
        }

        std::vector<Alert> alerts;
        alerts.reserve(static_cast<std::size_t>(count));
        for (int i = 0; i < count; ++i) {
            Alert a;
            a.ruleName = boundedString(cAlerts[i].ruleName, static_cast<std::size_t>(MAX_INPUT_LENGTH));
            a.userId = cAlerts[i].userId;
            a.severity = sanitizeSeverity(cAlerts[i].severity);
            a.time = (cAlerts[i].time >= 0 && cAlerts[i].time < SECONDS_PER_DAY) ? cAlerts[i].time : 0;
            a.reason = boundedString(cAlerts[i].reason, static_cast<std::size_t>(MAX_INPUT_LENGTH));
            alerts.push_back(a);
        }

        std::vector<Alert> originalAlerts = alerts;
        sortAlerts(alerts);

        std::vector<bool> used(static_cast<std::size_t>(count), false);
        for (int i = 0; i < count; ++i) {
            int matchedIndex = BRIDGE_ERROR;
            for (int j = 0; j < count; ++j) {
                std::size_t idx = static_cast<std::size_t>(j);
                const Alert& target = alerts[static_cast<std::size_t>(i)];
                if (!used[idx] &&
                    originalAlerts[idx].userId == target.userId &&
                    originalAlerts[idx].severity == target.severity &&
                    originalAlerts[idx].time == target.time &&
                    originalAlerts[idx].ruleName == target.ruleName) {
                    used[idx] = true;
                    matchedIndex = j;
                    break;
                }
            }
            if (matchedIndex == BRIDGE_ERROR) {
                return BRIDGE_ERROR;
            }
            outOrder[i] = matchedIndex;
        }

        return count;
    } catch (...) {
        return BRIDGE_ERROR;
    }
}

// Purpose: C-ABI wrapper calling Member 4's writeSecurityReport.
// Inputs: cUsers, userCount, lockedIds, lockedCount, heatmapFlat, numRows, numCols, filename.
// Result: 1 if report written successfully, 0 on failure, -1 on invalid input.
VAULTIFY_API int vaultify_write_security_report(
    const CUser* cUsers,
    int userCount,
    const int* lockedIds,
    int lockedCount,
    const int* heatmapFlat,
    int numRows,
    int numCols,
    const char* filename
) {
    try {
        if (filename == nullptr || lockedCount < 0 || lockedCount > MAX_BRIDGE_ITEMS) {
            return BRIDGE_ERROR;
        }
        if (lockedCount > 0 && lockedIds == nullptr) {
            return BRIDGE_ERROR;
        }

        std::vector<User> users;
        if (!convertUsers(cUsers, userCount, users)) {
            return BRIDGE_ERROR;
        }

        std::vector<int> locked;
        locked.reserve(static_cast<std::size_t>(lockedCount));
        for (int i = 0; i < lockedCount; ++i) {
            locked.push_back(lockedIds[i]);
        }

        int heatmap[NUM_RESOURCES][NUM_TIME_BLOCKS] = {};
        if (heatmapFlat != nullptr &&
            numRows > 0 && numCols > 0 &&
            numRows <= MAX_BRIDGE_ITEMS && numCols <= MAX_BRIDGE_ITEMS) {
            int safeRows = (numRows < NUM_RESOURCES) ? numRows : NUM_RESOURCES;
            int safeCols = (numCols < NUM_TIME_BLOCKS) ? numCols : NUM_TIME_BLOCKS;
            for (int r = 0; r < safeRows; ++r) {
                for (int c = 0; c < safeCols; ++c) {
                    std::size_t flatIndex =
                        static_cast<std::size_t>(r) * static_cast<std::size_t>(numCols) +
                        static_cast<std::size_t>(c);
                    heatmap[r][c] = heatmapFlat[flatIndex];
                }
            }
        }

        std::vector<AccessRequest> emptyRequests;
        std::vector<Alert> emptyAlerts;
        std::string safeFilename = boundedString(filename, MAX_BRIDGE_PATH_LENGTH + 1);
        bool ok = writeSecurityReport(
            users,
            emptyRequests,
            emptyAlerts,
            locked,
            heatmap,
            NUM_RESOURCES,
            NUM_TIME_BLOCKS,
            safeFilename
        );
        return ok ? 1 : 0;
    } catch (...) {
        return BRIDGE_ERROR;
    }
}

// Purpose: C-ABI wrapper calling Member 2's checkAccess function.
// Inputs: matrixFlat (int array of NUM_ROLES x NUM_RESOURCES), roleVal (int), resourceVal (int), outReason (char* buffer), reasonCapacity (int).
// Result: 1 if GRANTED, 0 if DENIED, -1 on error.
VAULTIFY_API int vaultify_check_access(
    const int* matrixFlat,
    int roleVal,
    int resourceVal,
    char* outReason,
    int reasonCapacity
) {
    try {
        if (matrixFlat == nullptr || outReason == nullptr || reasonCapacity <= 0) {
            return -1;
        }
        if (roleVal < 0 || roleVal >= NUM_ROLES) {
            return BRIDGE_ERROR;
        }
        Role role = sanitizeRole(roleVal);
        if (resourceVal < 0 || resourceVal >= NUM_RESOURCES) {
            if (outReason && reasonCapacity > 0) {
                snprintf(outReason, static_cast<std::size_t>(reasonCapacity), "Invalid resource index");
            }
            return 0; // DENIED
        }
        Resource resource = static_cast<Resource>(resourceVal);

        int matrix[NUM_ROLES][NUM_RESOURCES] = {};
        for (int r = 0; r < NUM_ROLES; ++r) {
            for (int c = 0; c < NUM_RESOURCES; ++c) {
                matrix[r][c] = matrixFlat[r * NUM_RESOURCES + c];
            }
        }

        std::string reason;
        Decision dec = checkAccess(matrix, role, resource, reason);

        if (outReason && reasonCapacity > 0) {
            std::string safeReason = reason.substr(0, static_cast<std::size_t>(reasonCapacity - 1));
            snprintf(outReason, static_cast<std::size_t>(reasonCapacity), "%s", safeReason.c_str());
        }

        return (dec == GRANTED) ? 1 : 0;
    } catch (...) {
        return -1;
    }
}

// Purpose: C-ABI wrapper calling Member 2's textToRole.
// Inputs: text (const char*), outRole (int*).
// Result: 1 if valid and converted, 0 otherwise.
VAULTIFY_API int vaultify_text_to_role(const char* text, int* outRole) {
    try {
        if (text == nullptr || outRole == nullptr) {
            return 0;
        }
        Role r;
        if (textToRole(std::string(text), r)) {
            *outRole = static_cast<int>(r);
            return 1;
        }
        return 0;
    } catch (...) {
        return 0;
    }
}

// Purpose: C-ABI wrapper calling Member 2's roleToText.
// Inputs: roleVal (int), outBuffer (char*), capacity (int).
// Result: 1 on success, 0 on error.
VAULTIFY_API int vaultify_role_to_text(int roleVal, char* outBuffer, int capacity) {
    try {
        if (outBuffer == nullptr || capacity <= 0) {
            return 0;
        }
        Role r = sanitizeRole(roleVal);
        std::string s = roleToText(r);
        snprintf(outBuffer, static_cast<std::size_t>(capacity), "%s", s.c_str());
        return 1;
    } catch (...) {
        return 0;
    }
}

// Purpose: C-ABI wrapper calling Member 2's textToResource.
// Inputs: text (const char*), outResource (int*).
// Result: 1 if valid and converted, 0 otherwise.
VAULTIFY_API int vaultify_text_to_resource(const char* text, int* outResource) {
    try {
        if (text == nullptr || outResource == nullptr) {
            return 0;
        }
        Resource res;
        if (textToResource(std::string(text), res)) {
            *outResource = static_cast<int>(res);
            return 1;
        }
        return 0;
    } catch (...) {
        return 0;
    }
}

// Purpose: C-ABI wrapper calling Member 2's resourceToText.
// Inputs: resourceVal (int), outBuffer (char*), capacity (int).
// Result: 1 on success, 0 on error.
VAULTIFY_API int vaultify_resource_to_text(int resourceVal, char* outBuffer, int capacity) {
    try {
        if (outBuffer == nullptr || capacity <= 0) {
            return 0;
        }
        if (resourceVal < 0 || resourceVal >= NUM_RESOURCES) {
            snprintf(outBuffer, static_cast<std::size_t>(capacity), "UNKNOWN");
            return 0;
        }
        Resource res = static_cast<Resource>(resourceVal);
        std::string s = resourceToText(res);
        snprintf(outBuffer, static_cast<std::size_t>(capacity), "%s", s.c_str());
        return 1;
    } catch (...) {
        return 0;
    }
}

// The GUI passes validated rows in file order. A non-null matrix means a batch
// to evaluate. Saved history always retains its original decisions.
VAULTIFY_API int vaultify_analyze(
    CUser* input, int count, int* rows, int rowCount, const int* matrix,
    const int* parameters, int start, int* result, int capacity, const char* report,
    const int* loginLocks
) {
    try {
        if (!parameters || !result || start < 0 || start > rowCount ||
            rowCount < 0 || rowCount > MAX_BRIDGE_ITEMS || (rowCount && !rows) ||
            count < 0 || count > MAX_BRIDGE_ITEMS || capacity < 30 + 12 * count)
            return BRIDGE_ERROR;
        std::vector<User> users;
        if (!convertUsers(input, count, users)) return BRIDGE_ERROR;
        std::vector<AccessRequest> requests;
        for (int i = 0; i < rowCount; ++i) {
            const int* row = rows + 4 * i;
            if (row[0] < 0 || row[1] <= 0 || row[2] < 0 || row[2] >= NUM_RESOURCES ||
                (row[3] != GRANTED && row[3] != DENIED)) return BRIDGE_ERROR;
            requests.push_back({row[0], row[1], static_cast<Resource>(row[2]), static_cast<Decision>(row[3])});
        }
        if (matrix) {
            int cells[NUM_ROLES][NUM_RESOURCES] = {};
            for (int r = 0; r < NUM_ROLES; ++r)
                for (int c = 0; c < NUM_RESOURCES; ++c)
                    cells[r][c] = matrix[r * NUM_RESOURCES + c];
            if (processRequests(requests, users, cells)) return BRIDGE_ERROR;
            for (int i = 0; i < rowCount; ++i) rows[4 * i + 3] = requests[i].decision;
        }
        const char* names[] = {"REPEATED_DENIALS", "PRIVILEGE_PROBING", "OFF_HOURS"};
        std::vector<Rule> rules;
        for (int i = 0; i < 3; ++i) {
            const int* rule = parameters + 3 * i;
            if (rule[2] < LOW || rule[2] > CRITICAL || rule[0] < 0 || rule[1] <= 0 ||
                (i < 2 && !rule[0]) || (i == 1 && rule[0] > NUM_RESOURCES) ||
                (i == 2 && (rule[0] >= rule[1] || rule[1] > 24))) return BRIDGE_ERROR;
            rules.push_back({names[i], rule[0], rule[1], static_cast<Severity>(rule[2])});
        }
        std::vector<AccessRequest> active(requests.begin() + start, requests.end());
        std::vector<Alert> alerts;
        runDetection(active, rules, alerts);
        sortAlerts(alerts);
        calculateRiskScores(alerts, users);
        for (int i = 0; i < count; ++i) {
            input[i].riskScore = users[i].riskScore;
            input[i].failedCount = users[i].failedCount;
        }
        int heatmap[NUM_RESOURCES][NUM_TIME_BLOCKS] = {};
        buildHeatmap(requests, heatmap, NUM_RESOURCES, NUM_TIME_BLOCKS);
        int index = 0;
        for (const auto& row : heatmap)
            for (int cell : row) result[index++] = cell;
        // Each alert occupies four integers after the 30 heatmap cells.
        for (Alert& alert : alerts) {
            if (index + 4 > capacity) return BRIDGE_ERROR;
            result[index++] = alert.userId;
            result[index++] = alert.time;
            result[index++] = alert.severity;
            result[index++] = alert.ruleName == names[0] ? 0 : (alert.ruleName == names[1] ? 1 : 2);
            alert.time %= SECONDS_PER_DAY;
        }
        if (report) {
            std::vector<int> locked;
            // Include independent sign-in locks without changing reported risk scores.
            std::vector<User> lockCandidates = users;
            for (int i = 0; loginLocks && i < count; ++i) {
                if (loginLocks[i]) lockCandidates[i].riskScore = LOCK_THRESHOLD;
            }
            buildLockedList(lockCandidates, locked);
            if (!writeSecurityReport(users, requests, alerts, locked, heatmap,
                                     NUM_RESOURCES, NUM_TIME_BLOCKS, report)) return BRIDGE_ERROR;
        }
        return static_cast<int>(alerts.size());
    } catch (...) {
        return BRIDGE_ERROR;
    }
}

}  // extern "C"
