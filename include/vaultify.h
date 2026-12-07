#ifndef VAULTIFY_H
#define VAULTIFY_H

#include <string>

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
enum Resource {PUBLIC_NOTICES, GENERAL_DOCS, EMPLOYEE_RECORDS, FINANCIAL_REPORTS, SYSTEM_SETTINGS };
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

// ===== MEMBER 2 PROTOTYPES =====

#endif