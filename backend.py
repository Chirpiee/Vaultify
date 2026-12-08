import os
from datetime import datetime
from enum import Enum
from dataclasses import dataclass

# R7: Enums for Role and all 14 Screens
class Role(Enum):
    ADMIN = 0
    MANAGER = 1
    EMPLOYEE = 2
    GUEST = 3

class Screen(Enum):
    DASHBOARD = 0
    LOAD_DATA = 1
    USERS = 2
    REGISTER_USER = 3
    CHANGE_ROLE = 4
    CHECK_ACCESS = 5
    PERMISSION_MATRIX = 6
    ACCESS_HISTORY = 7
    SEARCH = 8
    SORT = 9
    ALERTS = 10
    REPORTS = 11
    ABOUT = 12
    LOGOUT = 13

# R7: Struct-equivalent dataclasses
@dataclass
class User:
    user_id: str
    username: str
    password_enc: str
    role: Role
    failed_attempts: int = 0
    locked: bool = False

@dataclass
class AccessRecord:
    timestamp: str
    username: str
    resource: str
    granted: bool

# --- Cryptography (Caesar Cipher) ---

def caesar_encrypt(text: str, shift: int = 3) -> str:
    """Scrambles plain text using a custom Caesar cipher."""
    result = []
    for ch in text:
        if 'a' <= ch <= 'z':
            result.append(chr((ord(ch) - ord('a') + shift) % 26 + ord('a')))
        elif 'A' <= ch <= 'Z':
            result.append(chr((ord(ch) - ord('A') + shift) % 26 + ord('A')))
        elif '0' <= ch <= '9':
            result.append(chr((ord(ch) - ord('0') + shift) % 10 + ord('0')))
        else:
            result.append(ch)
    return "".join(result)

def caesar_decrypt(text: str, shift: int = 3) -> str:
    """Reverses the Caesar cipher to verify login credentials."""
    result = []
    for ch in text:
        if 'a' <= ch <= 'z':
            result.append(chr((ord(ch) - ord('a') - shift) % 26 + ord('a')))
        elif 'A' <= ch <= 'Z':
            result.append(chr((ord(ch) - ord('A') - shift) % 26 + ord('A')))
        elif '0' <= ch <= '9':
            result.append(chr((ord(ch) - ord('0') - shift) % 10 + ord('0')))
        else:
            result.append(ch)
    return "".join(result)

# --- Main Backend State & Algorithms ---

class VaultifySystem:
    def __init__(self):
        self.users: list[User] = []
        self.resources: list[str] = []
        # R3: 2-D permission matrix (4 roles x N resources)
        self.permission_matrix: list[list[int]] = [[0] * 5 for _ in range(4)]
        # R3: 1-D array of denied counts per role
        self.denied_per_role: list[int] = [0, 0, 0, 0]
        self.history: list[AccessRecord] = []
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)

    def load_users(self, filepath: str = "data/users.txt") -> tuple[int, int]:
        """R5: Loads users from file, skipping malformed lines and counting them."""
        if not os.path.exists(filepath):
            return (0, 0)
        loaded_users = []
        loaded, skipped = 0, 0
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split(",")]
                if len(parts) != 5:
                    skipped += 1
                    continue
                uid, uname, pwd_enc, role_str, fails_str = parts
                if role_str not in Role.__members__ or not fails_str.isdigit():
                    skipped += 1
                    continue
                loaded_users.append(User(uid, uname, pwd_enc, Role[role_str], int(fails_str)))
                loaded += 1
        self.users = loaded_users
        self.recalculate_denied_per_role()
        return (loaded, skipped)

    def save_users(self, filepath: str = "data/users.txt") -> None:
        """Persists all users back to users.txt."""
        with open(filepath, "w", encoding="utf-8") as f:
            for u in self.users:
                f.write(f"{u.user_id},{u.username},{u.password_enc},{u.role.name},{u.failed_attempts}\n")

    def load_permissions(self, filepath: str = "data/permissions.txt") -> tuple[int, int]:
        """R5: Loads resources and populates the 2-D permission matrix."""
        if not os.path.exists(filepath):
            return (0, 0)
        res_list = []
        matrix_cols = []
        loaded, skipped = 0, 0
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split(",")]
                if len(parts) != 5 or not all(p in ("0", "1") for p in parts[1:]):
                    skipped += 1
                    continue
                res_list.append(parts[0])
                matrix_cols.append([int(x) for x in parts[1:]])
                loaded += 1
        if loaded > 0:
            self.resources = res_list
            # Transpose into 4 roles x N resources
            self.permission_matrix = [[matrix_cols[c][r] for c in range(loaded)] for r in range(4)]
        return (loaded, skipped)

    def recalculate_denied_per_role(self) -> None:
        """R3 & R8: Updates 1-D array of failed attempts per role with bounds checks."""
        self.denied_per_role = [0, 0, 0, 0]
        for u in self.users:
            idx = u.role.value
            if 0 <= idx < len(self.denied_per_role):
                self.denied_per_role[idx] += u.failed_attempts

    def authenticate(self, username: str, plain_password: str) -> tuple[User | None, str]:
        """Simulates login with Caesar cipher check and 3-attempt lockout."""
        for u in self.users:
            if u.username.lower() == username.strip().lower():
                if u.locked:
                    return (None, "ACCOUNT LOCKED (3 failed attempts)")
                if caesar_decrypt(u.password_enc) == plain_password:
                    return (u, "SUCCESS")
                else:
                    u.failed_attempts += 1
                    self.recalculate_denied_per_role()
                    if u.failed_attempts >= 3:
                        u.locked = True
                        return (None, "Wrong password! Account now LOCKED.")
                    return (None, f"Wrong password ({u.failed_attempts}/3 attempts)")
        return (None, "User not found")

    def register_user(self, uid: str, username: str, password: str, role: Role) -> tuple[bool, str]:
        """Registers a new user after checking unique ID and valid inputs."""
        uid, username = uid.strip(), username.strip()
        if not uid or not username or not password:
            return (False, "All fields are required.")
        for u in self.users:
            if u.user_id.lower() == uid.lower():
                return (False, f"ID '{uid}' already exists.")
            if u.username.lower() == username.lower():
                return (False, f"Username '{username}' already taken.")
        new_user = User(uid, username, caesar_encrypt(password), role, 0)
        self.users.append(new_user)
        self.save_users()
        return (True, f"Registered {username} ({role.name})!")

    def change_role(self, user_idx: int, new_role: Role) -> bool:
        """R8: Safely updates a user's role with bounds check."""
        if 0 <= user_idx < len(self.users):
            self.users[user_idx].role = new_role
            self.recalculate_denied_per_role()
            self.save_users()
            return True
        return False

    def check_access(self, user_idx: int, res_idx: int) -> tuple[bool, str]:
        """Checks 2-D permission matrix, logs history, and updates failed attempts."""
        if not (0 <= user_idx < len(self.users)) or not (0 <= res_idx < len(self.resources)):
            return (False, "Invalid selection")
        user = self.users[user_idx]
        resource = self.resources[res_idx]
        r_idx = user.role.value
        # R8: Bounds check on 2-D matrix
        allowed = False
        if 0 <= r_idx < len(self.permission_matrix) and 0 <= res_idx < len(self.permission_matrix[r_idx]):
            allowed = (self.permission_matrix[r_idx][res_idx] == 1)

        if not allowed:
            user.failed_attempts += 1
            self.recalculate_denied_per_role()
            self.save_users()

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rec = AccessRecord(now_str, user.username, resource, allowed)
        self.history.insert(0, rec)
        with open("data/access_history.txt", "a", encoding="utf-8") as f:
            status = "GRANTED" if allowed else "DENIED"
            f.write(f"{now_str} | {user.username} | {resource} | {status}\n")

        return (allowed, f"{user.username} -> {resource}")

    # --- R4: Manual Search & Sort Algorithms ---

    def linear_search(self, query: str) -> list[User]:
        """R4: Manual linear search by ID or username."""
        q = query.strip().lower()
        if not q:
            return list(self.users)
        matches = []
        for i in range(len(self.users)):
            u = self.users[i]
            if q in u.user_id.lower() or q in u.username.lower():
                matches.append(u)
        return matches

    def insertion_sort(self, mode: str) -> None:
        """R4: Manual insertion sort by 'id', 'role', or 'failed'."""
        n = len(self.users)
        for i in range(1, n):
            key_user = self.users[i]
            j = i - 1
            while j >= 0:
                curr = self.users[j]
                should_move = False
                if mode == "id":
                    should_move = curr.user_id.lower() > key_user.user_id.lower()
                elif mode == "role":
                    should_move = curr.role.value > key_user.role.value
                elif mode == "failed":
                    should_move = curr.failed_attempts < key_user.failed_attempts
                if should_move:
                    self.users[j + 1] = self.users[j]
                    j -= 1
                else:
                    break
            self.users[j + 1] = key_user

    def binary_search_by_id(self, target_id: str) -> User | None:
        """R4: Sorts by ID first, then performs manual binary search."""
        self.insertion_sort("id")
        target = target_id.strip().lower()
        low, high = 0, len(self.users) - 1
        while low <= high:
            mid = (low + high) // 2
            mid_id = self.users[mid].user_id.lower()
            if mid_id == target:
                return self.users[mid]
            elif mid_id < target:
                low = mid + 1
            else:
                high = mid - 1
        return None

    def export_security_report(self, filepath: str = "data/security_report.txt") -> str:
        """R5: Exports summary report and flagged accounts."""
        flagged = [u for u in self.users if u.failed_attempts >= 5]
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("=== VAULTIFY SECURITY REPORT ===\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Users: {len(self.users)}\n")
            f.write(f"Total Access Checks Logged: {len(self.history)}\n\n")
            f.write("Denied Attempts by Role:\n")
            for r in Role:
                f.write(f"  - {r.name}: {self.denied_per_role[r.value]}\n")
            f.write("\nFlagged Accounts (5+ Failed Attempts):\n")
            for u in flagged:
                f.write(f"  * {u.user_id} ({u.username}) - {u.role.name}: {u.failed_attempts} denials\n")
        return f"Exported to {filepath}"
    