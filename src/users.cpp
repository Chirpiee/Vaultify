#include "../include/vaultify.h"
#include <iostream>
#include <fstream>
#include <string>
#include <vector>

// Purpose: Find a user pointer by ID in the users vector.
// Inputs: users (std::vector<User>&), id (int).
// Result: User* pointer to matching user, or nullptr if not found.
User* getUserPointer(std::vector<User>& users, int id) {
    for (std::size_t i = 0; i < users.size(); ++i) {
        if (users[i].id == id) {
            return &users[i];
        }
    }
    return nullptr;
}

// Purpose: Option 2 handler - Register a new user with duplicate ID check.
// Inputs: users (std::vector<User>&).
// Result: none.
void registerUser(std::vector<User>& users) {
    int id;
    std::string name;
    std::string roleStr;

    std::cout << "Enter User ID (positive integer): ";
    if (!(std::cin >> id) || id <= 0) {
        std::cout << "Invalid ID.\n";
        std::cin.clear();
        std::cin.ignore(10000, '\n');
        return;
    }

    if (getUserPointer(users, id) != nullptr) {
        std::cout << "Error: User ID " << id << " already exists.\n";
        return;
    }

    std::cout << "Enter User Name: ";
    std::cin >> name;

    std::cout << "Enter Role (ADMIN, MANAGER, EMPLOYEE, GUEST): ";
    std::cin >> roleStr;

    Role role;
    if (!textToRole(roleStr, role)) {
        std::cout << "Error: Invalid role.\n";
        return;
    }

    User newUser;
    newUser.id = id;
    newUser.name = name;
    newUser.role = role;
    newUser.failedCount = 0;
    newUser.riskScore = 0;

    users.push_back(newUser);
    std::cout << "User registered successfully!\n";
}

// Purpose: Option 3 handler - Change user role using a pointer.
// Inputs: users (std::vector<User>&).
// Result: none.
void changeUserRole(std::vector<User>& users) {
    int id;
    std::cout << "Enter User ID to change role: ";
    if (!(std::cin >> id)) {
        std::cout << "Invalid input.\n";
        std::cin.clear();
        std::cin.ignore(10000, '\n');
        return;
    }

    User* uPtr = getUserPointer(users, id);
    if (uPtr == nullptr) {
        std::cout << "User not found.\n";
        return;
    }

    std::cout << "Current Role for " << uPtr->name << ": " << roleToText(uPtr->role) << "\n";
    std::cout << "Enter New Role (ADMIN, MANAGER, EMPLOYEE, GUEST): ";
    std::string newRoleStr;
    std::cin >> newRoleStr;

    Role newRole;
    if (!textToRole(newRoleStr, newRole)) {
        std::cout << "Error: Invalid role.\n";
        return;
    }

    uPtr->role = newRole;
    std::cout << "User role updated successfully!\n";
}

// Purpose: Option 4 handler - Manual access check, record request, update failed count.
// Inputs: users (std::vector<User>&), matrix (const int[][NUM_RESOURCES]), requests (std::vector<AccessRequest>&).
// Result: none.
void handleCheckAccess(std::vector<User>& users, const int matrix[][NUM_RESOURCES], std::vector<AccessRequest>& requests) {
    int id;
    std::cout << "Enter User ID: ";
    if (!(std::cin >> id)) {
        std::cout << "Invalid input.\n";
        std::cin.clear();
        std::cin.ignore(10000, '\n');
        return;
    }

    User* uPtr = getUserPointer(users, id);
    if (uPtr == nullptr) {
        std::cout << "User not found.\n";
        return;
    }

    std::cout << "Enter Resource (PUBLIC_NOTICES, GENERAL_DOCS, EMPLOYEE_RECORDS, FINANCIAL_REPORTS, SYSTEM_SETTINGS): ";
    std::string resStr;
    std::cin >> resStr;

    Resource resource;
    if (!textToResource(resStr, resource)) {
        std::cout << "Error: Invalid resource.\n";
        return;
    }

    std::string reason;
    Decision decision = checkAccess(matrix, uPtr->role, resource, reason);

    std::cout << "========== ACCESS REQUEST ==========\n";
    std::cout << "User ID: " << uPtr->id << "\n";
    std::cout << "Name: " << uPtr->name << "\n";
    std::cout << "Role: " << roleToText(uPtr->role) << "\n";
    std::cout << "Requested Resource: " << resourceToText(resource) << "\n";
    std::cout << (decision == GRANTED ? "ACCESS GRANTED\n" : "ACCESS DENIED\n");
    std::cout << "Reason: " << reason << "\n";
    std::cout << "====================================\n";

    if (decision == DENIED) {
        uPtr->failedCount++;
    }

    AccessRequest req;
    req.time = 0;
    req.userId = uPtr->id;
    req.resource = resource;
    req.decision = decision;
    requests.push_back(req);

    saveAccessHistory("data/access_history.txt", requests);
}

// Purpose: Write access requests and decisions to access_history.txt.
// Inputs: filename (const std::string&), requests (const std::vector<AccessRequest>&).
// Result: true if written successfully, false on error.
bool saveAccessHistory(const std::string& filename, const std::vector<AccessRequest>& requests) {
    std::ofstream outFile(filename, std::ios::app);
    if (!outFile.is_open()) {
        std::cout << "Error: Could not open " << filename << " for writing.\n";
        return false;
    }

    if (!requests.empty()) {
        const AccessRequest& req = requests.back();
        outFile << req.userId << " | " << resourceToText(req.resource) << " | " << (req.decision == GRANTED ? "GRANTED" : "DENIED") << "\n";
    }

    outFile.close();
    return true;
}
