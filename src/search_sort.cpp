#include "../include/vaultify.h"

#include <cstddef>
#include <limits>

namespace {

const int NOT_FOUND_INDEX = -1;

// Purpose: Convert a single ASCII uppercase letter to lowercase safely.
// Inputs: ch (char to convert).
// Result: Lowercase ASCII char if ch is 'A'..'Z', otherwise ch unchanged.
char toLowerAscii(char ch) {
    if (ch >= 'A' && ch <= 'Z') {
        return static_cast<char>(ch - 'A' + 'a');
    }
    return ch;
}

// Purpose: Trim leading and trailing ASCII whitespace from a string.
// Inputs: text (const string to trim).
// Result: Trimmed copy of text (empty string if all whitespace).
std::string trimWhitespace(const std::string& text) {
    std::size_t start = 0;
    std::size_t end = text.size();

    while (start < end && (text[start] == ' ' || text[start] == '\t' ||
                           text[start] == '\r' || text[start] == '\n')) {
        ++start;
    }
    while (end > start && (text[end - 1] == ' ' || text[end - 1] == '\t' ||
                           text[end - 1] == '\r' || text[end - 1] == '\n')) {
        --end;
    }

    return text.substr(start, end - start);
}

// Purpose: Compare two strings for case-insensitive ASCII equality.
// Inputs: left (const string), right (const string).
// Result: True if both strings have equal length and matching ASCII characters.
bool equalsIgnoreCase(const std::string& left, const std::string& right) {
    if (left.size() != right.size()) {
        return false;
    }
    for (std::size_t i = 0; i < left.size(); ++i) {
        if (toLowerAscii(left[i]) != toLowerAscii(right[i])) {
            return false;
        }
    }
    return true;
}

// Purpose: Determine whether candidate user should appear before current user for the chosen key.
// Inputs: candidate (const User), current (const User), sortKey (UserSortKey).
// Result: True if candidate precedes current; deterministic tie-break by ID ascending.
bool shouldUserComeBefore(const User& candidate, const User& current, UserSortKey sortKey) {
    switch (sortKey) {
        case SORT_BY_ID:
            return candidate.id < current.id;
        case SORT_BY_ROLE:
            if (static_cast<int>(candidate.role) != static_cast<int>(current.role)) {
                return static_cast<int>(candidate.role) < static_cast<int>(current.role);
            }
            return candidate.id < current.id;
        case SORT_BY_FAILED_COUNT:
            if (candidate.failedCount != current.failedCount) {
                return candidate.failedCount > current.failedCount;
            }
            return candidate.id < current.id;
        case SORT_BY_RISK_SCORE:
            if (candidate.riskScore != current.riskScore) {
                return candidate.riskScore > current.riskScore;
            }
            return candidate.id < current.id;
        default:
            return candidate.id < current.id;
    }
}

// Purpose: Determine whether candidate alert should appear before current alert.
// Inputs: candidate (const Alert), current (const Alert).
// Result: True if candidate has higher severity (CRITICAL first), or equal severity and earlier time.
bool shouldAlertComeBefore(const Alert& candidate, const Alert& current) {
    int candSeverity = static_cast<int>(candidate.severity);
    int currSeverity = static_cast<int>(current.severity);

    if (candSeverity != currSeverity) {
        return candSeverity > currSeverity;
    }
    if (candidate.time != current.time) {
        return candidate.time < current.time;
    }
    return candidate.userId < current.userId;
}

}  // namespace

// Purpose: Find a user's index in the users list by ID using linear search.
// Inputs: users (const vector of User), targetId (int user ID to find).
// Result: Index of the matching user, or -1 if not found.
int linearSearchUserById(const std::vector<User>& users, int targetId) {
    if (users.empty()) {
        return NOT_FOUND_INDEX;
    }

    for (std::size_t i = 0; i < users.size(); ++i) {
        if (users[i].id == targetId) {
            return static_cast<int>(i);
        }
    }

    return NOT_FOUND_INDEX;
}

// Purpose: Find all user indices whose name matches the target name using linear search
//          (case-insensitive exact match after trimming leading/trailing whitespace).
// Inputs: users (const vector of User), targetName (const string name to search).
// Result: Vector of matching user indices (empty if list/query is empty or no match).
std::vector<int> linearSearchUsersByName(const std::vector<User>& users, const std::string& targetName) {
    std::vector<int> matchingIndices;
    if (users.empty()) {
        return matchingIndices;
    }

    std::string cleanedTarget = trimWhitespace(targetName);
    if (cleanedTarget.empty() || cleanedTarget.size() > static_cast<std::size_t>(MAX_INPUT_LENGTH)) {
        return matchingIndices;
    }

    for (std::size_t i = 0; i < users.size(); ++i) {
        std::string cleanedUserName = trimWhitespace(users[i].name);
        if (equalsIgnoreCase(cleanedUserName, cleanedTarget)) {
            matchingIndices.push_back(static_cast<int>(i));
        }
    }

    return matchingIndices;
}

// Purpose: Check whether a user ID exists in the sorted locked-IDs list using binary search.
// Inputs: lockedIds (const sorted ascending vector of int IDs), targetId (int user ID to find).
// Result: Index of targetId in lockedIds, or -1 if not found.
int binarySearchLockedId(const std::vector<int>& lockedIds, int targetId) {
    if (lockedIds.empty() ||
        lockedIds.size() > static_cast<std::size_t>(std::numeric_limits<int>::max())) {
        return NOT_FOUND_INDEX;
    }

    int low = 0;
    int high = static_cast<int>(lockedIds.size()) - 1;

    while (low <= high) {
        int mid = low + (high - low) / 2;
        int midValue = lockedIds[static_cast<std::size_t>(mid)];

        if (midValue == targetId) {
            return mid;
        }
        if (midValue < targetId) {
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }

    return NOT_FOUND_INDEX;
}

// Purpose: Sort the users vector in place by the selected key using manual insertion sort.
// Inputs: users (reference to vector of User), sortKey (UserSortKey).
// Result: Modifies users in place into the requested order.
void sortUsers(std::vector<User>& users, UserSortKey sortKey) {
    if (users.size() <= 1) {
        return;
    }

    for (std::size_t i = 1; i < users.size(); ++i) {
        User keyUser = users[i];
        std::size_t j = i;

        while (j > 0 && shouldUserComeBefore(keyUser, users[j - 1], sortKey)) {
            users[j] = users[j - 1];
            --j;
        }
        users[j] = keyUser;
    }
}

// Purpose: Sort alerts in place by severity (CRITICAL first), then by time ascending.
// Inputs: alerts (reference to vector of Alert).
// Result: Modifies alerts in place into severity-then-time order using manual insertion sort.
void sortAlerts(std::vector<Alert>& alerts) {
    if (alerts.size() <= 1) {
        return;
    }

    for (std::size_t i = 1; i < alerts.size(); ++i) {
        Alert keyAlert = alerts[i];
        std::size_t j = i;

        while (j > 0 && shouldAlertComeBefore(keyAlert, alerts[j - 1])) {
            alerts[j] = alerts[j - 1];
            --j;
        }
        alerts[j] = keyAlert;
    }
}
