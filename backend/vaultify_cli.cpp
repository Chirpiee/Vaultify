#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <iomanip>
#include <climits>

using namespace std;

// ===== CONSTANTS =====
const int NUM_ROLES = 4;
const int NUM_RESOURCES = 5;
const int NUM_TIME_BLOCKS = 6;
const int SECONDS_PER_HOUR = 3600;
const int SECONDS_PER_DAY = 86400;
const int MAX_NAME_LENGTH = 30;
const int MAX_INPUT_LENGTH = 50;
const int MAX_FIELDS = 6;
const int LOCK_THRESHOLD = 10;
const int POINTS_LOW = 1;
const int POINTS_MEDIUM = 3;
const int POINTS_HIGH = 5;
const int POINTS_CRITICAL = 10;

// ===== ENUMS =====
enum Role { ADMIN = 0, MANAGER = 1, EMPLOYEE = 2, GUEST = 3 };
enum Resource {
    PUBLIC_NOTICES = 0,
    GENERAL_DOCS = 1,
    EMPLOYEE_RECORDS = 2,
    FINANCIAL_REPORTS = 3,
    SYSTEM_SETTINGS = 4
};
enum Decision { GRANTED = 0, DENIED = 1 };
enum Severity { LOW = 0, MEDIUM = 1, HIGH = 2, CRITICAL = 3 };

// ===== STRUCTS =====
struct User {
    int id;
    string name;
    Role role;
    int failedCount;
    int riskScore;
};

struct AccessRequest {
    int timeSeconds;
    int userId;
    Resource resource;
    Decision decision;
};

struct Alert {
    string ruleName;
    int userId;
    Severity severity;
    int timeSeconds;
    string reason;
};

struct Rule {
    string name;
    int number1;
    int number2;
    Severity severity;
};

struct LoadReport {
    string fileName;
    int loaded;
    int skipped;
    vector<string> logs;
};

// ===== HELPERS (VALIDATION & CONVERSIONS) =====
string trimSpaces(const string& input) {
    size_t start = 0;
    while (start < input.size() && (input[start] == ' ' || input[start] == '\t' || input[start] == '\r' || input[start] == '\n')) {
        start++;
    }
    if (start == input.size()) {
        return "";
    }
    size_t end = input.size() - 1;
    while (end > start && (input[end] == ' ' || input[end] == '\t' || input[end] == '\r' || input[end] == '\n')) {
        end--;
    }
    return input.substr(start, end - start + 1);
}

bool parseNonNegativeInt(const string& raw, int& outVal) {
    string s = trimSpaces(raw);
    if (s.empty() || static_cast<int>(s.size()) > MAX_INPUT_LENGTH) {
        return false;
    }
    int value = 0;
    for (size_t i = 0; i < s.size(); i++) {
        if (s[i] < '0' || s[i] > '9') {
            return false;
        }
        int digit = s[i] - '0';
        if (value > (INT_MAX - digit) / 10) {
            return false;
        }
        value = value * 10 + digit;
    }
    outVal = value;
    return true;
}

bool parseTimeToSeconds(const string& raw, int& outSeconds) {
    string s = trimSpaces(raw);
    if (s.size() != 8 || s[2] != ':' || s[5] != ':') {
        return false;
    }
    int idxs[6] = {0, 1, 3, 4, 6, 7};
    for (int i = 0; i < 6; i++) {
        char c = s[idxs[i]];
        if (c < '0' || c > '9') {
            return false;
        }
    }
    int hh = (s[0] - '0') * 10 + (s[1] - '0');
    int mm = (s[3] - '0') * 10 + (s[4] - '0');
    int ss = (s[6] - '0') * 10 + (s[7] - '0');
    if (hh < 0 || hh > 23 || mm < 0 || mm > 59 || ss < 0 || ss > 59) {
        return false;
    }
    int total = hh * SECONDS_PER_HOUR + mm * 60 + ss;
    if (total < 0 || total >= SECONDS_PER_DAY) {
        return false;
    }
    outSeconds = total;
    return true;
}

string formatTime(int totalSeconds) {
    if (totalSeconds < 0) totalSeconds = 0;
    int hh = (totalSeconds / SECONDS_PER_HOUR) % 24;
    int mm = (totalSeconds % SECONDS_PER_HOUR) / 60;
    int ss = totalSeconds % 60;
    ostringstream oss;
    oss << setfill('0') << setw(2) << hh << ":" << setw(2) << mm << ":" << setw(2) << ss;
    return oss.str();
}

int splitLine(const string& line, string fields[], int maxFields) {
    if (maxFields <= 0 || line.empty()) {
        return 0;
    }
    int totalFound = 0;
    string current = "";
    for (size_t i = 0; i < line.size(); i++) {
        if (line[i] == ',') {
            if (totalFound < maxFields) {
                fields[totalFound] = trimSpaces(current);
            }
            totalFound++;
            current = "";
        } else {
            current += line[i];
        }
    }
    if (totalFound < maxFields) {
        fields[totalFound] = trimSpaces(current);
    }
    totalFound++;
    return totalFound;
}

bool textToRole(const string& text, Role& outRole) {
    string s = trimSpaces(text);
    if (s == "ADMIN") { outRole = ADMIN; return true; }
    if (s == "MANAGER") { outRole = MANAGER; return true; }
    if (s == "EMPLOYEE") { outRole = EMPLOYEE; return true; }
    if (s == "GUEST") { outRole = GUEST; return true; }
    return false;
}

string roleToText(Role r) {
    if (r == ADMIN) return "ADMIN";
    if (r == MANAGER) return "MANAGER";
    if (r == EMPLOYEE) return "EMPLOYEE";
    return "GUEST";
}

bool textToResource(const string& text, Resource& outRes) {
    string s = trimSpaces(text);
    if (s == "PUBLIC_NOTICES") { outRes = PUBLIC_NOTICES; return true; }
    if (s == "GENERAL_DOCS") { outRes = GENERAL_DOCS; return true; }
    if (s == "EMPLOYEE_RECORDS") { outRes = EMPLOYEE_RECORDS; return true; }
    if (s == "FINANCIAL_REPORTS") { outRes = FINANCIAL_REPORTS; return true; }
    if (s == "SYSTEM_SETTINGS") { outRes = SYSTEM_SETTINGS; return true; }
    return false;
}

string resourceToText(Resource res) {
    if (res == PUBLIC_NOTICES) return "PUBLIC_NOTICES";
    if (res == GENERAL_DOCS) return "GENERAL_DOCS";
    if (res == EMPLOYEE_RECORDS) return "EMPLOYEE_RECORDS";
    if (res == FINANCIAL_REPORTS) return "FINANCIAL_REPORTS";
    return "SYSTEM_SETTINGS";
}

bool textToSeverity(const string& text, Severity& outSev) {
    string s = trimSpaces(text);
    if (s == "LOW") { outSev = LOW; return true; }
    if (s == "MEDIUM") { outSev = MEDIUM; return true; }
    if (s == "HIGH") { outSev = HIGH; return true; }
    if (s == "CRITICAL") { outSev = CRITICAL; return true; }
    return false;
}

string severityToText(Severity sev) {
    if (sev == LOW) return "LOW";
    if (sev == MEDIUM) return "MEDIUM";
    if (sev == HIGH) return "HIGH";
    return "CRITICAL";
}

int severityPoints(Severity sev) {
    if (sev == LOW) return POINTS_LOW;
    if (sev == MEDIUM) return POINTS_MEDIUM;
    if (sev == HIGH) return POINTS_HIGH;
    return POINTS_CRITICAL;
}

bool isSensitiveResource(Resource res) {
    return res == EMPLOYEE_RECORDS || res == FINANCIAL_REPORTS || res == SYSTEM_SETTINGS;
}

string escapeJson(const string& s) {
    string out = "";
    for (size_t i = 0; i < s.size(); i++) {
        char c = s[i];
        if (c == '\\') out += "\\\\";
        else if (c == '"') out += "\\\"";
        else if (c == '\n') out += "\\n";
        else if (c == '\r') out += "\\r";
        else if (c == '\t') out += "\\t";
        else out += c;
    }
    return out;
}

// ===== HAND-WRITTEN SEARCH & SORT (R4) =====
int linearSearchUserById(const vector<User>& users, int targetId, int& comparisons) {
    comparisons = 0;
    for (size_t i = 0; i < users.size(); i++) {
        comparisons++;
        if (users[i].id == targetId) {
            return static_cast<int>(i);
        }
    }
    return -1;
}

string toLowerStr(const string& s) {
    string out = s;
    for (size_t i = 0; i < out.size(); i++) {
        if (out[i] >= 'A' && out[i] <= 'Z') {
            out[i] = static_cast<char>(out[i] - 'A' + 'a');
        }
    }
    return out;
}

vector<int> linearSearchUsersByName(const vector<User>& users, const string& query, int& comparisons) {
    vector<int> matches;
    comparisons = 0;
    string q = toLowerStr(trimSpaces(query));
    if (q.empty()) return matches;
    for (size_t i = 0; i < users.size(); i++) {
        comparisons++;
        if (toLowerStr(users[i].name).find(q) != string::npos) {
            matches.push_back(static_cast<int>(i));
        }
    }
    return matches;
}

int binarySearchLockedId(const vector<int>& lockedIds, int targetId, int& steps) {
    steps = 0;
    if (lockedIds.empty()) return -1;
    int low = 0;
    int high = static_cast<int>(lockedIds.size()) - 1;
    while (low <= high) {
        steps++;
        int mid = low + (high - low) / 2;
        if (lockedIds[mid] == targetId) {
            return mid;
        } else if (lockedIds[mid] < targetId) {
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }
    return -1;
}

bool shouldSwapUsers(const User& a, const User& b, const string& key) {
    if (key == "id") return a.id > b.id;
    if (key == "role") {
        if (a.role != b.role) return static_cast<int>(a.role) > static_cast<int>(b.role);
        return a.id > b.id;
    }
    if (key == "failed") {
        if (a.failedCount != b.failedCount) return a.failedCount < b.failedCount;
        return a.id > b.id;
    }
    if (key == "risk") {
        if (a.riskScore != b.riskScore) return a.riskScore < b.riskScore;
        return a.id > b.id;
    }
    return a.id > b.id;
}

void sortUsers(vector<User>& users, const string& key, int& swaps) {
    swaps = 0;
    if (users.size() < 2) return;
    for (size_t i = 0; i < users.size() - 1; i++) {
        bool swapped = false;
        for (size_t j = 0; j < users.size() - 1 - i; j++) {
            if (shouldSwapUsers(users[j], users[j + 1], key)) {
                User temp = users[j];
                users[j] = users[j + 1];
                users[j + 1] = temp;
                swaps++;
                swapped = true;
            }
        }
        if (!swapped) break;
    }
}

void sortIntVectorAsc(vector<int>& arr) {
    if (arr.size() < 2) return;
    for (size_t i = 0; i < arr.size() - 1; i++) {
        for (size_t j = 0; j < arr.size() - 1 - i; j++) {
            if (arr[j] > arr[j + 1]) {
                int tmp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = tmp;
            }
        }
    }
}

void sortAlerts(vector<Alert>& alerts, int& swaps) {
    swaps = 0;
    if (alerts.size() < 2) return;
    for (size_t i = 0; i < alerts.size() - 1; i++) {
        bool swapped = false;
        for (size_t j = 0; j < alerts.size() - 1 - i; j++) {
            bool swapNeeded = false;
            if (static_cast<int>(alerts[j].severity) < static_cast<int>(alerts[j + 1].severity)) {
                swapNeeded = true;
            } else if (alerts[j].severity == alerts[j + 1].severity &&
                       alerts[j].timeSeconds > alerts[j + 1].timeSeconds) {
                swapNeeded = true;
            }
            if (swapNeeded) {
                Alert tmp = alerts[j];
                alerts[j] = alerts[j + 1];
                alerts[j + 1] = tmp;
                swaps++;
                swapped = true;
            }
        }
        if (!swapped) break;
    }
}

// ===== FILE LOADERS (MEMBER 1) =====
LoadReport loadUsers(const string& filePath, vector<User>& users) {
    LoadReport rep = {"users.txt", 0, 0, {}};
    users.clear();
    ifstream file(filePath.c_str());
    if (!file.is_open()) {
        rep.logs.push_back("Cannot open " + filePath + ". Skipping.");
        return rep;
    }
    string line = "";
    int lineNum = 0;
    while (getline(file, line)) {
        lineNum++;
        string cleaned = trimSpaces(line);
        if (cleaned.empty()) continue;

        string fields[MAX_FIELDS];
        int count = splitLine(cleaned, fields, MAX_FIELDS);
        if (count != 3) {
            rep.skipped++;
            rep.logs.push_back("users.txt Line " + to_string(lineNum) + " skipped: expected 3 fields, found " + to_string(count) + ".");
            continue;
        }
        int id = 0;
        if (!parseNonNegativeInt(fields[0], id) || id <= 0) {
            rep.skipped++;
            rep.logs.push_back("users.txt Line " + to_string(lineNum) + " skipped: invalid positive user ID '" + fields[0] + "'.");
            continue;
        }
        string name = trimSpaces(fields[1]);
        if (name.empty() || static_cast<int>(name.size()) > MAX_NAME_LENGTH) {
            rep.skipped++;
            rep.logs.push_back("users.txt Line " + to_string(lineNum) + " skipped: invalid name.");
            continue;
        }
        Role role = GUEST;
        if (!textToRole(fields[2], role)) {
            rep.skipped++;
            rep.logs.push_back("users.txt Line " + to_string(lineNum) + " skipped: unknown role '" + fields[2] + "'.");
            continue;
        }
        int dummyCmp = 0;
        if (linearSearchUserById(users, id, dummyCmp) != -1) {
            rep.skipped++;
            rep.logs.push_back("users.txt Line " + to_string(lineNum) + " skipped: duplicate user ID " + to_string(id) + ".");
            continue;
        }
        User u = {id, name, role, 0, 0};
        users.push_back(u);
        rep.loaded++;
    }
    rep.logs.push_back("users.txt: " + to_string(rep.loaded) + " loaded, " + to_string(rep.skipped) + " skipped.");
    return rep;
}

LoadReport loadPermissions(const string& filePath, int permissions[NUM_ROLES][NUM_RESOURCES]) {
    LoadReport rep = {"permissions.txt", 0, 0, {}};
    for (int r = 0; r < NUM_ROLES; r++) {
        for (int c = 0; c < NUM_RESOURCES; c++) {
            permissions[r][c] = 0;
        }
    }
    ifstream file(filePath.c_str());
    if (!file.is_open()) {
        rep.logs.push_back("Cannot open " + filePath + ". Skipping.");
        return rep;
    }
    string line = "";
    int lineNum = 0;
    while (getline(file, line)) {
        lineNum++;
        string cleaned = trimSpaces(line);
        if (cleaned.empty()) continue;

        string fields[MAX_FIELDS];
        int count = splitLine(cleaned, fields, MAX_FIELDS);
        if (count != 3) {
            rep.skipped++;
            rep.logs.push_back("permissions.txt Line " + to_string(lineNum) + " skipped: wrong number of fields.");
            continue;
        }
        Role role = GUEST;
        Resource res = PUBLIC_NOTICES;
        if (!textToRole(fields[0], role) || !textToResource(fields[1], res)) {
            rep.skipped++;
            rep.logs.push_back("permissions.txt Line " + to_string(lineNum) + " skipped: unknown role or resource.");
            continue;
        }
        if (fields[2] != "0" && fields[2] != "1") {
            rep.skipped++;
            rep.logs.push_back("permissions.txt Line " + to_string(lineNum) + " skipped: permission value must be 0 or 1 (got '" + fields[2] + "').");
            continue;
        }
        int rIdx = static_cast<int>(role);
        int cIdx = static_cast<int>(res);
        if (rIdx >= 0 && rIdx < NUM_ROLES && cIdx >= 0 && cIdx < NUM_RESOURCES) {
            permissions[rIdx][cIdx] = (fields[2] == "1") ? 1 : 0;
            rep.loaded++;
        }
    }
    rep.logs.push_back("permissions.txt: " + to_string(rep.loaded) + " loaded, " + to_string(rep.skipped) + " skipped.");
    return rep;
}

LoadReport loadRequests(const string& filePath, vector<AccessRequest>& requests) {
    LoadReport rep = {"requests.txt", 0, 0, {}};
    requests.clear();
    ifstream file(filePath.c_str());
    if (!file.is_open()) {
        rep.logs.push_back("Cannot open " + filePath + ". Skipping.");
        return rep;
    }
    string line = "";
    int lineNum = 0;
    while (getline(file, line)) {
        lineNum++;
        string cleaned = trimSpaces(line);
        if (cleaned.empty()) continue;

        string fields[MAX_FIELDS];
        int count = splitLine(cleaned, fields, MAX_FIELDS);
        if (count != 3) {
            rep.skipped++;
            rep.logs.push_back("requests.txt Line " + to_string(lineNum) + " skipped: wrong number of fields.");
            continue;
        }
        int secs = 0;
        if (!parseTimeToSeconds(fields[0], secs)) {
            rep.skipped++;
            rep.logs.push_back("requests.txt Line " + to_string(lineNum) + " skipped: invalid time '" + fields[0] + "'.");
            continue;
        }
        int uid = 0;
        if (!parseNonNegativeInt(fields[1], uid) || uid <= 0) {
            rep.skipped++;
            rep.logs.push_back("requests.txt Line " + to_string(lineNum) + " skipped: invalid user ID.");
            continue;
        }
        Resource res = PUBLIC_NOTICES;
        if (!textToResource(fields[2], res)) {
            rep.skipped++;
            rep.logs.push_back("requests.txt Line " + to_string(lineNum) + " skipped: unknown resource '" + fields[2] + "'.");
            continue;
        }
        AccessRequest req = {secs, uid, res, DENIED};
        requests.push_back(req);
        rep.loaded++;
    }
    rep.logs.push_back("requests.txt: " + to_string(rep.loaded) + " loaded, " + to_string(rep.skipped) + " skipped.");
    return rep;
}

LoadReport loadRules(const string& filePath, vector<Rule>& rules) {
    LoadReport rep = {"rules.txt", 0, 0, {}};
    rules.clear();
    ifstream file(filePath.c_str());
    if (!file.is_open()) {
        rep.logs.push_back("Cannot open " + filePath + ". Skipping.");
        return rep;
    }
    string line = "";
    int lineNum = 0;
    while (getline(file, line)) {
        lineNum++;
        string cleaned = trimSpaces(line);
        if (cleaned.empty()) continue;

        istringstream iss(cleaned);
        string name = "", n1s = "", n2s = "", sevStr = "", extra = "";
        if (!(iss >> name >> n1s >> n2s >> sevStr) || (iss >> extra)) {
            rep.skipped++;
            rep.logs.push_back("rules.txt Line " + to_string(lineNum) + " skipped: expected 4 space-separated fields.");
            continue;
        }
        if (name != "REPEATED_DENIALS" && name != "PRIVILEGE_PROBING" && name != "OFF_HOURS") {
            rep.skipped++;
            rep.logs.push_back("rules.txt Line " + to_string(lineNum) + " skipped: unknown rule '" + name + "'.");
            continue;
        }
        int n1 = 0, n2 = 0;
        if (!parseNonNegativeInt(n1s, n1) || !parseNonNegativeInt(n2s, n2)) {
            rep.skipped++;
            rep.logs.push_back("rules.txt Line " + to_string(lineNum) + " skipped: invalid numeric parameters.");
            continue;
        }
        Severity sev = LOW;
        if (!textToSeverity(sevStr, sev)) {
            rep.skipped++;
            rep.logs.push_back("rules.txt Line " + to_string(lineNum) + " skipped: unknown severity '" + sevStr + "'.");
            continue;
        }
        Rule r = {name, n1, n2, sev};
        rules.push_back(r);
        rep.loaded++;
    }
    rep.logs.push_back("rules.txt: " + to_string(rep.loaded) + " loaded, " + to_string(rep.skipped) + " skipped.");
    return rep;
}

bool saveLockedUsers(const string& filePath, const vector<int>& lockedIds) {
    ofstream out(filePath.c_str());
    if (!out.is_open()) return false;
    for (size_t i = 0; i < lockedIds.size(); i++) {
        out << lockedIds[i] << "\n";
    }
    return true;
}

// ===== RBAC & DETECTION ENGINE (MEMBERS 2 & 3) =====
Decision checkAccess(Role role, Resource res, const int permissions[NUM_ROLES][NUM_RESOURCES], string& reason) {
    int r = static_cast<int>(role);
    int c = static_cast<int>(res);
    if (r < 0 || r >= NUM_ROLES || c < 0 || c >= NUM_RESOURCES) {
        reason = "Out-of-range role or resource.";
        return DENIED;
    }
    if (permissions[r][c] == 1) {
        reason = roleToText(role) + " has permission for " + resourceToText(res) + ".";
        return GRANTED;
    }
    reason = roleToText(role) + " has no permission for " + resourceToText(res) + ".";
    return DENIED;
}

bool hasAlertForRuleAndUser(const vector<Alert>& alerts, const string& ruleName, int userId) {
    for (size_t i = 0; i < alerts.size(); i++) {
        if (alerts[i].ruleName == ruleName && alerts[i].userId == userId) {
            return true;
        }
    }
    return false;
}

void runFullDetection(
    vector<User>& users,
    const int permissions[NUM_ROLES][NUM_RESOURCES],
    vector<AccessRequest>& requests,
    const vector<Rule>& rules,
    vector<Alert>& alerts,
    vector<int>& lockedIds
) {
    alerts.clear();
    lockedIds.clear();
    for (size_t i = 0; i < users.size(); i++) {
        users[i].failedCount = 0;
        users[i].riskScore = 0;
    }

    // Process each request in file order
    for (size_t i = 0; i < requests.size(); i++) {
        int dummyCmp = 0;
        int uIdx = linearSearchUserById(users, requests[i].userId, dummyCmp);
        if (uIdx == -1) {
            requests[i].decision = DENIED;
        } else {
            string reason = "";
            requests[i].decision = checkAccess(users[uIdx].role, requests[i].resource, permissions, reason);
            if (requests[i].decision == DENIED) {
                users[uIdx].failedCount++;
            }
        }

        // Evaluate rules at request i
        for (size_t r = 0; r < rules.size(); r++) {
            const Rule& rule = rules[r];
            int uid = requests[i].userId;
            if (hasAlertForRuleAndUser(alerts, rule.name, uid)) continue;

            if (rule.name == "REPEATED_DENIALS" && requests[i].decision == DENIED) {
                int windowStart = requests[i].timeSeconds - rule.number2;
                int denialCount = 0;
                for (size_t j = 0; j <= i; j++) {
                    if (requests[j].userId == uid &&
                        requests[j].decision == DENIED &&
                        requests[j].timeSeconds >= windowStart &&
                        requests[j].timeSeconds <= requests[i].timeSeconds) {
                        denialCount++;
                    }
                }
                if (denialCount >= rule.number1) {
                    Alert a = {
                        rule.name, uid, rule.severity, requests[i].timeSeconds,
                        to_string(denialCount) + " denials within " + to_string(rule.number2) + "s window"
                    };
                    alerts.push_back(a);
                }
            } else if (rule.name == "PRIVILEGE_PROBING" && requests[i].decision == DENIED) {
                int windowStart = requests[i].timeSeconds - rule.number2;
                bool seenRes[NUM_RESOURCES] = {false, false, false, false, false};
                int distinctCount = 0;
                for (size_t j = 0; j <= i; j++) {
                    if (requests[j].userId == uid &&
                        requests[j].decision == DENIED &&
                        requests[j].timeSeconds >= windowStart &&
                        requests[j].timeSeconds <= requests[i].timeSeconds) {
                        int resIdx = static_cast<int>(requests[j].resource);
                        if (resIdx >= 0 && resIdx < NUM_RESOURCES && !seenRes[resIdx]) {
                            seenRes[resIdx] = true;
                            distinctCount++;
                        }
                    }
                }
                if (distinctCount >= rule.number1) {
                    Alert a = {
                        rule.name, uid, rule.severity, requests[i].timeSeconds,
                        "Denied on " + to_string(distinctCount) + " distinct resources within " + to_string(rule.number2) + "s"
                    };
                    alerts.push_back(a);
                }
            } else if (rule.name == "OFF_HOURS") {
                int hour = requests[i].timeSeconds / SECONDS_PER_HOUR;
                if (isSensitiveResource(requests[i].resource) && hour >= rule.number1 && hour < rule.number2) {
                    Alert a = {
                        rule.name, uid, rule.severity, requests[i].timeSeconds,
                        "Sensitive resource " + resourceToText(requests[i].resource) + " requested at " + formatTime(requests[i].timeSeconds)
                    };
                    alerts.push_back(a);
                }
            }
        }
    }

    // Calculate risk scores
    for (size_t i = 0; i < alerts.size(); i++) {
        int dummyCmp = 0;
        int uIdx = linearSearchUserById(users, alerts[i].userId, dummyCmp);
        if (uIdx != -1) {
            users[uIdx].riskScore += severityPoints(alerts[i].severity);
        }
    }

    // Build sorted locked list
    for (size_t i = 0; i < users.size(); i++) {
        if (users[i].riskScore >= LOCK_THRESHOLD) {
            lockedIds.push_back(users[i].id);
        }
    }
    sortIntVectorAsc(lockedIds);
}

void buildHeatmap(const vector<AccessRequest>& requests, int heatmap[NUM_RESOURCES][NUM_TIME_BLOCKS], bool offHoursCell[NUM_RESOURCES][NUM_TIME_BLOCKS], const vector<Rule>& rules) {
    int offStart = 0, offEnd = 6;
    for (size_t r = 0; r < rules.size(); r++) {
        if (rules[r].name == "OFF_HOURS") {
            offStart = rules[r].number1;
            offEnd = rules[r].number2;
            break;
        }
    }
    for (int r = 0; r < NUM_RESOURCES; r++) {
        for (int b = 0; b < NUM_TIME_BLOCKS; b++) {
            heatmap[r][b] = 0;
            offHoursCell[r][b] = false;
        }
    }
    for (size_t i = 0; i < requests.size(); i++) {
        int resIdx = static_cast<int>(requests[i].resource);
        int hour = requests[i].timeSeconds / SECONDS_PER_HOUR;
        int block = hour / 4;
        if (resIdx >= 0 && resIdx < NUM_RESOURCES && block >= 0 && block < NUM_TIME_BLOCKS) {
            heatmap[resIdx][block]++;
            if (isSensitiveResource(requests[i].resource) && hour >= offStart && hour < offEnd) {
                offHoursCell[resIdx][block] = true;
            }
        }
    }
}

bool writeSecurityReport(
    const string& filePath,
    const vector<User>& users,
    const vector<AccessRequest>& requests,
    vector<Alert> alerts,
    const vector<int>& lockedIds,
    const int heatmap[NUM_RESOURCES][NUM_TIME_BLOCKS]
) {
    ofstream out(filePath.c_str());
    if (!out.is_open()) return false;

    int swaps = 0;
    sortAlerts(alerts, swaps);

    out << "====================================================================\n";
    out << "               VAULTIFY - OFFICIAL SECURITY REPORT\n";
    out << "====================================================================\n\n";

    out << "1. SUMMARY COUNTS\n";
    out << "--------------------------------------------------------------------\n";
    out << "Total Users       : " << users.size() << "\n";
    out << "Total Requests    : " << requests.size() << "\n";
    out << "Total Alerts      : " << alerts.size() << "\n";
    out << "Locked Users      : " << lockedIds.size() << "\n\n";

    out << "2. USER TABLE\n";
    out << "--------------------------------------------------------------------\n";
    out << left << setw(8) << "ID" << setw(22) << "NAME" << setw(12) << "ROLE"
        << setw(10) << "FAILED" << setw(8) << "RISK" << "LOCKED\n";
    for (size_t i = 0; i < users.size(); i++) {
        int steps = 0;
        bool isLocked = (binarySearchLockedId(lockedIds, users[i].id, steps) != -1);
        out << left << setw(8) << users[i].id << setw(22) << users[i].name
            << setw(12) << roleToText(users[i].role) << setw(10) << users[i].failedCount
            << setw(8) << users[i].riskScore << (isLocked ? "LOCKED" : "ACTIVE") << "\n";
    }
    out << "\n";

    out << "3. SORTED ALERTS (CRITICAL -> LOW, THEN TIME ASC)\n";
    out << "--------------------------------------------------------------------\n";
    if (alerts.empty()) {
        out << "No alerts detected.\n";
    } else {
        out << left << setw(10) << "SEVERITY" << setw(10) << "TIME" << setw(20) << "RULE"
            << setw(8) << "USER" << "REASON\n";
        for (size_t i = 0; i < alerts.size(); i++) {
            out << left << setw(10) << severityToText(alerts[i].severity)
                << setw(10) << formatTime(alerts[i].timeSeconds)
                << setw(20) << alerts[i].ruleName
                << setw(8) << alerts[i].userId
                << alerts[i].reason << "\n";
        }
    }
    out << "\n";

    out << "4. RISK TABLE (LOCK THRESHOLD = " << LOCK_THRESHOLD << ")\n";
    out << "--------------------------------------------------------------------\n";
    for (size_t i = 0; i < users.size(); i++) {
        out << left << setw(8) << users[i].id << setw(22) << users[i].name
            << "Score: " << setw(4) << users[i].riskScore
            << (users[i].riskScore >= LOCK_THRESHOLD ? "[AUTO-LOCKED]" : "[OK]") << "\n";
    }
    out << "\n";

    out << "5. LOCKED USERS (ASCENDING ID ORDER)\n";
    out << "--------------------------------------------------------------------\n";
    if (lockedIds.empty()) {
        out << "None.\n";
    } else {
        for (size_t i = 0; i < lockedIds.size(); i++) {
            out << "User ID: " << lockedIds[i] << "\n";
        }
    }
    out << "\n";

    out << "6. ACCESS HEATMAP (5 RESOURCES x 6 FOUR-HOUR BLOCKS)\n";
    out << "--------------------------------------------------------------------\n";
    out << left << setw(22) << "RESOURCE"
        << right << setw(7) << "00-03" << setw(7) << "04-07" << setw(7) << "08-11"
        << setw(7) << "12-15" << setw(7) << "16-19" << setw(7) << "20-23" << "\n";
    for (int r = 0; r < NUM_RESOURCES; r++) {
        out << left << setw(22) << resourceToText(static_cast<Resource>(r));
        for (int b = 0; b < NUM_TIME_BLOCKS; b++) {
            out << right << setw(7) << heatmap[r][b];
        }
        out << "\n";
    }
    return true;
}

// ===== JSON SERIALIZERS =====
void printUsersJson(const vector<User>& users, const vector<int>& lockedIds) {
    cout << "[";
    for (size_t i = 0; i < users.size(); i++) {
        int steps = 0;
        bool locked = (binarySearchLockedId(lockedIds, users[i].id, steps) != -1);
        if (i > 0) cout << ",";
        cout << "{\"id\":" << users[i].id
             << ",\"name\":\"" << escapeJson(users[i].name) << "\""
             << ",\"role\":\"" << roleToText(users[i].role) << "\""
             << ",\"failedCount\":" << users[i].failedCount
             << ",\"riskScore\":" << users[i].riskScore
             << ",\"locked\":" << (locked ? "true" : "false") << "}";
    }
    cout << "]";
}

void printAlertsJson(const vector<Alert>& alerts) {
    cout << "[";
    for (size_t i = 0; i < alerts.size(); i++) {
        if (i > 0) cout << ",";
        cout << "{\"ruleName\":\"" << escapeJson(alerts[i].ruleName) << "\""
             << ",\"userId\":" << alerts[i].userId
             << ",\"severity\":\"" << severityToText(alerts[i].severity) << "\""
             << ",\"points\":" << severityPoints(alerts[i].severity)
             << ",\"timeSeconds\":" << alerts[i].timeSeconds
             << ",\"time\":\"" << formatTime(alerts[i].timeSeconds) << "\""
             << ",\"reason\":\"" << escapeJson(alerts[i].reason) << "\"}";
    }
    cout << "]";
}

void printPermissionsJson(const int permissions[NUM_ROLES][NUM_RESOURCES]) {
    cout << "[";
    for (int r = 0; r < NUM_ROLES; r++) {
        if (r > 0) cout << ",";
        cout << "[";
        for (int c = 0; c < NUM_RESOURCES; c++) {
            if (c > 0) cout << ",";
            cout << permissions[r][c];
        }
        cout << "]";
    }
    cout << "]";
}

void printLockedIdsJson(const vector<int>& lockedIds) {
    cout << "[";
    for (size_t i = 0; i < lockedIds.size(); i++) {
        if (i > 0) cout << ",";
        cout << lockedIds[i];
    }
    cout << "]";
}

// ===== MAIN CLI ENTRY POINT =====
int main(int argc, char* argv[]) {
    if (argc < 3) {
        cout << "{\"ok\":false,\"error\":\"Usage: vaultify.exe <dataDir> <command> [args...]\"}\n";
        return 1;
    }

    string dataDir = argv[1];
    string cmd = argv[2];

    string usersPath = dataDir + "/users.txt";
    string permsPath = dataDir + "/permissions.txt";
    string reqsPath = dataDir + "/requests.txt";
    string rulesPath = dataDir + "/rules.txt";
    string lockedPath = dataDir + "/locked_users.txt";
    string historyPath = dataDir + "/access_history.txt";
    string reportPath = dataDir + "/security_report.txt";

    vector<User> users;
    vector<AccessRequest> requests;
    vector<Alert> alerts;
    vector<Rule> rules;
    vector<int> lockedIds;
    int permissions[NUM_ROLES][NUM_RESOURCES];

    LoadReport rUsers = loadUsers(usersPath, users);
    LoadReport rPerms = loadPermissions(permsPath, permissions);
    LoadReport rReqs = loadRequests(reqsPath, requests);
    LoadReport rRules = loadRules(rulesPath, rules);

    if (cmd == "load") {
        cout << "{\"ok\":true,\"summary\":[";
        LoadReport reps[4] = {rUsers, rPerms, rReqs, rRules};
        for (int i = 0; i < 4; i++) {
            if (i > 0) cout << ",";
            cout << "{\"file\":\"" << reps[i].fileName << "\",\"loaded\":" << reps[i].loaded
                 << ",\"skipped\":" << reps[i].skipped << "}";
        }
        cout << "],\"logs\":[";
        bool firstLog = true;
        for (int i = 0; i < 4; i++) {
            for (size_t j = 0; j < reps[i].logs.size(); j++) {
                if (!firstLog) cout << ",";
                firstLog = false;
                cout << "\"" << escapeJson(reps[i].logs[j]) << "\"";
            }
        }
        cout << "],\"users\":";
        printUsersJson(users, lockedIds);
        cout << ",\"permissions\":";
        printPermissionsJson(permissions);
        cout << ",\"requestCount\":" << requests.size()
             << ",\"ruleCount\":" << rules.size() << "}\n";
        return 0;
    }

    if (cmd == "register" && argc >= 6) {
        int id = 0;
        if (!parseNonNegativeInt(argv[3], id) || id <= 0) {
            cout << "{\"ok\":false,\"error\":\"Invalid positive User ID.\"}\n";
            return 0;
        }
        string name = trimSpaces(argv[4]);
        if (name.empty() || static_cast<int>(name.size()) > MAX_NAME_LENGTH || name.find(',') != string::npos) {
            cout << "{\"ok\":false,\"error\":\"Invalid name (non-empty, max 30 chars, no commas).\"}\n";
            return 0;
        }
        Role role = GUEST;
        if (!textToRole(argv[5], role)) {
            cout << "{\"ok\":false,\"error\":\"Unknown role.\"}\n";
            return 0;
        }
        int cmp = 0;
        if (linearSearchUserById(users, id, cmp) != -1) {
            cout << "{\"ok\":false,\"error\":\"Duplicate User ID already exists.\"}\n";
            return 0;
        }
        ofstream out(usersPath.c_str(), ios::app);
        if (!out.is_open()) {
            cout << "{\"ok\":false,\"error\":\"Cannot open users.txt for writing.\"}\n";
            return 0;
        }
        out << "\n" << id << "," << name << "," << roleToText(role);
        out.close();
        User u = {id, name, role, 0, 0};
        users.push_back(u);
        cout << "{\"ok\":true,\"message\":\"Registered user " << id << " (" << escapeJson(name) << ") as " << roleToText(role) << ".\",\"users\":";
        printUsersJson(users, lockedIds);
        cout << "}\n";
        return 0;
    }

    if (cmd == "changerole" && argc >= 5) {
        int id = 0;
        if (!parseNonNegativeInt(argv[3], id) || id <= 0) {
            cout << "{\"ok\":false,\"error\":\"Invalid User ID.\"}\n";
            return 0;
        }
        Role newRole = GUEST;
        if (!textToRole(argv[4], newRole)) {
            cout << "{\"ok\":false,\"error\":\"Invalid role.\"}\n";
            return 0;
        }
        int cmp = 0;
        int idx = linearSearchUserById(users, id, cmp);
        if (idx == -1) {
            cout << "{\"ok\":false,\"error\":\"User ID not found.\"}\n";
            return 0;
        }
        users[idx].role = newRole;
        ofstream out(usersPath.c_str());
        if (!out.is_open()) {
            cout << "{\"ok\":false,\"error\":\"Cannot rewrite users.txt.\"}\n";
            return 0;
        }
        for (size_t i = 0; i < users.size(); i++) {
            out << users[i].id << "," << users[i].name << "," << roleToText(users[i].role) << "\n";
        }
        out.close();
        cout << "{\"ok\":true,\"message\":\"Updated user " << id << " role to " << roleToText(newRole) << ".\",\"users\":";
        printUsersJson(users, lockedIds);
        cout << "}\n";
        return 0;
    }

    if (cmd == "check" && argc >= 5) {
        int id = 0;
        if (!parseNonNegativeInt(argv[3], id) || id <= 0) {
            cout << "{\"ok\":false,\"error\":\"Invalid User ID.\"}\n";
            return 0;
        }
        Resource res = PUBLIC_NOTICES;
        if (!textToResource(argv[4], res)) {
            cout << "{\"ok\":false,\"error\":\"Unknown resource.\"}\n";
            return 0;
        }
        int cmp = 0;
        int idx = linearSearchUserById(users, id, cmp);
        if (idx == -1) {
            cout << "{\"ok\":false,\"error\":\"User ID not found.\"}\n";
            return 0;
        }
        string reason = "";
        Decision dec = checkAccess(users[idx].role, res, permissions, reason);
        string decStr = (dec == GRANTED) ? "GRANTED" : "DENIED";

        ofstream hist(historyPath.c_str(), ios::app);
        if (hist.is_open()) {
            hist << users[idx].id << "," << users[idx].name << "," << roleToText(users[idx].role)
                 << "," << resourceToText(res) << "," << decStr << "," << reason << "\n";
            hist.close();
        }
        cout << "{\"ok\":true,\"userId\":" << users[idx].id
             << ",\"userName\":\"" << escapeJson(users[idx].name) << "\""
             << ",\"role\":\"" << roleToText(users[idx].role) << "\""
             << ",\"resource\":\"" << resourceToText(res) << "\""
             << ",\"decision\":\"" << decStr << "\""
             << ",\"reason\":\"" << escapeJson(reason) << "\"}\n";
        return 0;
    }

    if (cmd == "detect") {
        runFullDetection(users, permissions, requests, rules, alerts, lockedIds);
        int swaps = 0;
        sortAlerts(alerts, swaps);
        bool saved = saveLockedUsers(lockedPath, lockedIds);
        cout << "{\"ok\":true,\"lockedSaved\":" << (saved ? "true" : "false")
             << ",\"users\":";
        printUsersJson(users, lockedIds);
        cout << ",\"alerts\":";
        printAlertsJson(alerts);
        cout << ",\"lockedIds\":";
        printLockedIdsJson(lockedIds);
        cout << ",\"requestCount\":" << requests.size() << "}\n";
        return 0;
    }

    if (cmd == "search_id" && argc >= 4) {
        runFullDetection(users, permissions, requests, rules, alerts, lockedIds);
        int id = 0;
        if (!parseNonNegativeInt(argv[3], id) || id <= 0) {
            cout << "{\"ok\":false,\"error\":\"Invalid User ID.\"}\n";
            return 0;
        }
        int cmp = 0;
        int idx = linearSearchUserById(users, id, cmp);
        cout << "{\"ok\":true,\"algorithm\":\"Linear Search (Hand-Written C++)\",\"comparisons\":" << cmp << ",\"index\":" << idx << ",\"matches\":";
        vector<User> found;
        if (idx != -1) found.push_back(users[idx]);
        printUsersJson(found, lockedIds);
        cout << "}\n";
        return 0;
    }

    if (cmd == "search_name" && argc >= 4) {
        runFullDetection(users, permissions, requests, rules, alerts, lockedIds);
        int cmp = 0;
        vector<int> idxs = linearSearchUsersByName(users, argv[3], cmp);
        vector<User> found;
        for (size_t i = 0; i < idxs.size(); i++) found.push_back(users[idxs[i]]);
        cout << "{\"ok\":true,\"algorithm\":\"Linear Search by Name (Hand-Written C++)\",\"comparisons\":" << cmp << ",\"matches\":";
        printUsersJson(found, lockedIds);
        cout << "}\n";
        return 0;
    }

    if (cmd == "search_locked" && argc >= 4) {
        runFullDetection(users, permissions, requests, rules, alerts, lockedIds);
        int id = 0;
        if (!parseNonNegativeInt(argv[3], id) || id <= 0) {
            cout << "{\"ok\":false,\"error\":\"Invalid User ID.\"}\n";
            return 0;
        }
        int steps = 0;
        int idx = binarySearchLockedId(lockedIds, id, steps);
        cout << "{\"ok\":true,\"algorithm\":\"Binary Search on Sorted Locked IDs (Hand-Written C++)\",\"steps\":" << steps
             << ",\"index\":" << idx << ",\"isLocked\":" << (idx != -1 ? "true" : "false")
             << ",\"lockedIds\":";
        printLockedIdsJson(lockedIds);
        cout << "}\n";
        return 0;
    }

    if (cmd == "sort_users" && argc >= 4) {
        runFullDetection(users, permissions, requests, rules, alerts, lockedIds);
        string key = argv[3];
        int swaps = 0;
        sortUsers(users, key, swaps);
        cout << "{\"ok\":true,\"algorithm\":\"Bubble Sort (Hand-Written C++)\",\"key\":\"" << escapeJson(key)
             << "\",\"swaps\":" << swaps << ",\"users\":";
        printUsersJson(users, lockedIds);
        cout << "}\n";
        return 0;
    }

    if (cmd == "sort_alerts") {
        runFullDetection(users, permissions, requests, rules, alerts, lockedIds);
        int swaps = 0;
        sortAlerts(alerts, swaps);
        cout << "{\"ok\":true,\"algorithm\":\"Bubble Sort by Severity DESC then Time ASC (Hand-Written C++)\",\"swaps\":" << swaps
             << ",\"alerts\":";
        printAlertsJson(alerts);
        cout << "}\n";
        return 0;
    }

    if (cmd == "heatmap") {
        int heatmap[NUM_RESOURCES][NUM_TIME_BLOCKS];
        bool offHours[NUM_RESOURCES][NUM_TIME_BLOCKS];
        buildHeatmap(requests, heatmap, offHours, rules);
        cout << "{\"ok\":true,\"resources\":[\"PUBLIC_NOTICES\",\"GENERAL_DOCS\",\"EMPLOYEE_RECORDS\",\"FINANCIAL_REPORTS\",\"SYSTEM_SETTINGS\"],"
             << "\"blocks\":[\"00-03\",\"04-07\",\"08-11\",\"12-15\",\"16-19\",\"20-23\"],\"matrix\":[";
        for (int r = 0; r < NUM_RESOURCES; r++) {
            if (r > 0) cout << ",";
            cout << "[";
            for (int b = 0; b < NUM_TIME_BLOCKS; b++) {
                if (b > 0) cout << ",";
                cout << heatmap[r][b];
            }
            cout << "]";
        }
        cout << "],\"offHours\":[";
        for (int r = 0; r < NUM_RESOURCES; r++) {
            if (r > 0) cout << ",";
            cout << "[";
            for (int b = 0; b < NUM_TIME_BLOCKS; b++) {
                if (b > 0) cout << ",";
                cout << (offHours[r][b] ? "true" : "false");
            }
            cout << "]";
        }
        cout << "]}\n";
        return 0;
    }

    if (cmd == "report") {
        runFullDetection(users, permissions, requests, rules, alerts, lockedIds);
        saveLockedUsers(lockedPath, lockedIds);
        int heatmap[NUM_RESOURCES][NUM_TIME_BLOCKS];
        bool offHours[NUM_RESOURCES][NUM_TIME_BLOCKS];
        buildHeatmap(requests, heatmap, offHours, rules);
        bool ok = writeSecurityReport(reportPath, users, requests, alerts, lockedIds, heatmap);
        cout << "{\"ok\":" << (ok ? "true" : "false") << ",\"path\":\"" << escapeJson(reportPath) << "\"}\n";
        return 0;
    }

    cout << "{\"ok\":false,\"error\":\"Unknown command: " << escapeJson(cmd) << "\"}\n";
    return 1;
}
