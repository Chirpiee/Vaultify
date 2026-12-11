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

#endif