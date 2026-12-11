#include "../include/vaultify.h"
#include <iostream>
#include <algorithm>

// Purpose: Convert text to a Role enum.
// Inputs: text (const std::string&), outRole (Role&).
// Result: true if valid role text, false otherwise.
bool textToRole(const std::string& text, Role& outRole) {
    std::string t = text;
    std::transform(t.begin(), t.end(), t.begin(), ::toupper);
    if (t == "ADMIN") { outRole = ADMIN; return true; }
    if (t == "MANAGER") { outRole = MANAGER; return true; }
    if (t == "EMPLOYEE") { outRole = EMPLOYEE; return true; }
    if (t == "GUEST") { outRole = GUEST; return true; }
    return false;
}

// Purpose: Convert text to a Resource enum.
// Inputs: text (const std::string&), outResource (Resource&).
// Result: true if valid resource text, false otherwise.
bool textToResource(const std::string& text, Resource& outResource) {
    std::string t = text;
    std::transform(t.begin(), t.end(), t.begin(), ::toupper);
    if (t == "PUBLIC_NOTICES" || t == "PUBLIC NOTICES") { outResource = PUBLIC_NOTICES; return true; }
    if (t == "GENERAL_DOCS" || t == "GENERAL DOCS") { outResource = GENERAL_DOCS; return true; }
    if (t == "EMPLOYEE_RECORDS" || t == "EMPLOYEE RECORDS") { outResource = EMPLOYEE_RECORDS; return true; }
    if (t == "FINANCIAL_REPORTS" || t == "FINANCIAL REPORTS") { outResource = FINANCIAL_REPORTS; return true; }
    if (t == "SYSTEM_SETTINGS" || t == "SYSTEM SETTINGS") { outResource = SYSTEM_SETTINGS; return true; }
    return false;
}

// Purpose: Convert a Role enum to its string representation.
// Inputs: role (Role).
// Result: std::string name of the role.
std::string roleToText(Role role) {
    switch (role) {
        case ADMIN: return "ADMIN";
        case MANAGER: return "MANAGER";
        case EMPLOYEE: return "EMPLOYEE";
        case GUEST: return "GUEST";
        default: return "UNKNOWN";
    }
}

// Purpose: Convert a Resource enum to its string representation.
// Inputs: resource (Resource).
// Result: std::string name of the resource.
std::string resourceToText(Resource resource) {
    switch (resource) {
        case PUBLIC_NOTICES: return "PUBLIC_NOTICES";
        case GENERAL_DOCS: return "GENERAL_DOCS";
        case EMPLOYEE_RECORDS: return "EMPLOYEE_RECORDS";
        case FINANCIAL_REPORTS: return "FINANCIAL_REPORTS";
        case SYSTEM_SETTINGS: return "SYSTEM_SETTINGS";
        default: return "UNKNOWN";
    }
}

// Purpose: Look up permission matrix and decide access, with a reason string.
// Inputs: matrix (const int[][NUM_RESOURCES]), role (Role), resource (Resource), reason (std::string&).
// Result: Decision (GRANTED or DENIED).
Decision checkAccess(const int matrix[][NUM_RESOURCES], Role role, Resource resource, std::string& reason) {
    int rIdx = static_cast<int>(role);
    int cIdx = static_cast<int>(resource);

    if (rIdx < 0 || rIdx >= NUM_ROLES || cIdx < 0 || cIdx >= NUM_RESOURCES) {
        reason = "Out-of-range role or resource index";
        return DENIED;
    }

    if (matrix[rIdx][cIdx] == 1) {
        reason = roleToText(role) + " has permission for " + resourceToText(resource);
        return GRANTED;
    } else {
        reason = roleToText(role) + " has no permission for " + resourceToText(resource);
        return DENIED;
    }
}
