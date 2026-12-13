// Member 3: request processing and detection rules

#include "../include/vaultify.h"

// Member 3: Process access requests
int processRequests(
    std::vector<AccessRequest>& requests,
    std::vector<User>& users,
    const int matrix[][NUM_RESOURCES]
) {
    int unknownUsers = 0;

    for (std::size_t i = 0; i < requests.size(); i++) {
        bool userFound = false;

        for (std::size_t j = 0; j < users.size(); j++) {
            if (requests[i].userId == users[j].id) {
                userFound = true;

                std::string reason;

                requests[i].decision = checkAccess(
                    matrix,
                    users[j].role,
                    requests[i].resource,
                    reason
                );

                if (requests[i].decision == DENIED) {
                    users[j].failedCount++;
                }

                break;
            }
        }

        if (!userFound) {
            unknownUsers++;
        }
    }

    return unknownUsers;
}


// Member 3: Count denied requests for each resource
void countDeniedPerResource(
    const std::vector<AccessRequest>& requests,
    int deniedCounts[],
    int arraySize
) {
    // Initialize all counts to zero
    for (int i = 0; i < arraySize; i++) {
        deniedCounts[i] = 0;
    }

    // Count denied requests
    for (std::size_t i = 0; i < requests.size(); i++) {
        if (requests[i].decision == DENIED) {
            int resourceIndex = requests[i].resource;

            if (resourceIndex >= 0 && resourceIndex < arraySize) {
                deniedCounts[resourceIndex]++;
            }
        }
    }
}


// Member 3: Detect repeated denied requests
void detectRepeatedDenials(
    const std::vector<AccessRequest>& requests,
    const Rule& rule,
    std::vector<Alert>& alerts
) {
    for (std::size_t i = 0; i < requests.size(); i++) {

        if (requests[i].decision != DENIED) {
            continue;
        }

        int deniedCount = 0;

        for (std::size_t j = 0; j < requests.size(); j++) {

            if (requests[j].userId == requests[i].userId &&
                requests[j].decision == DENIED &&
                requests[j].time <= requests[i].time &&
                requests[j].time >= requests[i].time - rule.secondNumber) {

                deniedCount++;
            }
        }

        if (deniedCount >= rule.firstNumber) {

            addAlert(
                alerts,
                rule.name,
                requests[i].userId,
                rule.severity,
                requests[i].time,
                "Repeated denied access requests detected."
            );
        }
    }
}



// Member 3: Detect privilege probing
void detectPrivilegeProbing(
    const std::vector<AccessRequest>& requests,
    const Rule& rule,
    std::vector<Alert>& alerts
) {
    for (std::size_t i = 0; i < requests.size(); i++) {

        if (requests[i].decision != DENIED) {
            continue;
        }

        bool resourcesSeen[NUM_RESOURCES] = {false};
        int differentResources = 0;

        for (std::size_t j = 0; j < requests.size(); j++) {

            if (requests[j].userId == requests[i].userId &&
                requests[j].decision == DENIED &&
                requests[j].time <= requests[i].time &&
                requests[j].time >= requests[i].time - rule.secondNumber) {

                int resourceIndex = requests[j].resource;

                if (resourceIndex >= 0 &&
                    resourceIndex < NUM_RESOURCES &&
                    !resourcesSeen[resourceIndex]) {

                    resourcesSeen[resourceIndex] = true;
                    differentResources++;
                }
            }
        }

        if (differentResources >= rule.firstNumber) {

            addAlert(
                alerts,
                rule.name,
                requests[i].userId,
                rule.severity,
                requests[i].time,
                "Privilege probing across multiple resources detected."
            );
        }
    }
}


// Member 3: Detect off-hours access
void detectOffHours(
    const std::vector<AccessRequest>& requests,
    const Rule& rule,
    std::vector<Alert>& alerts
) {
    for (std::size_t i = 0; i < requests.size(); i++) {

        int resourceIndex = requests[i].resource;

        // Check whether the resource is sensitive
        if (resourceIndex == EMPLOYEE_RECORDS ||
            resourceIndex == FINANCIAL_REPORTS ||
            resourceIndex == SYSTEM_SETTINGS) {

            int hour = (requests[i].time % SECONDS_PER_DAY)
                       / SECONDS_PER_HOUR;

            // firstNumber = starting hour
            // secondNumber = ending hour
            if (hour >= rule.firstNumber &&
                hour < rule.secondNumber) {

                addAlert(
                    alerts,
                    rule.name,
                    requests[i].userId,
                    rule.severity,
                    requests[i].time,
                    "Sensitive resource accessed during off-hours."
                );
            }
        }
    }
}


// Member 3: Add an alert without duplicates
bool addAlert(
    std::vector<Alert>& alerts,
    const std::string& ruleName,
    int userId,
    Severity severity,
    int time,
    const std::string& reason
) {
    // Check for an existing alert
    for (std::size_t i = 0; i < alerts.size(); i++) {

        if (alerts[i].ruleName == ruleName &&
            alerts[i].userId == userId) {

            return false;
        }
    }

    // Create and add the new alert
    Alert newAlert;

    newAlert.ruleName = ruleName;
    newAlert.userId = userId;
    newAlert.severity = severity;
    newAlert.time = time;
    newAlert.reason = reason;

    alerts.push_back(newAlert);

    return true;
}


 // Member 3: Run all detection rules
int runDetection(
    const std::vector<AccessRequest>& requests,
    const std::vector<Rule>& rules,
    std::vector<Alert>& alerts
) {
    // Clear previously generated alerts
    alerts.clear();

    // Apply each detection rule
    for (std::size_t i = 0; i < rules.size(); i++) {

        if (rules[i].name == "REPEATED_DENIALS") {

            detectRepeatedDenials(requests, rules[i], alerts);

        }
        else if (rules[i].name == "PRIVILEGE_PROBING") {

            detectPrivilegeProbing(requests, rules[i], alerts);

        }
        else if (rules[i].name == "OFF_HOURS") {

            detectOffHours(requests, rules[i], alerts);

        }
    }

    return alerts.size();
}



// Member 3: Calculate user risk scores
void calculateRiskScores(
    const std::vector<Alert>& alerts,
    std::vector<User>& users
) {
    // Reset all risk scores
    for (std::size_t i = 0; i < users.size(); i++) {
        users[i].riskScore = 0;
    }

    // Add points according to alert severity
    for (std::size_t i = 0; i < alerts.size(); i++) {

        for (std::size_t j = 0; j < users.size(); j++) {

            if (alerts[i].userId == users[j].id) {

                if (alerts[i].severity == LOW) {
                    users[j].riskScore += POINTS_LOW;
                }
                else if (alerts[i].severity == MEDIUM) {
                    users[j].riskScore += POINTS_MEDIUM;
                }
                else if (alerts[i].severity == HIGH) {
                    users[j].riskScore += POINTS_HIGH;
                }
                else if (alerts[i].severity == CRITICAL) {
                    users[j].riskScore += POINTS_CRITICAL;
                }

                break;
            }
        }
    }
}


// Member 3: Build sorted list of locked user IDs
void buildLockedList(
    const std::vector<User>& users,
    std::vector<int>& lockedIds
) {
    lockedIds.clear();

    // Collect IDs of locked users
    for (std::size_t i = 0; i < users.size(); i++) {

        if (users[i].failedCount >= LOCK_THRESHOLD) {
            lockedIds.push_back(users[i].id);
        }
    }

    // Sort IDs in ascending order without using STL sort
    for (std::size_t i = 0; i + 1 < lockedIds.size(); i++) {

        for (std::size_t j = 0; j < lockedIds.size() - i - 1; j++) {

            if (lockedIds[j] > lockedIds[j + 1]) {

                int temp = lockedIds[j];
                lockedIds[j] = lockedIds[j + 1];
                lockedIds[j + 1] = temp;
            }
        }
    }
}


// Member 3: Build resource and time heatmap
void buildHeatmap(
    const std::vector<AccessRequest>& requests,
    int heatmap[][NUM_TIME_BLOCKS],
    int numRows,
    int numCols
) {
    // Initialize heatmap with zeros
    for (int i = 0; i < numRows; i++) {
        for (int j = 0; j < numCols; j++) {
            heatmap[i][j] = 0;
        }
    }

    // Count requests by resource and time block
    for (std::size_t i = 0; i < requests.size(); i++) {

        int resourceIndex = requests[i].resource;

        if (resourceIndex < 0 || resourceIndex >= numRows) {
            continue;
        }

        int secondsInDay = requests[i].time % SECONDS_PER_DAY;

        if (secondsInDay < 0) {
            secondsInDay += SECONDS_PER_DAY;
        }

        int hour = secondsInDay / SECONDS_PER_HOUR;
        int timeBlock = hour / 4;

        if (timeBlock >= 0 && timeBlock < numCols) {
            heatmap[resourceIndex][timeBlock]++;
        }
    }
}
