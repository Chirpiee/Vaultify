import hashlib
import hmac
import secrets
import tempfile
import re
from pathlib import Path
import ctypes
import os
from datetime import datetime, timedelta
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
    """Loads vaultify_engine.dll if present and binds strict ctypes signatures."""
    dll_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vaultify_engine.dll")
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

        lib.vaultify_check_access.argtypes = [
            ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
        lib.vaultify_check_access.restype = ctypes.c_int
        ints = ctypes.POINTER(ctypes.c_int)
        lib.vaultify_analyze.argtypes = [
            ctypes.POINTER(_CUser), ctypes.c_int, ints, ctypes.c_int, ints,
            ints, ctypes.c_int, ints, ctypes.c_int, ctypes.c_char_p, ints]
        lib.vaultify_analyze.restype = ctypes.c_int
        return lib
    except (OSError, AttributeError):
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
    PROCESS_REQUESTS = 14
    HEATMAP = 15

RESOURCE_NAMES = {"PublicLobby": "PUBLIC_NOTICES", "LabProjects": "GENERAL_DOCS",
                  "HRRecords": "EMPLOYEE_RECORDS", "FinanceVault": "FINANCIAL_REPORTS",
                  "ServerRoom": "SYSTEM_SETTINGS"}
STANDARD = tuple(RESOURCE_NAMES.values())
RULES = ("REPEATED_DENIALS", "PRIVILEGE_PROBING", "OFF_HOURS")
SEVERITIES = ("LOW", "MEDIUM", "HIGH", "CRITICAL")
LOCK_THRESHOLD = 10


# R7: Struct-equivalent dataclasses
@dataclass
class User:
    user_id: str
    username: str
    password_enc: str
    role: Role
    failed_attempts: int = 0
    login_failures: int = 0
    risk_score: int = 0

    @property
    def locked(self):
        return self.login_failures >= 3 or self.risk_score >= LOCK_THRESHOLD

@dataclass
class AccessRecord:
    timestamp: str
    username: str
    resource: str
    granted: bool
    user_id: str = ""

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)
    return f"pbkdf2_sha256${salt.hex()}${digest.hex()}"

def password_matches(stored: str, password: str) -> bool:
    if not stored.startswith("pbkdf2_sha256$"):
        return hmac.compare_digest(caesar_decrypt(stored).encode(), password.encode())
    try:
        _, salt, expected = stored.split("$")
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600_000)
        return hmac.compare_digest(actual, bytes.fromhex(expected))
    except ValueError:
        return False

def atomic_write(path, content):
    path = Path(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as f:
        temp = Path(f.name)
    try:
        temp.write_text(content, encoding="utf-8")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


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
    def __init__(self, data_dir=None):
        self.users: list[User] = []
        self.resources: list[str] = []
        # R3: 2-D permission matrix (4 roles x N resources)
        self.permission_matrix: list[list[int]] = [[0] * 5 for _ in range(4)]
        # R3: 1-D array of denied counts per role
        self.denied_per_role: list[int] = [0, 0, 0, 0]
        self.history: list[AccessRecord] = []
        self.data_dir = Path(data_dir) if data_dir else Path(__file__).resolve().parent / "data"
        self.history_path = self.data_dir / "access_history.txt"
        self.users_path = self.data_dir / "users.txt"
        self.permissions_path = self.data_dir / "permissions.txt"
        self.history_error = ""
        self.skipped_users = 0
        self.cpp_backend_loaded: bool = _CPP_BACKEND is not None
        self.issues = {}
        self.rules = {}
        self.requests = []
        self.alerts = []
        self.heatmap = [[0] * 6 for _ in STANDARD]
        self.analysis_error = ""
        self.batch = None
        self.batch_filename = ""
        self.batch_label = ""
        self.batch_skipped = 0
        self.reload_errors = []
        self.risk_start = 0
        self.lock_warning = ""

    def lines(self, path):
        path = Path(path)
        notes = self.issues[path.name] = []
        try:
            with path.open(encoding="utf-8-sig", errors="replace") as stream:
                for number, line in enumerate(stream, 1):
                    if line.strip():
                        yield number, line.strip()
        except OSError:
            notes.append(f"{path.name} - missing or unreadable")

    def skip(self, path, number, reason):
        name = Path(path).name
        self.issues.setdefault(name, []).append(f"{name} line {number} - {reason}")

    def load_inputs(self):
        self.rules.clear()
        self.requests.clear()
        self.issues.pop("batch", None)
        for number, line in self.lines(self.data_dir / "rules.txt"):
            parts = line.split()
            if (len(parts) != 4 or parts[0] not in RULES or parts[0] in self.rules
                    or parts[3] not in SEVERITIES or not all(re.fullmatch(r"[0-9]{1,9}", p) for p in parts[1:3])):
                self.skip("rules.txt", number, "invalid or duplicate rule")
                continue
            name, a, b, severity = parts
            a, b = int(a), int(b)
            valid = 0 <= a < b <= 24 if name == "OFF_HOURS" else a > 0 and b > 0
            if not valid or (name == "PRIVILEGE_PROBING" and a > 5):
                self.skip("rules.txt", number, "parameters out of range")
                continue
            self.rules[name] = (a, b, SEVERITIES.index(severity))
        for number, line in self.lines(self.data_dir / "requests.txt"):
            fields = [v.strip() for v in line.split(",")]
            if (len(fields) != 3 or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]", fields[0])
                    or not re.fullmatch(r"U?[0-9]{1,9}", fields[1]) or _parse_numeric_id(fields[1]) <= 0
                    or RESOURCE_NAMES.get(fields[2], fields[2]) not in STANDARD):
                self.skip("requests.txt", number, "invalid time, ID or resource")
                continue
            self.requests.append((number, fields[0], _parse_numeric_id(fields[1]), RESOURCE_NAMES.get(fields[2], fields[2])))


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
                riskScore=u.risk_score,
            )
        return c_arr, name_buffers

    def load_users(self, filepath=None) -> tuple[int, int]:
        path = Path(filepath or self.users_path)
        self.users = []
        self.skipped_users = 0
        self.recalculate_denied_per_role()
        ids, names = set(), set()
        skipped = 0
        for number, line in self.lines(path):
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 5:
                parts.append("0")
            if len(parts) != 6 or "\ufffd" in line:
                self.skip(path, number, "invalid or duplicate account")
                skipped += 1
                continue
            uid, name, enc, role, count, failures = parts
            num = _parse_numeric_id(uid)
            if (not re.fullmatch(r"U?[0-9]{1,9}", uid) or num <= 0 or num in ids
                    or (enc.startswith("pbkdf2_sha256$") and not re.fullmatch(r"pbkdf2_sha256\$[0-9a-f]{32}\$[0-9a-f]{64}", enc))
                    or not self._is_safe_field(name) or name.lower() in names
                    or not enc or role not in Role.__members__
                    or not all(re.fullmatch(r"[0-9]{1,9}", x) for x in (count, failures))):
                self.skip(path, number, "invalid or duplicate account")
                skipped += 1
                continue
            ids.add(num)
            names.add(name.lower())
            self.users.append(User(uid, name, enc, Role[role], int(count), int(failures)))
        self.recalculate_denied_per_role()
        self.skipped_users = skipped
        return len(self.users), skipped

    def save_users(self, filepath=None):
        if self.skipped_users:
            raise OSError("Repair invalid user records before saving.")
        atomic_write(filepath or self.users_path, "".join(
            f"{u.user_id},{u.username},{u.password_enc},{u.role.name},{u.failed_attempts},{u.login_failures}\n"
            for u in self.users))

    def load_permissions(self, filepath=None) -> tuple[int, int]:
        filepath = filepath or self.permissions_path
        self.resources = []
        self.permission_matrix = [[0] * 5 for _ in Role]
        res_list, matrix_cols, seen = [], [], set()
        loaded, skipped = 0, 0
        for number, line in self.lines(filepath):
            parts = [p.strip() for p in line.split(",")]
            key = RESOURCE_NAMES.get(parts[0], parts[0])
            if len(parts) != 5 or key not in STANDARD or key in seen or not all(p in ("0", "1") for p in parts[1:]):
                self.skip(filepath, number, "invalid or duplicate permission row")
                skipped += 1
                continue
            seen.add(key)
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

    def authenticate(self, username, plain_password, role=None):
        user = next((u for u in self.users if u.username.lower() == username.strip().lower()), None)
        if not self.users:
            return None, "No valid users. Check data/users.txt and restart."
        if not user or not plain_password:
            return None, "Check your username, password and role."
        if user.risk_score >= LOCK_THRESHOLD:
            return None, "Risk lock. Ask an admin to review Alerts."
        if user.locked:
            return None, "Login locked. Ask an admin to reset attempts."
        old = user.login_failures, user.password_enc
        valid = password_matches(user.password_enc, plain_password)
        if not valid:
            user.login_failures += 1
        elif role is not None and role != user.role:
            return None, "Check your username, password and role."
        else:
            user.login_failures = 0
            if not self.skipped_users and not user.password_enc.startswith("pbkdf2_sha256$"):
                user.password_enc = hash_password(plain_password)
        if old != (user.login_failures, user.password_enc):
            try:
                self.save_users()
                self.save_locks()
            except OSError:
                user.login_failures, user.password_enc = old
                return None, "Fix invalid users.txt lines before saving." if self.skipped_users else "Could not save login state. Check data folder permissions."
        if not valid:
            return None, "Login locked." if user.locked else "Check your username, password and role."
        return user, "SUCCESS"

    def is_admin(self, actor):
        return any(actor is u and u.role == Role.ADMIN and not u.locked for u in self.users)

    def reset_attempts(self, actor):
        if not self.is_admin(actor):
            return False
        old = [(u.failed_attempts, u.login_failures) for u in self.users]
        for u in self.users:
            u.failed_attempts = u.login_failures = 0
        try:
            self.save_users()
        except OSError:
            for u, counts in zip(self.users, old):
                u.failed_attempts, u.login_failures = counts
            return False
        self.recalculate_denied_per_role()
        self.save_locks()
        return True

    @staticmethod
    def _is_safe_field(text: str, max_len: int = 30) -> bool:
        """Prevents CSV injection, control characters, and over-length fields."""
        if not text or len(text) > max_len:
            return False
        if "," in text or "|" in text:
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

    def register_user(self, uid: str, username: str, password: str, role: Role, actor=None) -> tuple[bool, str]:
        """Registers a new user with auto-ID support, CSV-safe validation, and unique checks."""
        if not self.is_admin(actor) or not isinstance(role, Role):
            return False, "Only an admin can register users with a valid role."
        uid = uid.strip() if uid else ""
        if not uid:
            uid = self.generate_next_user_id()
        username = username.strip()
        if not username or not password:
            return (False, "All fields are required.")
        if not re.fullmatch(r"U?[0-9]{1,9}", uid) or _parse_numeric_id(uid) <= 0 or not self._is_safe_field(username, 30):
            return (False, "Invalid characters (commas/control chars not allowed) or name too long.")
        if not password.strip() or len(password) > 64:
            return (False, "Invalid password characters.")
        for u in self.users:
            if _parse_numeric_id(u.user_id) == _parse_numeric_id(uid):
                return (False, f"ID '{uid}' already exists.")
            if u.username.lower() == username.lower():
                return (False, f"Username '{username}' already taken.")
        new_user = User(uid, username, hash_password(password), role, 0)
        self.users.append(new_user)
        try:
            self.save_users()
        except OSError:
            self.users.pop()
            return False, "Unable to save user."
        return (True, f"Registered {uid} - {username} ({role.name})!")

    def edit_user(
        self,
        user_idx: int,
        new_username: str,
        new_role: Role,
        actor: User | None = None,
        password: str = "",
    ) -> tuple[bool, str]:
        """R8 & RBAC: Edits a user's name and role with strict Admin self-role & lockout protection."""
        if not self.is_admin(actor) or not isinstance(new_role, Role):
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

        old = target.username, target.role, target.password_enc, target.login_failures
        if password:
            if not password.strip() or len(password) > 64:
                return False, "Invalid password."
            target.password_enc = hash_password(password)
            target.login_failures = 0
        target.username = clean_name
        target.role = new_role
        try:
            self.save_users()
        except OSError:
            target.username, target.role, target.password_enc, target.login_failures = old
            return False, "Unable to save changes."
        self.recalculate_denied_per_role()
        self.save_locks()
        return (True, f"Updated {target.user_id} ({target.username}) - {target.role.name}.")

    def change_role(self, user_idx: int, new_role: Role, actor: User | None = None) -> bool:
        """R8 & RBAC: Safely updates a user's role with bounds, self-role, and last-Admin checks."""
        if not (0 <= user_idx < len(self.users)):
            return False
        ok, _msg = self.edit_user(user_idx, self.users[user_idx].username, new_role, actor=actor)
        return ok

    def load_history(self):
        self.history_error = ""
        self.history.clear()
        self.issues["access_history.txt"] = []
        try:
            lines = Path(self.history_path).read_text(encoding="utf-8-sig", errors="replace").splitlines()
        except FileNotFoundError:
            return
        except OSError:
            self.history_error = "Cannot read history file."
            return
        names = {u.username: u.user_id for u in self.users}
        for number, line in enumerate(lines, 1):
            if not line.strip():
                continue
            fields = [part.strip() for part in line.split("|")]
            try:
                if len(fields) not in (4, 5) or not all(fields) or "\ufffd" in line:
                    raise ValueError
                timestamp, username, resource, result = fields[:4]
                datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
                if RESOURCE_NAMES.get(resource, resource) not in STANDARD or result not in ("GRANTED", "DENIED"):
                    raise ValueError
                uid = fields[4] if len(fields) == 5 else names.get(username, "")
                if not re.fullmatch(r"U?[0-9]{1,9}", uid) or _parse_numeric_id(uid) <= 0:
                    raise ValueError
                self.history.append(AccessRecord(timestamp, username, resource, result == "GRANTED", uid))
            except ValueError:
                self.skip("access_history.txt", number, "invalid or unresolved check")
                self.history_error = "Skipped invalid history rows."

    def check_access(self, user_idx, res_idx, actor=None):
        if (type(user_idx) is not int or type(res_idx) is not int or not (0 <= user_idx < len(self.users) and 0 <= res_idx < len(self.resources))):
            return None, "Invalid selection."
        user = self.users[user_idx]
        if (not any(actor is u for u in self.users) or actor.locked
                or (actor is not user and actor.role not in (Role.ADMIN, Role.MANAGER))):
            return None, "You cannot check this account."
        resource = self.resources[res_idx]
        if self.analysis_error or len(self.history) >= 10000:
            return None, self.analysis_error or "History limit reached. Review Data Files."
        if _CPP_BACKEND is None:
            return None, "Access check unavailable. Build vaultify_engine.dll."
        cells = (ctypes.c_int * 20)()
        for r, row in enumerate(self.permission_matrix):
            for c, value in enumerate(row):
                cells[r * 5 + c] = value
        reason = ctypes.create_string_buffer(128)
        decision = _CPP_BACKEND.vaultify_check_access(cells, user.role.value, res_idx, reason, len(reason))
        if decision not in (0, 1):
            return None, "Permission check failed."
        was_locked = user.locked
        allowed = bool(decision) and not was_locked
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = "GRANTED" if allowed else "DENIED"
        try:
            with open(self.history_path, "ab+") as log:
                if log.tell():
                    log.seek(-1, os.SEEK_END)
                    if log.read(1) != b"\n":
                        log.write(b"\n")
                log.write(f"{timestamp} | {user.username} | {resource} | {status} | {user.user_id}\n".encode())
        except OSError:
            return None, "Access check cancelled. Cannot write history."
        self.history.append(AccessRecord(timestamp, user.username, resource, allowed, user.user_id))
        self.update_risk_scores()
        if not allowed:
            user.failed_attempts += 1
            self.recalculate_denied_per_role()
            try:
                self.save_users()
            except OSError:
                return False, "Denied and logged. Counter could not be saved."
        if was_locked:
            return False, f"{user.username} is locked."
        return allowed, f"{user.role.name} {'may access' if allowed else 'cannot access'} {resource}"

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
            target_num = _parse_numeric_id(q) if re.fullmatch(r"[Uu]?[0-9]{1,9}", q) else -1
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

    def insertion_sort(self, mode: str):
        """R4: Manual insertion sort by 'id', 'role', 'failed', or 'risk' via C++ backend."""
        if mode == "risk" and not self.update_risk_scores():
            return False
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
                    should_move = _parse_numeric_id(curr.user_id) > _parse_numeric_id(key_user.user_id)
                elif mode == "role":
                    should_move = curr.role.value > key_user.role.value
                elif mode == "risk":
                    should_move = curr.risk_score < key_user.risk_score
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
        if not self.users or not re.fullmatch(r"[Uu]?[0-9]{1,9}", target_id.strip()):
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

        target = _parse_numeric_id(target_id)
        low, high = 0, len(self.users) - 1
        while low <= high:
            mid = (low + high) // 2
            mid_id = _parse_numeric_id(self.users[mid].user_id)
            if mid_id == target:
                return self.users[mid]
            elif mid_id < target:
                low = mid + 1
            else:
                high = mid - 1
        return None

    def _analyze(self, report=None, matrix=None):
        if not _CPP_BACKEND:
            raise ValueError("Build vaultify_engine.dll before running checks.")
        if len(self.rules) != 3:
            raise ValueError("Three valid rules required. Review Data Files.")
        if self.history_error == "Cannot read history file.":
            raise ValueError(self.history_error)
        if len(self.history) > 10000 or len(self.users) > 10000:
            raise ValueError("Analysis supports up to 10,000 users and checks.")
        flat = []
        times = [datetime.strptime(r.timestamp, "%Y-%m-%d %H:%M:%S") for r in self.history]
        origin = min(times, default=datetime.now()).replace(hour=0, minute=0, second=0)
        for rec, time in zip(self.history, times):
            resource = RESOURCE_NAMES.get(rec.resource, rec.resource)
            elapsed = int((time - origin).total_seconds())
            if not rec.user_id or resource not in STANDARD or elapsed > 2147483647:
                raise ValueError("Invalid access history.")
            flat.extend([elapsed, _parse_numeric_id(rec.user_id), STANDARD.index(resource), int(not rec.granted)])
        rows = (ctypes.c_int * len(flat))(*flat)
        rules = (ctypes.c_int * 9)(*(v for name in RULES for v in self.rules[name]))
        users, buffers = self._build_c_users()
        result = (ctypes.c_int * (30 + 12 * len(self.users)))()
        count = _CPP_BACKEND.vaultify_analyze(
            users, len(users), rows, len(self.history), matrix, rules, self.risk_start,
            result, len(result), os.fsencode(report) if report else None,
            (ctypes.c_int * len(users))(*(int(u.login_failures >= 3) for u in self.users)))
        if count < 0:
            raise ValueError("Analysis failed. Check the request data and output path.")
        for user, native in zip(self.users, users):
            user.risk_score = native.riskScore
            user.failed_attempts = native.failedCount
        if matrix is not None:
            for i, record in enumerate(self.history):
                record.granted = rows[i * 4 + 3] == 0
        self.heatmap = [result[i:i+6] for i in range(0, 30, 6)]
        self.alerts = []
        for i in range(30, 30 + 4 * count, 4):
            uid, seconds, severity, rule = result[i:i+4]
            when = (origin + timedelta(seconds=seconds)).strftime("%Y-%m-%d %H:%M:%S")
            self.alerts.append((uid, when, SEVERITIES[severity], RULES[rule]))

    def locked_ids(self):
        return sorted(_parse_numeric_id(u.user_id) for u in self.users if u.locked)

    def save_locks(self):
        self.lock_warning = ""
        try:
            atomic_write(self.data_dir / "locked_users.txt", "".join(f"{uid}\n" for uid in self.locked_ids()))
        except OSError:
            self.lock_warning = "Could not save locked_users.txt."

    def lookup_lock(self, query):
        if not _CPP_BACKEND or self.analysis_error or not re.fullmatch(r"[Uu]?[0-9]{1,9}", query.strip()):
            return None
        uid = _parse_numeric_id(query)
        user = next((u for u in self.users if _parse_numeric_id(u.user_id) == uid), None)
        if not user:
            return None
        ids = self.locked_ids()
        index = _CPP_BACKEND.vaultify_binary_search_locked_id((ctypes.c_int * len(ids))(*ids), len(ids), uid)
        return index >= 0

    def update_risk_scores(self, persist=True):
        self.analysis_error = ""
        try:
            self._analyze()
        except ValueError as exc:
            self.analysis_error = str(exc)
            return False
        if persist:
            self.save_locks()
        return True

    def load_review(self):
        self.risk_start = 0
        try:
            raw = (self.data_dir / "risk_review.txt").read_text(encoding="ascii").split()
            count = int(raw[0])
            if 0 < count <= len(self.history) and raw[1] == self.review_digest(count):
                self.risk_start = count
        except (OSError, ValueError, IndexError):
            pass

    def review_digest(self, count):
        return hashlib.sha256(repr(self.history[:count]).encode()).hexdigest()

    def review_risk(self, actor):
        if not self.is_admin(actor) or self.analysis_error or self.history_error:
            return False
        count = len(self.history)
        try:
            atomic_write(self.data_dir / "risk_review.txt", f"{count} {self.review_digest(count)}\n")
        except OSError:
            return False
        self.risk_start = count
        return self.update_risk_scores()

    def run_demo(self):
        return self.process_batch(True)

    def request_matches(self):
        registered = {_parse_numeric_id(u.user_id) for u in self.users}
        return sum(uid in registered for _, _, uid, _ in self.requests)

    def process_batch(self, demo, *, replay=False):
        """Evaluate a snapshot. Never mix batch identities or attempts into live history."""
        if demo and replay:
            return "Choose either demo requests or saved checks."
        notes = self.issues["batch"] = []
        batch = VaultifySystem(self.data_dir)
        batch.rules = self.rules.copy()
        cells = (ctypes.c_int * 20)()
        prefix = "demo" if demo else ("replay" if replay else "batch")
        folder = self.data_dir / "demo" if demo else self.data_dir
        if demo:
            names = set()
            for n, line in batch.lines(folder / "users.txt"):
                parts = [x.strip() for x in line.split(",")]
                if (len(parts) != 3 or not re.fullmatch(r"U[0-9]{3,9}", parts[0])
                        or parts[0] in names or not self._is_safe_field(parts[1]) or parts[2] not in Role.__members__):
                    notes.append(f"demo/users.txt line {n} - invalid account")
                    continue
                names.add(parts[0])
                batch.users.append(User(parts[0], parts[1], "", Role[parts[2]]))
            seen = set()
            for n, line in batch.lines(folder / "permissions.txt"):
                parts = [x.strip() for x in line.split(",")]
                if (len(parts) != 3 or parts[0] not in Role.__members__ or parts[1] not in STANDARD
                        or parts[2] not in ("0", "1") or tuple(parts[:2]) in seen):
                    notes.append(f"demo/permissions.txt line {n} - invalid cell")
                    continue
                seen.add(tuple(parts[:2]))
                cells[Role[parts[0]].value * 5 + STANDARD.index(parts[1])] = int(parts[2])
            if len(seen) != 20 or not batch.users:
                return "Failed to load demo users or permissions."
        else:
            if not self.users or len(self.resources) != len(STANDARD):
                return "Load users and all five permissions before running checks."
            batch.users = [User(u.user_id, u.username, "", u.role) for u in self.users]
            for i, resource in enumerate(self.resources):
                col = STANDARD.index(RESOURCE_NAMES.get(resource, resource))
                for role in Role:
                    cells[role.value * 5 + col] = self.permission_matrix[role.value][i]
        users = {_parse_numeric_id(u.user_id): u for u in batch.users}
        if replay:
            records = ((i, rec.timestamp, _parse_numeric_id(rec.user_id), rec.resource)
                       for i, rec in enumerate(self.history, 1))
        else:
            records = ((n, "2000-01-01 " + clock, uid, resource)
                       for n, clock, uid, resource in self.requests)
        for number, timestamp, uid, resource in records:
            if uid not in users:
                source = "History record" if replay else "requests.txt line"
                notes.append(f"{source} {number} - unknown ID U{uid:03d} for this account set")
                continue
            user = users[uid]
            batch.history.append(AccessRecord(timestamp, user.username, resource, False, user.user_id))
        if not batch.history:
            if replay:
                return "No saved checks match current users. Make a check under Check Access."
            if demo:
                return "No requests match the demo users. Check requests.txt."
            return "No requests match registered users. Try Replay History or use IDs from Users."
        try:
            batch._analyze(matrix=cells)
            audit = "".join(f"{r.timestamp if replay else r.timestamp[-8:]} | {r.user_id} | {r.resource} | {'GRANTED' if r.granted else 'DENIED'}\n"
                            for r in batch.history)
            atomic_write(folder / ("access_history.txt" if demo else f"{prefix}_history.txt"), audit)
            atomic_write(folder / ("locked_users.txt" if demo else f"{prefix}_locked_users.txt"),
                         "".join(f"{uid}\n" for uid in batch.locked_ids()))
            message = batch.export_security_report(self.data_dir / f"{prefix}_report.txt", prefix)
            if not message.startswith("Exported"):
                return message
        except (ValueError, OSError) as exc:
            return f"Failed to process batch. {exc}"
        self.batch = batch
        self.batch_filename = f"{prefix}_report.txt"
        self.batch_label = "Demo" if demo else ("History replay" if replay else "User file")
        self.batch_skipped = len(notes) + (0 if replay else len(self.issues.get("requests.txt", [])))
        return message

    def export_security_report(self, filepath=None, prefix=""):
        path = Path(filepath or self.data_dir / "security_report.txt")
        try:
            with tempfile.TemporaryDirectory(dir=path.parent) as folder:
                temp = Path(folder) / "report.txt"
                self._analyze(report=temp)
                report = temp.read_text(encoding="utf-8")
                labels = {v: k for k, v in RESOURCE_NAMES.items() if k in self.resources}
                id_map = {str(_parse_numeric_id(u.user_id)): u.user_id for u in self.users}
                lines = []
                if prefix:
                    lines.append(f"{prefix.upper()} DATA ONLY")
                if self.risk_start:
                    lines.append(f"Risk and alerts cover checks after review of record {self.risk_start}.")
                if self.history_error:
                    lines.append(self.history_error)
                section = ""
                for line in report.splitlines():
                    if line.startswith("[") and line.endswith("]"):
                        section = line
                    elif section in ("[2. USERS]", "[4. RISK TABLE]") and line[:8].strip() in id_map:
                        line = id_map[line[:8].strip()].ljust(8) + line[8:]
                    elif section == "[3. ALERTS]" and len(line) >= 48 and line[40:48].strip() in id_map:
                        line = line[:40] + id_map[line[40:48].strip()].ljust(8) + line[48:]
                    elif section == "[5. LOCKED USERS]" and line.startswith("- ID "):
                        rest = line[5:]
                        num, sep, tail = rest.partition(" ")
                        if num in id_map:
                            line = f"- ID {id_map[num]}{sep}{tail}"
                    key = line[:20].strip()
                    if key in labels:
                        line = labels[key].ljust(20) + line[20:]
                    lines.append(line)
                lines.extend(["", "[Access history - newest first]"])
                for r in reversed(self.history):
                    result = "GRANTED" if r.granted else "DENIED"
                    timestamp = r.timestamp[-8:] if prefix in ("demo", "batch") else r.timestamp
                    lines.append(f"{timestamp} | {r.user_id} | {r.username} | {r.resource} | {result}")
                atomic_write(path, "\n".join(lines) + "\n")
        except (OSError, ValueError):
            return "Failed to export. Check rules, history and output folder."
        return f"Exported {len(self.history)} checks to {path.name}"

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

    def get_security_report_preview_lines(self, filepath=None) -> list[str]:
        """R5: Returns the lines of the C++-generated 6-section security report."""
        filepath = filepath or self.data_dir / "security_report.txt"
        if not os.path.exists(filepath):
            return []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return [line.rstrip("\r\n") for line in f.readlines()]
        except (OSError, UnicodeError):
            return ["Unable to load report preview."]
    
