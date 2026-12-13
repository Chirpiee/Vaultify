#ifndef VAULTIFY_H
#define VAULTIFY_H

#include <string>
#include <vector>

// ===== MEMBER 2 TYPES =====

const int NUM_ROLES = 4;
const int NUM_RESOURCES = 5;
const int NUM_TIME_BLOCKS = 6;
const int SECONDS_PER_HOUR = 3600;
const int SECONDS_PER_DAY = 86400;
const int MAX_NAME_LENGTH = 30;
const int MAX_INPUT_LENGTH = 50;
const int MAX_FIELDS = 6;
const int MIN_MENU_CHOICE = 1;
const int MAX_MENU_CHOICE = 11;
const int LOCK_THRESHOLD = 10;
const int POINTS_LOW = 1;
const int POINTS_MEDIUM = 3;
const int POINTS_HIGH = 5;
const int POINTS_CRITICAL = 10;

enum Role { ADMIN, MANAGER, EMPLOYEE, GUEST };
enum Resource { PUBLIC_NOTICES, GENERAL_DOCS, EMPLOYEE_RECORDS, FINANCIAL_REPORTS, SYSTEM_SETTINGS };
enum Decision { GRANTED, DENIED };
enum Severity { LOW, MEDIUM, HIGH, CRITICAL };

struct User {
    int id;
    std::string name;
    Role role;
    int failedCount;
    int riskScore;
};

struct AccessRequest {
    int time;
    int userId;
    Resource resource;
    Decision decision;
};

struct Alert {
    std::string ruleName;
    int userId;
    Severity severity;
    int time;
    std::string reason;
};

struct Rule {
    std::string name;
    int firstNumber;
    int secondNumber;
    Severity severity;
};

// ===== MEMBER 1 PROTOTYPES =====

std::string trimSpaces(const std::string& text);
bool isValidInteger(const std::string& text, int minVal, int maxVal, int& result);
bool isValidText(const std::string& text, int maxLen, std::string& result);
bool readInteger(const std::string& prompt, int minVal, int maxVal, int& result);
bool readNonEmptyText(const std::string& prompt, int maxLen, std::string& result);
bool parseTimeToSeconds(const std::string& timeStr, int& secondsOut);
int splitLine(const std::string& line, std::string fields[], int maxFields);

int loadUsers(const std::string& filename, std::vector<User>& users);
int loadPermissions(const std::string& filename, int matrix[NUM_ROLES][NUM_RESOURCES], int numRoles, int numResources);
int loadRequests(const std::string& filename, std::vector<AccessRequest>& requests);
int loadRules(const std::string& filename, std::vector<Rule>& rules);
bool saveLockedUsers(const std::string& filename, const std::vector<int>& lockedIds);

// ===== MEMBER 2 PROTOTYPES =====

// Purpose: Convert text to a Role enum.
// Inputs: text (const std::string&), outRole (Role&).
// Result: true if valid role text, false otherwise.
bool textToRole(const std::string& text, Role& outRole);

// Purpose: Convert text to a Resource enum.
// Inputs: text (const std::string&), outResource (Resource&).
// Result: true if valid resource text, false otherwise.
bool textToResource(const std::string& text, Resource& outResource);

// Purpose: Convert a Role enum to its string representation.
// Inputs: role (Role).
// Result: std::string name of the role.
std::string roleToText(Role role);

// Purpose: Convert a Resource enum to its string representation.
// Inputs: resource (Resource).
// Result: std::string name of the resource.
std::string resourceToText(Resource resource);

// Purpose: Look up permission matrix and decide access, with a reason string.
// Inputs: matrix (const int[][NUM_RESOURCES]), role (Role), resource (Resource), reason (std::string&).
// Result: Decision (GRANTED or DENIED).
Decision checkAccess(const int matrix[][NUM_RESOURCES], Role role, Resource resource, std::string& reason);

// Purpose: Find a user pointer by ID in the users vector.
// Inputs: users (std::vector<User>&), id (int).
// Result: User* pointer to matching user, or nullptr if not found.
User* getUserPointer(std::vector<User>& users, int id);

// Purpose: Option 2 handler - Register a new user with duplicate ID check.
// Inputs: users (std::vector<User>&).
// Result: none.
void registerUser(std::vector<User>& users);

// Purpose: Option 3 handler - Change user role using a pointer.
// Inputs: users (std::vector<User>&).
// Result: none.
void changeUserRole(std::vector<User>& users);

// Purpose: Option 4 handler - Manual access check, record request, update failed count.
// Inputs: users (std::vector<User>&), matrix (const int[][NUM_RESOURCES]), requests (std::vector<AccessRequest>&).
// Result: none.
void handleCheckAccess(std::vector<User>& users, const int matrix[][NUM_RESOURCES], std::vector<AccessRequest>& requests);

// Purpose: Write access requests and decisions to access_history.txt.
// Inputs: filename (const std::string&), requests (const std::vector<AccessRequest>&).
// Result: true if written successfully, false on error.
bool saveAccessHistory(const std::string& filename, const std::vector<AccessRequest>& requests);

// ===== MEMBER 4 PROTOTYPES =====

enum MenuOption {
    MENU_LOAD_DATA = 1,
    MENU_REGISTER_USER = 2,
    MENU_CHANGE_ROLE = 3,
    MENU_CHECK_ACCESS = 4,
    MENU_PROCESS_DETECT = 5,
    MENU_RISK_LOCKED = 6,
    MENU_SEARCH = 7,
    MENU_SORT_USERS = 8,
    MENU_HEATMAP = 9,
    MENU_EXPORT_REPORT = 10,
    MENU_EXIT = 11
};

enum UserSortKey {
    SORT_BY_ID = 1,
    SORT_BY_ROLE = 2,
    SORT_BY_FAILED_COUNT = 3,
    SORT_BY_RISK_SCORE = 4
};

// Purpose: Print the 11 Vaultify menu options.
// Inputs: none.
// Result: Displays the formatted menu to standard output.
void displayMenu();

// Purpose: Find a user's index in the users list by ID using linear search.
// Inputs: users (const vector of User), targetId (int user ID to find).
// Result: Index of the matching user, or -1 if not found.
int linearSearchUserById(const std::vector<User>& users, int targetId);

// Purpose: Find all user indices whose name matches the target name using linear search.
// Inputs: users (const vector of User), targetName (const string name to search).
// Result: Vector of matching user indices (empty if none found).
std::vector<int> linearSearchUsersByName(const std::vector<User>& users, const std::string& targetName);

// Purpose: Check whether a user ID exists in the sorted locked-IDs list using binary search.
// Inputs: lockedIds (const sorted vector of int IDs), targetId (int user ID to find).
// Result: Index of targetId in lockedIds, or -1 if not found.
int binarySearchLockedId(const std::vector<int>& lockedIds, int targetId);

// Purpose: Sort the users vector in place by the selected key using a manual sort algorithm.
// Inputs: users (reference to vector of User), sortKey (UserSortKey).
// Result: Modifies users in place into the requested order.
void sortUsers(std::vector<User>& users, UserSortKey sortKey);

// Purpose: Sort alerts in place by severity (CRITICAL first), then by time ascending.
// Inputs: alerts (reference to vector of Alert).
// Result: Modifies alerts in place into severity-then-time order.
void sortAlerts(std::vector<Alert>& alerts);

// Purpose: Display all users in an aligned table including locked status.
// Inputs: users (const vector of User), lockedIds (const sorted vector of int).
// Result: Prints the formatted users table.
void displayUsers(const std::vector<User>& users, const std::vector<int>& lockedIds);

// Purpose: Display alerts with severity, HH:MM:SS time, rule name, user ID, and reason.
// Inputs: alerts (const vector of Alert).
// Result: Prints the formatted alerts table.
void displayAlerts(const std::vector<Alert>& alerts);

// Purpose: Display the 2-D access heatmap table with bounds checks.
// Inputs: heatmap (2-D int array), numRows (int), numCols (int).
// Result: Prints the aligned resource-by-time-block heatmap.
void displayHeatmap(const int heatmap[][NUM_TIME_BLOCKS], int numRows, int numCols);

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
);

// ===== MEMBER 3 PROTOTYPES =====

// Purpose: Process requests and update user failure counts.
// Inputs: requests, users, permission matrix.
// Result: Number of unknown-user requests skipped.
int processRequests(
    std::vector<AccessRequest>& requests,
    std::vector<User>& users,
    const int matrix[][NUM_RESOURCES]
);

// Purpose: Count denied requests for each resource.
// Inputs: requests, deniedCounts array, array size.
// Result: Updates the deniedCounts array.
void countDeniedPerResource(
    const std::vector<AccessRequest>& requests,
    int deniedCounts[],
    int arraySize
);

// Purpose: Detect repeated denials within a time window.
// Inputs: requests, rule, alerts.
// Result: Adds an alert when the rule is triggered.
void detectRepeatedDenials(
    const std::vector<AccessRequest>& requests,
    const Rule& rule,
    std::vector<Alert>& alerts
);

// Purpose: Detect privilege probing across different resources.
// Inputs: requests, rule, alerts.
// Result: Adds an alert when the rule is triggered.
void detectPrivilegeProbing(
    const std::vector<AccessRequest>& requests,
    const Rule& rule,
    std::vector<Alert>& alerts
);

// Purpose: Detect sensitive resource access during off-hours.
// Inputs: requests, rule, alerts.
// Result: Adds an alert when the rule is triggered.
void detectOffHours(
    const std::vector<AccessRequest>& requests,
    const Rule& rule,
    std::vector<Alert>& alerts
);

// Purpose: Add an alert if one does not already exist for this user and rule.
// Inputs: alerts, rule name, user ID, severity, time, reason.
// Result: True if an alert was added.
bool addAlert(
    std::vector<Alert>& alerts,
    const std::string& ruleName,
    int userId,
    Severity severity,
    int time,
    const std::string& reason
);

// Purpose: Clear alerts and execute all loaded detection rules.
// Inputs: requests, rules, alerts.
// Result: Number of alerts generated.
int runDetection(
    const std::vector<AccessRequest>& requests,
    const std::vector<Rule>& rules,
    std::vector<Alert>& alerts
);

// Purpose: Calculate risk scores using alert severity.
// Inputs: alerts, users.
// Result: Updates each user's risk score.
void calculateRiskScores(
    const std::vector<Alert>& alerts,
    std::vector<User>& users
);

// Purpose: Build the sorted list of locked user IDs.
// Inputs: users, lockedIds.
// Result: Updates lockedIds in ascending order.
void buildLockedList(
    const std::vector<User>& users,
    std::vector<int>& lockedIds
);

// Purpose: Calculate requests per resource and time block.
// Inputs: requests, heatmap, row count, column count.
// Result: Updates the 2-D heatmap.
void buildHeatmap(
    const std::vector<AccessRequest>& requests,
    int heatmap[][NUM_TIME_BLOCKS],
    int numRows,
    int numCols
);



#endif
