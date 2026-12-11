import ctypes
import os
from datetime import datetime
from enum import Enum
from dataclasses import dataclass

# --- C++ Backend Bridge (Member 4 DLL via ctypes) ---

class _CUser(ctypes.Structure):
    _fields_ = [
        ("id", ctypes.c_int),
        ("name", ctypes.c_char_p),
        ("role", ctypes.c_int),
        ("failedCount", ctypes.c_int),
        ("riskScore", ctypes.c_int),
    ]


class _CAlert(ctypes.Structure):
    _fields_ = [
        ("ruleName", ctypes.c_char_p),
        ("userId", ctypes.c_int),
        ("severity", ctypes.c_int),
        ("time", ctypes.c_int),
        ("reason", ctypes.c_char_p),
    ]


def _load_cpp_backend():
    """Loads vaultify_backend.dll if present and binds strict ctypes signatures."""
    dll_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vaultify_backend.dll")
    if not os.path.exists(dll_path):
        return None
    try:
        lib = ctypes.CDLL(dll_path)

        lib.vaultify_linear_search_user_by_id.argtypes = [
            ctypes.POINTER(_CUser), ctypes.c_int, ctypes.c_int
        ]
        lib.vaultify_linear_search_user_by_id.restype = ctypes.c_int

        lib.vaultify_linear_search_users_by_name.argtypes = [
            ctypes.POINTER(_CUser), ctypes.c_int, ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_int), ctypes.c_int
        ]
        lib.vaultify_linear_search_users_by_name.restype = ctypes.c_int

        lib.vaultify_binary_search_locked_id.argtypes = [
            ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_int
        ]
        lib.vaultify_binary_search_locked_id.restype = ctypes.c_int

        lib.vaultify_sort_users_order.argtypes = [
            ctypes.POINTER(_CUser), ctypes.c_int, ctypes.c_int,
            ctypes.POINTER(ctypes.c_int), ctypes.c_int
        ]
        lib.vaultify_sort_users_order.restype = ctypes.c_int

        lib.vaultify_sort_alerts_order.argtypes = [
            ctypes.POINTER(_CAlert), ctypes.c_int,
            ctypes.POINTER(ctypes.c_int), ctypes.c_int
        ]
        lib.vaultify_sort_alerts_order.restype = ctypes.c_int

        lib.vaultify_write_security_report.argtypes = [
            ctypes.POINTER(_CUser), ctypes.c_int,
            ctypes.POINTER(ctypes.c_int), ctypes.c_int,
            ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_int,
            ctypes.c_char_p
        ]
        lib.vaultify_write_security_report.restype = ctypes.c_int

        return lib
    except OSError:
        return None


def _parse_numeric_id(raw_id: str, fallback: int = -1) -> int:
    """Extracts a positive numeric ID from strings like 'U001' or '101'."""
    digits = "".join(ch for ch in raw_id if ch.isdigit())
    if not digits:
        return fallback
    try:
        return int(digits)
    except ValueError:
        return fallback


_CPP_BACKEND = _load_cpp_backend()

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
        self.cpp_backend_loaded: bool = _CPP_BACKEND is not None
        os.makedirs(self.data_dir, exist_ok=True)

    def _build_c_users(self) -> tuple[ctypes.Array, list[bytes]]:
        """Builds a CUser array while keeping encoded name buffers alive during FFI calls."""
        count = len(self.users)
        c_arr = (_CUser * count)()
        name_buffers: list[bytes] = []
        for idx, u in enumerate(self.users):
            encoded = u.username.encode("utf-8", errors="ignore")
            name_buffers.append(encoded)
            num_id = _parse_numeric_id(u.user_id, idx + 1)
            c_arr[idx] = _CUser(
                id=num_id,
                name=encoded,
                role=int(u.role.value),
                failedCount=int(u.failed_attempts),
                riskScore=int(u.failed_attempts * 2),
            )
        return c_arr, name_buffers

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

    @staticmethod
    def _is_safe_field(text: str, max_len: int = 30) -> bool:
        """Prevents CSV injection, control characters, and over-length fields."""
        if not text or len(text) > max_len:
            return False
        if "," in text:
            return False
        for ch in text:
            code = ord(ch)
            if code < 32 or code == 127:
                return False
        return True

    def generate_next_user_id(self) -> str:
        """Auto-generates the next unique User ID in 'U###' format (e.g. U011)."""
        max_num = 0
        existing_ids = set()
        for u in self.users:
            existing_ids.add(u.user_id.strip().upper())
            num = _parse_numeric_id(u.user_id, 0)
            if num > max_num:
                max_num = num
        candidate_num = max_num + 1
        while f"U{candidate_num:03d}" in existing_ids:
            candidate_num += 1
        return f"U{candidate_num:03d}"

    def register_user(self, uid: str, username: str, password: str, role: Role) -> tuple[bool, str]:
        """Registers a new user with auto-ID support, CSV-safe validation, and unique checks."""
        uid = uid.strip() if uid else ""
        if not uid:
            uid = self.generate_next_user_id()
        username = username.strip()
        if not username or not password:
            return (False, "All fields are required.")
        if not self._is_safe_field(uid, 16) or not self._is_safe_field(username, 30):
            return (False, "Invalid characters (commas/control chars not allowed) or name too long.")
        if not self._is_safe_field(password, 50):
            return (False, "Invalid password characters.")
        for u in self.users:
            if u.user_id.lower() == uid.lower():
                return (False, f"ID '{uid}' already exists.")
            if u.username.lower() == username.lower():
                return (False, f"Username '{username}' already taken.")
        new_user = User(uid, username, caesar_encrypt(password), role, 0)
        self.users.append(new_user)
        self.save_users()
        return (True, f"Registered {uid} - {username} ({role.name})!")

    def edit_user(
        self,
        user_idx: int,
        new_username: str,
        new_role: Role,
        actor: User | None = None,
    ) -> tuple[bool, str]:
        """R8 & RBAC: Edits a user's name and role with strict Admin self-role & lockout protection."""
        if actor is not None and actor.role != Role.ADMIN:
            return (False, "Access denied: Only ADMIN can edit users.")
        if not (0 <= user_idx < len(self.users)):
            return (False, "Selected user not found.")

        target = self.users[user_idx]
        clean_name = new_username.strip()
        if not self._is_safe_field(clean_name, 30):
            return (False, "Invalid username (1-30 chars, no commas or control characters).")

        # Check duplicate username against other users
        for idx, u in enumerate(self.users):
            if idx != user_idx and u.username.lower() == clean_name.lower():
                return (False, f"Username '{clean_name}' is already taken.")

        # Security policy: Admin cannot change their own role
        if actor is not None and target.user_id.lower() == actor.user_id.lower() and new_role != target.role:
            return (False, "Security policy: Admin cannot change their own role.")

        # Security policy: Never demote the last remaining Admin
        if target.role == Role.ADMIN and new_role != Role.ADMIN:
            admin_count = sum(1 for u in self.users if u.role == Role.ADMIN)
            if admin_count <= 1:
                return (False, "Security policy: Cannot demote the last remaining Admin.")

        target.username = clean_name
        target.role = new_role
        self.recalculate_denied_per_role()
        self.save_users()
        return (True, f"Updated {target.user_id} ({target.username}) - {target.role.name}.")

    def change_role(self, user_idx: int, new_role: Role, actor: User | None = None) -> bool:
        """R8 & RBAC: Safely updates a user's role with bounds, self-role, and last-Admin checks."""
        if not (0 <= user_idx < len(self.users)):
            return False
        ok, _msg = self.edit_user(user_idx, self.users[user_idx].username, new_role, actor=actor)
        return ok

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

    # --- R4: Manual Search & Sort Algorithms (delegated to C++ Member 4 DLL) ---

    def linear_search(self, query: str) -> list[User]:
        """R4: Manual linear search by ID or username via C++ backend."""
        q = query.strip()
        if not q:
            return list(self.users)
        if not self.users:
            return []

        matched_indices: list[int] = []
        if _CPP_BACKEND is not None:
            c_users, _bufs = self._build_c_users()
            count = len(self.users)

            # 1. Exact ID lookup via C++ linearSearchUserById
            target_num = _parse_numeric_id(q, -1)
            if target_num >= 0:
                idx = _CPP_BACKEND.vaultify_linear_search_user_by_id(c_users, count, target_num)
                if 0 <= idx < count and idx not in matched_indices:
                    matched_indices.append(idx)

            # 2. Exact case-insensitive username lookup via C++ linearSearchUsersByName
            out_buf = (ctypes.c_int * count)()
            found = _CPP_BACKEND.vaultify_linear_search_users_by_name(
                c_users, count, q.encode("utf-8", errors="ignore"), out_buf, count
            )
            for i in range(max(0, found)):
                idx = int(out_buf[i])
                if 0 <= idx < count and idx not in matched_indices:
                    matched_indices.append(idx)

        # Preserve live partial-substring search UX for the Raylib GUI search bar
        q_low = q.lower()
        for i, u in enumerate(self.users):
            if i not in matched_indices and (q_low in u.user_id.lower() or q_low in u.username.lower()):
                matched_indices.append(i)

        return [self.users[i] for i in matched_indices]

    def insertion_sort(self, mode: str) -> None:
        """R4: Manual insertion sort by 'id', 'role', 'failed', or 'risk' via C++ backend."""
        n = len(self.users)
        if n <= 1:
            return

        if _CPP_BACKEND is not None:
            key_map = {"id": 1, "role": 2, "failed": 3, "risk": 4}
            sort_key = key_map.get(mode, 1)
            c_users, _bufs = self._build_c_users()
            out_order = (ctypes.c_int * n)()
            res = _CPP_BACKEND.vaultify_sort_users_order(c_users, n, sort_key, out_order, n)
            if res == n:
                self.users = [self.users[int(out_order[i])] for i in range(n)]
                return

        # Fallback if DLL is unavailable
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
        """R4: Sorts by ID first, then performs manual binary search via C++ backend."""
        if not self.users:
            return None
        self.insertion_sort("id")

        if _CPP_BACKEND is not None:
            target_num = _parse_numeric_id(target_id, -1)
            if target_num < 0:
                return None
            sorted_ids = [_parse_numeric_id(u.user_id, idx + 1) for idx, u in enumerate(self.users)]
            c_ids = (ctypes.c_int * len(sorted_ids))(*sorted_ids)
            idx = _CPP_BACKEND.vaultify_binary_search_locked_id(c_ids, len(sorted_ids), target_num)
            if 0 <= idx < len(self.users):
                return self.users[idx]
            return None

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
        """R5: Exports full 6-section security report via C++ backend."""
        if _CPP_BACKEND is not None:
            c_users, _bufs = self._build_c_users()
            locked_nums = sorted(
                _parse_numeric_id(u.user_id, idx + 1)
                for idx, u in enumerate(self.users)
                if u.locked or u.failed_attempts >= 5
            )
            c_locked = (ctypes.c_int * len(locked_nums))(*locked_nums) if locked_nums else None
            heatmap_flat = (ctypes.c_int * (5 * 6))()
            status = _CPP_BACKEND.vaultify_write_security_report(
                c_users,
                len(self.users),
                c_locked,
                len(locked_nums),
                heatmap_flat,
                5,
                6,
                filepath.encode("utf-8", errors="ignore"),
            )
            if status == 1:
                return f"Exported to {filepath}"
            return f"Failed to export report to {filepath}"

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

    def get_sorted_flagged_users(self, threshold: int = 5) -> list[tuple[User, str]]:
        """R4: Returns flagged users sorted by alert severity/time via C++ sortAlerts."""
        flagged: list[tuple[User, int, str]] = []
        for idx, u in enumerate(self.users):
            if u.failed_attempts >= threshold:
                if u.failed_attempts >= threshold + 2:
                    sev_val, sev_lbl = 3, "CRITICAL"
                elif u.failed_attempts >= threshold + 1:
                    sev_val, sev_lbl = 2, "HIGH"
                else:
                    sev_val, sev_lbl = 1, "MEDIUM"
                flagged.append((u, sev_val, sev_lbl))

        n = len(flagged)
        if n <= 1:
            return [(u, lbl) for u, _s, lbl in flagged]

        if _CPP_BACKEND is not None and hasattr(_CPP_BACKEND, "vaultify_sort_alerts_order"):
            c_alerts = (_CAlert * n)()
            str_bufs: list[bytes] = []
            for i, (u, sev_val, _lbl) in enumerate(flagged):
                r_bytes = b"REPEATED_DENIALS"
                reason_bytes = f"{u.failed_attempts} failed attempts".encode("utf-8", errors="ignore")
                str_bufs.extend([r_bytes, reason_bytes])
                c_alerts[i] = _CAlert(
                    ruleName=r_bytes,
                    userId=_parse_numeric_id(u.user_id, i + 1),
                    severity=sev_val,
                    time=(i + 1) * 60,
                    reason=reason_bytes,
                )
            out_order = (ctypes.c_int * n)()
            res = _CPP_BACKEND.vaultify_sort_alerts_order(c_alerts, n, out_order, n)
            if res == n:
                return [(flagged[int(out_order[i])][0], flagged[int(out_order[i])][2]) for i in range(n)]

        flagged.sort(key=lambda item: (-item[1], _parse_numeric_id(item[0].user_id, 0)))
        return [(u, lbl) for u, _s, lbl in flagged]

    def get_security_report_preview_lines(self, filepath: str = "data/security_report.txt") -> list[str]:
        """R5: Returns the lines of the C++-generated 6-section security report."""
        if not os.path.exists(filepath):
            self.export_security_report(filepath)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return [line.rstrip("\r\n") for line in f.readlines()]
        except OSError:
            return ["Unable to load security_report.txt preview."]
    