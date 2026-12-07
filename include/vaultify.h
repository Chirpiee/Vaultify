#ifndef VAULTIFY_H
#define VAULTIFY_H
#include <string>
// ===== MEMBER 2 TYPES =====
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


#endif