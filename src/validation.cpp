#include "../include/vaultify.h"
#include <iostream>
#include <climits>

// Purpose: Removes spaces, tabs, and newlines from the start and end of text.
// Inputs: text - raw string.
// Result: Returns trimmed string.
std::string trimSpaces(const std::string& text) {
    int start = 0;
    int end = (int)text.length() - 1;

    while (start <= end && (text[start] == ' ' || text[start] == '\t' || text[start] == '\r' || text[start] == '\n')) {
        start++;
    }
    while (end >= start && (text[end] == ' ' || text[end] == '\t' || text[end] == '\r' || text[end] == '\n')) {
        end--;
    }

    if (start > end) {
        return "";
    }
    return text.substr(start, end - start + 1);
}

// Purpose: Checks if a string is a valid whole number between minVal and maxVal.
// Inputs: text - input string; minVal/maxVal - allowed range; result - converted number.
// Result: Returns true if valid, false otherwise.
bool isValidInteger(const std::string& text, int minVal, int maxVal, int& result) {
    std::string clean = trimSpaces(text);
    if (clean.empty() || (int)clean.length() > MAX_INPUT_LENGTH) {
        return false;
    }

    long long number = 0;
    for (int i = 0; i < (int)clean.length(); i++) {
        if (clean[i] < '0' || clean[i] > '9') {
            return false;
        }
        number = number * 10 + (clean[i] - '0');
        if (number > maxVal || number > INT_MAX) {
            return false;
        }
    }

    if (number < minVal) {
        return false;
    }

    result = (int)number;
    return true;
}

// Purpose: Checks that text is not empty, not too long, and has no commas.
// Inputs: text - input string; maxLen - max allowed length; result - trimmed text.
// Result: Returns true if valid, false otherwise.
bool isValidText(const std::string& text, int maxLen, std::string& result) {
    std::string clean = trimSpaces(text);
    if (clean.empty() || (int)clean.length() > maxLen) {
        return false;
    }
    if (clean.find(',') != std::string::npos) {
        return false;
    }
    result = clean;
    return true;
}

// Purpose: Keeps asking the user until a valid integer in range is entered.
// Inputs: prompt - text shown to user; minVal/maxVal - range; result - output number.
// Result: Returns true if valid, false if input stream ends.
bool readInteger(const std::string& prompt, int minVal, int maxVal, int& result) {
    std::string line = "";
    while (true) {
        std::cout << prompt;
        if (!std::getline(std::cin, line)) {
            return false;
        }
        if (isValidInteger(line, minVal, maxVal, result)) {
            return true;
        }
        std::cout << "Invalid input. Enter a whole number between " << minVal << " and " << maxVal << ".\n";
    }
}

// Purpose: Keeps asking the user until valid non-empty text is entered.
// Inputs: prompt - text shown to user; maxLen - max length; result - output string.
// Result: Returns true if valid, false if input stream ends.
bool readNonEmptyText(const std::string& prompt, int maxLen, std::string& result) {
    std::string line = "";
    while (true) {
        std::cout << prompt;
        if (!std::getline(std::cin, line)) {
            return false;
        }
        if (isValidText(line, maxLen, result)) {
            return true;
        }
        std::cout << "Invalid input. Enter text up to " << maxLen << " characters (no commas).\n";
    }
}

// Purpose: Converts "HH:MM:SS" into total seconds since midnight.
// Inputs: timeStr - time string; secondsOut - output seconds (0 to 86399).
// Result: Returns true if valid, false otherwise.
bool parseTimeToSeconds(const std::string& timeStr, int& secondsOut) {
    std::string clean = trimSpaces(timeStr);
    if (clean.length() != 8 || clean[2] != ':' || clean[5] != ':') {
        return false;
    }

    for (int i = 0; i < 8; i++) {
        if (i == 2 || i == 5) {
            continue;
        }
        if (clean[i] < '0' || clean[i] > '9') {
            return false;
        }
    }

    int hours = (clean[0] - '0') * 10 + (clean[1] - '0');
    int minutes = (clean[3] - '0') * 10 + (clean[4] - '0');
    int seconds = (clean[6] - '0') * 10 + (clean[7] - '0');

    if (hours > 23 || minutes > 59 || seconds > 59) {
        return false;
    }

    secondsOut = hours * SECONDS_PER_HOUR + minutes * 60 + seconds;
    return secondsOut >= 0 && secondsOut < SECONDS_PER_DAY;
}

// Purpose: Splits a comma-separated line into trimmed pieces inside fields[].
// Inputs: line - CSV line; fields - output array; maxFields - size of fields[].
// Result: Returns total number of fields found.
int splitLine(const std::string& line, std::string fields[], int maxFields) {
    int count = 0;
    int start = 0;

    for (int i = 0; i <= (int)line.length(); i++) {
        if (i == (int)line.length() || line[i] == ',') {
            if (count < maxFields) {
                fields[count] = trimSpaces(line.substr(start, i - start));
            }
            count++;
            start = i + 1;
        }
    }
    return count;
}