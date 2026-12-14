// Member 3: risk scores, locked users, heatmap

#include "../include/vaultify.h"

// Member 3: Calculate user risk scores
void calculateRiskScores(
    const std::vector<Alert>& alerts,
    std::vector<User>& users
) {
    for (std::size_t i = 0; i < users.size(); i++) {
        users[i].riskScore = 0;
    }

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

    for (std::size_t i = 0; i < users.size(); i++) {
        if (users[i].riskScore >= LOCK_THRESHOLD) {
            lockedIds.push_back(users[i].id);
        }
    }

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
    if (!heatmap || numRows <= 0 || numCols <= 0) return;
    if (numCols > NUM_TIME_BLOCKS) numCols = NUM_TIME_BLOCKS;
    if (numRows > NUM_RESOURCES) numRows = NUM_RESOURCES;
    for (int i = 0; i < numRows; i++) {
        for (int j = 0; j < numCols; j++) {
            heatmap[i][j] = 0;
        }
    }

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
