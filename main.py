import os
import math
import random
from PIL import Image as PILImage, ImageDraw, ImageFilter
from pyray import *
from ui_runtime import Viewport, WindowTasks
from backend import STANDARD, SEVERITIES, LOCK_THRESHOLD, AccessRecord, VaultifySystem, Role, Screen, User, atomic_write

DEMO_HISTORY = [
    AccessRecord("09:10:00", "mayor", "LabProjects", False, "U006"),
    AccessRecord("09:12:00", "fuzzy", "PublicLobby", True, "U009"),
    AccessRecord("09:15:00", "professor", "ServerRoom", True, "U005"),
]

# Named Color Constants (4-tuples compatible with all pyray versions)
HEART_BAND_1     = (218, 22, 46, 255)
HEART_BAND_2     = (247, 152, 176, 255)
HEART_BAND_3     = (235, 84, 114, 255)
STAR_YELLOW      = (255, 240, 45, 255)

BLOSSOM_PINK     = (255, 85, 170, 255)
BUBBLES_BLUE     = (38, 195, 255, 255)
BUTTERCUP_GREEN  = (45, 225, 105, 255)
MOJO_PURPLE      = (162, 82, 255, 255)
TOXIC_GREEN      = (148, 255, 58, 255)

OUTLINE_BLACK    = (24, 20, 32, 255)
BG_DEEP_BLUE     = (14, 22, 58, 255)
BG_ROYAL_PURPLE  = (54, 18, 108, 255)
VIOLET_DARK      = (18, 12, 46, 255)
SIDEBAR_BLUE_BG  = (16, 28, 72, 255)
CARD_BG          = (34, 24, 82, 255)
CARD_ALT_BG      = (28, 20, 68, 255)
CARD_BORDER      = (102, 86, 178, 255)
INPUT_DARK_BG    = (24, 34, 72, 255)
INPUT_PURPLE_BG  = (38, 22, 92, 255)

TEXT_LIGHT       = (246, 244, 255, 255)
TEXT_MUTED       = (178, 174, 216, 255)

RAINBOW_COLS = [
    (255, 65, 110, 255),
    (255, 155, 45, 255),
    (255, 235, 50, 255),
    (55, 225, 110, 255),
    (45, 195, 255, 255),
    (165, 85, 255, 255),
]

# Sidebar navigation metadata (role-filtered in UI to demonstrate RBAC)
SIDEBAR_TABS = [
    (Screen.DASHBOARD,         "dashboard", "Dashboard",         [Role.ADMIN, Role.MANAGER, Role.EMPLOYEE, Role.GUEST]),
    (Screen.USERS,             "heart",     "Users",             [Role.ADMIN, Role.MANAGER]),
    (Screen.CHECK_ACCESS,      "lock",      "Check Access",      [Role.ADMIN, Role.MANAGER, Role.EMPLOYEE, Role.GUEST]),
    (Screen.PERMISSION_MATRIX, "grid",      "Permission Matrix", [Role.ADMIN, Role.MANAGER, Role.EMPLOYEE, Role.GUEST]),
    (Screen.ACCESS_HISTORY,    "history",   "Access History",    [Role.ADMIN, Role.MANAGER]),
    (Screen.ALERTS,            "crown",     "Alerts",            [Role.ADMIN, Role.MANAGER]),
    (Screen.REPORTS,           "report",    "Reports",           [Role.ADMIN, Role.MANAGER]),
    (Screen.LOAD_DATA,         "report",    "Data Files",        [Role.ADMIN, Role.MANAGER]),
    (Screen.PROCESS_REQUESTS,  "history",   "Process Requests",  [Role.ADMIN, Role.MANAGER]),
    (Screen.HEATMAP,           "grid",      "Heatmap",           [Role.ADMIN, Role.MANAGER]),
    (Screen.ABOUT,             "help",      "Help / About",      [Role.ADMIN, Role.MANAGER, Role.EMPLOYEE, Role.GUEST]),
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def with_alpha(col, alpha: int) -> tuple[int, int, int, int]:
    """Safely returns an (r, g, b, a) color tuple regardless of whether col is a tuple or Color object."""
    a = max(0, min(255, int(alpha)))
    if isinstance(col, (tuple, list)):
        return (int(col[0]), int(col[1]), int(col[2]), a)
    return (int(col.r), int(col.g), int(col.b), a)

def lighten_color(col, factor: float = 0.25) -> tuple[int, int, int, int]:
    """Blends a color slightly toward white for a luminous, translucent glow."""
    r, g, b, _ = with_alpha(col, 255)
    return (
        int(r + (255 - r) * factor),
        int(g + (255 - g) * factor),
        int(b + (255 - b) * factor),
        255,
    )

def role_theme_color(role: Role) -> tuple[int, int, int, int]:
    """Returns the character theme color associated with a Role (Blossom=Admin, Bubbles=Manager)."""
    return {
        Role.ADMIN:    BLOSSOM_PINK,
        Role.MANAGER:  BUBBLES_BLUE,
        Role.EMPLOYEE: BUTTERCUP_GREEN,
        Role.GUEST:    MOJO_PURPLE,
    }[role]

def role_to_character_name(role: Role) -> str:
    return {
        Role.ADMIN:    "Blossom",
        Role.MANAGER:  "Bubbles",
        Role.EMPLOYEE: "Buttercup",
        Role.GUEST:    "Mojo Jojo",
    }[role]

def role_to_sprite_key(role: Role) -> str:
    return {
        Role.ADMIN:    "blossom",
        Role.MANAGER:  "bubbles",
        Role.EMPLOYEE: "buttercup",
        Role.GUEST:    "mojo",
    }[role]

def draw_triangle_ccw(p1: Vector2, p2: Vector2, p3: Vector2, color):
    """Draws a filled triangle guaranteed to be front-facing (never back-face culled by raylib)."""
    cross = (p2.x - p1.x) * (p3.y - p1.y) - (p2.y - p1.y) * (p3.x - p1.x)
    if cross < 0:
        draw_triangle(p1, p2, p3, color)
    else:
        draw_triangle(p1, p3, p2, color)

def load_clean_ui_font() -> Font:
    """Loads a crisp, bold anti-aliased TrueType font."""
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            f = load_font_ex(path, 64, None, 0)
            if f.texture.id > 0:
                set_texture_filter(f.texture, TEXTURE_FILTER_BILINEAR)
                return f
    return get_font_default()

def draw_ui_text(font: Font, text: str, x: float, y: float, size: float, color, spacing: float = 1.0):
    """Draws crisp anti-aliased text."""
    draw_text_ex(font, text, Vector2(float(x), float(y)), float(size), spacing, color)

def draw_cartoon_vaultify_logo(font: Font, text: str, cx: float, y: float, size: float):
    """Draws a bold VAULTIFY logo with a soft light shadow and clean thin outline."""
    spacing = 3.0
    tw = measure_text_ex(font, text, size, spacing).x
    x = cx - tw / 2.0

    draw_text_ex(font, text, Vector2(x + 2.5, y + 3.5), size, spacing, (45, 25, 40, 75))
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        draw_text_ex(font, text, Vector2(x + math.cos(rad) * 1.6, y + math.sin(rad) * 1.6), size, spacing, (55, 22, 34, 210))

    draw_text_ex(font, text, Vector2(x, y), size, spacing, (230, 30, 52, 255))
    draw_text_ex(font, text, Vector2(x, y - 1.0), size, spacing, (255, 95, 115, 160))

def draw_modern_multicolor_logo(font: Font, text: str, cx: float, y: float, size: float):
    """Draws the multi-colored VAULTIFY wordmark on the Login screen."""
    letter_cols = [
        BUBBLES_BLUE,
        (75, 225, 250, 255),
        BLOSSOM_PINK,
        MOJO_PURPLE,
        BUTTERCUP_GREEN,
        BUBBLES_BLUE,
        BLOSSOM_PINK,
        MOJO_PURPLE,
    ]
    spacing = 4.0
    tw = measure_text_ex(font, text, size, spacing).x
    cur_x = cx - tw / 2.0

    for i, ch in enumerate(text):
        col = letter_cols[i % len(letter_cols)]
        draw_text_ex(font, ch, Vector2(cur_x + 2, y + 3), size, spacing, (12, 8, 32, 135))
        draw_text_ex(font, ch, Vector2(cur_x, y), size, spacing, col)
        draw_text_ex(font, ch, Vector2(cur_x, y - 1.0), size, spacing, (255, 255, 255, 85))
        cur_x += measure_text_ex(font, ch, size, spacing).x + spacing

def handle_login_field(
    font: Font,
    rect: Rectangle,
    value: str,
    placeholder: str,
    max_len: int,
    is_focused: bool,
    is_password: bool,
    anim_t: float,
    accent_col=BLOSSOM_PINK,
) -> str:
    """Renders sleek rounded text inputs with focus glow and keyboard typing."""
    if is_focused:
        draw_rectangle_rounded(
            Rectangle(rect.x - 3, rect.y - 3, rect.width + 6, rect.height + 6),
            0.25, 10, with_alpha(accent_col, 55)
        )
    bg = INPUT_DARK_BG if is_focused else INPUT_PURPLE_BG
    border = accent_col if is_focused else (115, 88, 195, 230)
    draw_rectangle_rounded(rect, 0.22, 10, bg)
    draw_rectangle_rounded_lines(rect, 0.22, 10, border)

    if is_focused:
        ch = get_char_pressed()
        while ch > 0:
            if 32 <= ch <= 126 and len(value) < max_len:
                value += chr(ch)
            ch = get_char_pressed()
        if (is_key_pressed(KEY_BACKSPACE) or is_key_pressed_repeat(KEY_BACKSPACE)) and len(value) > 0:
            value = value[:-1]

    shown = ("*" * len(value)) if is_password else value
    tx = rect.x + 14
    ty = rect.y + (rect.height - 18) / 2
    while shown and measure_text_ex(font, shown, 18, 1.0).x > rect.width - 32:
        shown = shown[1:]
    if shown:
        draw_ui_text(font, shown, tx, ty, 18, TEXT_LIGHT)
    elif not is_focused:
        draw_ui_text(font, placeholder, tx, ty, 16, TEXT_MUTED)

    if is_focused and int(anim_t * 2.2) % 2 == 0:
        tw = measure_text_ex(font, shown, 18, 1.0).x
        draw_rectangle(int(tx + tw + 2), int(rect.y + 8), 2, int(rect.height - 16), accent_col)

    return value

def _find_asset(base_name: str) -> str | None:
    """Finds ppg/mojo image regardless of extension."""
    for folder in (os.path.join(BASE_DIR, "assets"), BASE_DIR, "assets", "."):
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            p = os.path.join(folder, base_name + ext)
            if os.path.exists(p):
                return p
    return None

def _keep_largest_island(rgba: PILImage.Image) -> PILImage.Image:
    """Keeps only the single largest connected character body."""
    w, h = rgba.size
    px = rgba.load()
    visited = [[False] * h for _ in range(w)]
    best_island: list[tuple[int, int]] = []

    for x in range(w):
        for y in range(h):
            if not visited[x][y] and px[x, y][3] > 35:
                island = []
                stack = [(x, y)]
                visited[x][y] = True
                while stack:
                    cx, cy = stack.pop()
                    island.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if 0 <= nx < w and 0 <= ny < h and not visited[nx][ny] and px[nx, ny][3] > 35:
                            visited[nx][ny] = True
                            stack.append((nx, ny))
                if len(island) > len(best_island):
                    best_island = island

    keep_set = set(best_island)
    for x in range(w):
        for y in range(h):
            if (x, y) not in keep_set:
                r, g, b, _ = px[x, y]
                px[x, y] = (r, g, b, 0)
    return rgba

def _extract_single_character(
    img: PILImage.Image,
    poly_norm: list[tuple[float, float]] | None,
) -> PILImage.Image:
    """Flood-fills strictly outside the character's dark cartoon outline and applies a soft whitish rim glow."""
    rgba = img.convert("RGBA")
    w, h = rgba.size

    if poly_norm:
        poly_mask = PILImage.new("L", (w, h), 0)
        pts = [(int(px * w), int(py * h)) for px, py in poly_norm]
        ImageDraw.Draw(poly_mask).polygon(pts, fill=255)
        r_ch, g_ch, b_ch, _ = rgba.split()
        rgba = PILImage.merge("RGBA", (r_ch, g_ch, b_ch, poly_mask))
        bbox0 = rgba.getbbox()
        if bbox0:
            rgba = rgba.crop(bbox0)
            w, h = rgba.size

    padded = PILImage.new("RGBA", (w + 6, h + 6), (0, 0, 0, 0))
    padded.paste(rgba, (3, 3))
    rgba = padded
    w, h = rgba.size
    px = rgba.load()

    visited = [[False] * h for _ in range(w)]
    stack = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]

    while stack:
        x, y = stack.pop()
        if x < 0 or x >= w or y < 0 or y >= h or visited[x][y]:
            continue
        visited[x][y] = True
        r, g, b, a = px[x, y]

        if a == 0:
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and not visited[nx][ny]:
                    stack.append((nx, ny))
            continue

        is_black_outline = (r < 105 and g < 105 and b < 105)
        if is_black_outline:
            continue

        px[x, y] = (r, g, b, 0)
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[nx][ny]:
                stack.append((nx, ny))

    rgba = _keep_largest_island(rgba)

    r_ch, g_ch, b_ch, a_ch = rgba.split()
    a_ch = a_ch.filter(ImageFilter.MinFilter(3))
    rgba = PILImage.merge("RGBA", (r_ch, g_ch, b_ch, a_ch))

    bbox = rgba.getbbox()
    cropped = rgba.crop(bbox) if bbox else rgba

    pad = 22
    cw, ch = cropped.size
    canvas = PILImage.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
    base_alpha = PILImage.new("L", (cw + pad * 2, ch + pad * 2), 0)
    base_alpha.paste(cropped.split()[3], (pad, pad))

    outer_alpha = base_alpha.filter(ImageFilter.GaussianBlur(11)).point(lambda v: int(v * 0.42))
    outer_glow = PILImage.new("RGBA", canvas.size, (255, 252, 255, 255))
    outer_glow.putalpha(outer_alpha)

    inner_alpha = base_alpha.filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.65))
    inner_glow = PILImage.new("RGBA", canvas.size, (255, 252, 255, 255))
    inner_glow.putalpha(inner_alpha)

    canvas = PILImage.alpha_composite(canvas, outer_glow)
    canvas = PILImage.alpha_composite(canvas, inner_glow)
    canvas.paste(cropped, (pad, pad), cropped)
    return canvas

def prepare_character_sprites() -> dict[str, Texture2D]:
    """Generates clean, exact body-contour sprites for Bubbles, Blossom, Buttercup, and Mojo Jojo."""
    assets_dir = os.path.join(BASE_DIR, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    sprites: dict[str, Texture2D] = {}
    cached = {key: os.path.join(assets_dir, f"v10_sprite_{key}.png")
              for key in ("bubbles", "blossom", "buttercup", "mojo")}
    if all(os.path.isfile(path) for path in cached.values()):
        for key, path in cached.items():
            sprites[key] = load_texture(path)
            set_texture_filter(sprites[key], TEXTURE_FILTER_BILINEAR)
        return sprites

    ppg_path = _find_asset("ppg") or _find_asset("pp")
    mojo_path = _find_asset("mojo")

    if ppg_path:
        ppg_img = PILImage.open(ppg_path).convert("RGBA")
        poly_specs = {
            "bubbles": [
                (0.02, 0.28), (0.375, 0.28), (0.375, 0.48), (0.402, 0.50),
                (0.402, 0.60), (0.35, 0.64), (0.33, 0.84), (0.04, 0.84)
            ],
            "blossom": [
                (0.36, 0.12), (0.65, 0.12), (0.65, 0.43), (0.59, 0.48),
                (0.59, 0.76), (0.39, 0.76), (0.39, 0.56), (0.33, 0.52), (0.33, 0.36)
            ],
            "buttercup": [
                (0.605, 0.32), (0.94, 0.32), (0.94, 0.84), (0.605, 0.84), (0.58, 0.55)
            ],
        }
        for key, poly in poly_specs.items():
            clean_im = _extract_single_character(ppg_img, poly)
            out_file = os.path.join(assets_dir, f"v10_sprite_{key}.png")
            clean_im.save(out_file)
            tex = load_texture(out_file)
            set_texture_filter(tex, TEXTURE_FILTER_BILINEAR)
            sprites[key] = tex

    if mojo_path:
        mojo_img = PILImage.open(mojo_path).convert("RGBA")
        clean_mojo = _extract_single_character(mojo_img, None)
        out_mojo = os.path.join(assets_dir, "v10_sprite_mojo.png")
        clean_mojo.save(out_mojo)
        tex = load_texture(out_mojo)
        set_texture_filter(tex, TEXTURE_FILTER_BILINEAR)
        sprites["mojo"] = tex

    return sprites

def draw_seamless_heart(cx: float, cy: float, scale: float, color):
    """Draws a 100% seamless concentric heart with zero vertical center line."""
    steps = 180
    center = Vector2(cx, cy + 2.5 * scale)
    pts: list[Vector2] = []
    for i in range(steps + 1):
        t = (i / steps) * 2.0 * math.pi
        dx = 16.0 * (math.sin(t) ** 3) * scale
        dy = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t)) * scale
        pts.append(Vector2(cx + dx, cy + dy))

    for i in range(steps):
        draw_triangle_ccw(center, pts[i + 1], pts[i], color)

    top_dip = Vector2(cx, cy - 5.0 * scale)
    bot_tip = Vector2(cx, cy + 17.0 * scale)
    draw_line_ex(top_dip, bot_tip, max(2.5, scale * 0.14), color)

def draw_star(cx: float, cy: float, radius: float, angle_deg: float, color, outline: bool = False):
    """Draws a crisp 5-pointed star."""
    pts = []
    for i in range(10):
        r = radius if i % 2 == 0 else radius * 0.42
        ang = math.radians(angle_deg + i * 36 - 90)
        pts.append(Vector2(cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    for i in range(10):
        draw_triangle_ccw(Vector2(cx, cy), pts[(i + 1) % 10], pts[i], color)
        if outline:
            draw_line_ex(pts[i], pts[(i + 1) % 10], 1.5, OUTLINE_BLACK)

def draw_sparkle_4pt(cx: float, cy: float, r: float, color):
    """Draws a 4-point star sparkle."""
    ir = r * 0.25
    top, bot = Vector2(cx, cy - r), Vector2(cx, cy + r)
    lft, rgt = Vector2(cx - r, cy), Vector2(cx + r, cy)
    c1, c2 = Vector2(cx - ir, cy - ir), Vector2(cx + ir, cy - ir)
    c3, c4 = Vector2(cx + ir, cy + ir), Vector2(cx - ir, cy + ir)
    center = Vector2(cx, cy)
    for a, b in [(top, c2), (c2, rgt), (rgt, c3), (c3, bot), (bot, c4), (c4, lft), (lft, c1), (c1, top)]:
        draw_triangle_ccw(center, b, a, color)

def draw_intro_white_aura(cx: float, cy: float, anim_t: float, phase: float = 0.0):
    """Draws a gentle, breathing whitish ambient glow behind each character on the first screen."""
    pulse = 1.0 + 0.05 * math.sin(anim_t * 3.0 + phase)
    for rad, alpha in [(82, 16), (62, 24), (44, 32)]:
        draw_circle(int(cx), int(cy), rad * pulse, (255, 250, 253, alpha))

def draw_cartoon_beam_trail(start_x: float, start_y: float, end_x: float, end_y: float, color, width_end: float, anim_t: float):
    """Draws a sleek, longer, translucent pastel trail that fades out smoothly from the bottom as characters fly away."""
    dx = end_x - start_x
    dy = end_y - start_y
    length = math.hypot(dx, dy)
    if length < 2.0:
        return
    nx, ny = -dy / length, dx / length

    tail_lift = min(max((anim_t - 0.25) / 1.15, 0.0), 0.72)
    fade_out = max(1.0 - max((anim_t - 0.72) / 0.63, 0.0), 0.0)

    main_pastel = lighten_color(color, 0.24)
    inner_glow = lighten_color(color, 0.56)

    segments = 24
    layers = [
        (1.65, 92, main_pastel),
        (1.12, 148, main_pastel),
        (0.58, 192, inner_glow),
    ]
    for scale_w, max_alpha, col in layers:
        for s in range(segments):
            f0 = tail_lift + (1.0 - tail_lift) * (s / segments)
            f1 = tail_lift + (1.0 - tail_lift) * ((s + 1) / segments)
            seg_t = ((s + 0.5) / segments) ** 1.4
            alpha = int(max_alpha * seg_t * fade_out)
            if alpha <= 1:
                continue

            w0 = (5.0 + (width_end - 5.0) * f0) * scale_w
            w1 = (5.0 + (width_end - 5.0) * f1) * scale_w
            x0, y0 = start_x + dx * f0, start_y + dy * f0
            x1, y1 = start_x + dx * f1, start_y + dy * f1

            c = with_alpha(col, alpha)
            p1 = Vector2(x0 + nx * w0, y0 + ny * w0)
            p2 = Vector2(x0 - nx * w0, y0 - ny * w0)
            p3 = Vector2(x1 - nx * w1, y1 - ny * w1)
            p4 = Vector2(x1 + nx * w1, y1 + ny * w1)
            draw_triangle_ccw(p1, p2, p3, c)
            draw_triangle_ccw(p1, p3, p4, c)

    for i in range(1, 7):
        frac = tail_lift + (1.0 - tail_lift) * (0.32 + 0.65 * (i / 7.0))
        sx = start_x + dx * frac + math.sin(anim_t * 14.0 + i * 2.1) * 10.0
        sy = start_y + dy * frac + math.cos(anim_t * 14.0 + i * 2.1) * 10.0
        sp_alpha = int(215 * (i / 7.0) * fade_out)
        if sp_alpha > 4:
            draw_sparkle_4pt(sx, sy, 4.5 + 3.5 * (i / 7.0), with_alpha(inner_glow, sp_alpha))

def draw_sprite_key(sprites: dict[str, Texture2D], key: str, cx: int, cy: int, size: int, tint=WHITE, tilt=0):
    """Draws a character sprite centered at (cx, cy) with proportional body scale across all 4 characters."""
    tex = sprites.get(key)
    if tex and tex.id > 0:
        scale_comp = {
            "bubbles":   2.32,
            "blossom":   2.75,
            "buttercup": 2.32,
            "mojo":      2.42,
        }.get(key, 2.35)
        aspect = tex.width / max(tex.height, 1)
        draw_h = size * scale_comp
        draw_w = draw_h * aspect
        src = Rectangle(0, 0, float(tex.width), float(tex.height))
        dst = Rectangle(cx, cy, draw_w, draw_h)
        draw_texture_pro(tex, src, dst, Vector2(draw_w / 2, draw_h / 2), tilt, tint)


def draw_empty(font, sprites, t, x, y, width, height, message, title="No data yet"):
    """Stagger the four existing sprites in a floating wave above the message."""
    mid = x + width / 2
    size = min(38, width / 15, max(12, (height - 86) / 4.2))
    center = y + height / 2 - 34
    colors = (BUBBLES_BLUE, BLOSSOM_PINK, BUTTERCUP_GREEN, MOJO_PURPLE)
    for i, key in enumerate(("bubbles", "blossom", "buttercup", "mojo")):
        phase = 2.5 * t - i * 0.88
        rise = math.sin(phase)
        px = mid + (i - 1.5) * size * 3.18 + math.cos(phase) * size * .13
        py = center - rise * size * .25
        draw_ellipse(int(px), int(center + size * 1.53), size * (.62 - rise * .11),
                     size * .105, with_alpha(colors[i], 100 - rise * 36))
        draw_sprite_key(sprites, key, px, py, size, tilt=5 * math.cos(phase))
        draw_sparkle_4pt(px - size * 1.32, py - size * .73, size * (.14 + .07 * rise), colors[i])
    baseline = center + size * 1.65 + 6
    for line, top, fs, col in [(title, baseline, 21, TEXT_LIGHT), (message, baseline + 29, 15, TEXT_MUTED)]:
        while fs > 11 and measure_text_ex(font, line, fs, 1).x > width - 20:
            fs -= 1
        draw_ui_text(font, line, mid - measure_text_ex(font, line, fs, 1).x / 2, top, fs, col)


def draw_skeleton(font, label, t, x=270, y=88, width=986, sprites=None):
    draw_ui_text(font, label, x, y, 21, TEXT_LIGHT)
    for i in range(3):
        left = x + i * (width + 14) / 3
        draw_rectangle_rounded(Rectangle(left, y + 50, (width - 28)/3, 108), .18, 10, CARD_BG)
        for j, length in enumerate((.12, .2)):
            glow = 65 + 35 * math.sin(t * 4 - i * .7 - j * .3)
            draw_rectangle_rounded(Rectangle(left + 18, y + 73 + 36*j, width * length, 17),
                                   .7, 8, with_alpha(BUBBLES_BLUE, glow))
    draw_rectangle_rounded(Rectangle(x, y + 178, width, 338), .07, 10, CARD_BG)
    for row in range(7):
        for col, (left, length) in enumerate(((.03,.12),(.21,.23),(.52,.20),(.82,.13))):
            glow = 50 + 26 * math.sin(t * 4 - row * .42 - col * .8)
            draw_rectangle_rounded(Rectangle(x + width * left, y + 202 + 44*row, width * length, 16),
                                   .8, 8, with_alpha(TEXT_MUTED, glow))
    if sprites is not None:
        card_w = min(560, width - 40)
        card_h = 228
        cx0 = x + (width - card_w) / 2.0
        cy0 = y + 225
        draw_rectangle_rounded(Rectangle(cx0, cy0, card_w, card_h), 0.12, 14, with_alpha(VIOLET_DARK, 240))
        draw_rectangle_rounded_lines(Rectangle(cx0, cy0, card_w, card_h), 0.12, 14, BUBBLES_BLUE)
        mid_x = cx0 + card_w / 2.0
        sprite_y = cy0 + 82
        colors = (BUBBLES_BLUE, BLOSSOM_PINK, BUTTERCUP_GREEN, MOJO_PURPLE)
        for i, key in enumerate(("bubbles", "blossom", "buttercup", "mojo")):
            phase = t * 5.2 - i * 0.9
            px = mid_x + (i - 1.5) * 108 + math.cos(phase) * 7.0
            py = sprite_y - math.sin(phase) * 11.0
            draw_circle(int(px), int(py), 34, with_alpha(colors[i], 38))
            draw_sprite_key(sprites, key, int(px), int(py), 32, tilt=7 * math.cos(phase))
            draw_sparkle_4pt(px - 34, py - 22, 4.5 + 2.0 * math.sin(phase), colors[i])
        dots = "." * (int(t * 3.0) % 4)
        status = f"{label}{dots}"
        stw = measure_text_ex(font, status, 18, 1.0).x
        draw_ui_text(font, status, mid_x - stw / 2.0, cy0 + 148, 18, TEXT_LIGHT)
        bar_w = card_w - 84
        bar_x = cx0 + 42
        bar_y = cy0 + 184
        draw_rectangle_rounded(Rectangle(bar_x, bar_y, bar_w, 12), 0.5, 8, CARD_ALT_BG)
        sweep = ((t * 1.15) % 1.0)
        fill_w = bar_w * 0.34
        fill_x = bar_x + sweep * (bar_w - fill_w)
        draw_rectangle_rounded(Rectangle(fill_x, bar_y, fill_w, 12), 0.5, 8, BLOSSOM_PINK)


def draw_character_scan_overlay(font, sprites, label, mode, progress, t, x, y, width, height, role_key=None):
    """Renders a translucent cyber scanning/loading HUD featuring Vaultify's characters."""
    p = max(0.0, min(1.0, progress))
    fade_in = min(1.0, p / 0.14) if p < 0.14 else 1.0
    fade_out = min(1.0, (1.0 - p) / 0.22) if p > 0.78 else 1.0
    fade = max(0.0, min(fade_in, fade_out))
    if fade <= 0.02:
        return
    eased = 1.0 - (1.0 - min(1.0, p / 0.85)) ** 2

    if mode == "check":
        check_fade = min(1.0, (1.0 - p) / 0.22) if p > 0.78 else 1.0
        draw_rectangle_rounded(Rectangle(x, y, width, height), 0.12, 14, with_alpha(VIOLET_DARK, int(252 * check_fade)))
        draw_rectangle_rounded_lines(Rectangle(x, y, width, height), 0.12, 14, with_alpha(BUBBLES_BLUE, int(255 * check_fade)))
        mid_x = x + width / 2.0
        mid_y = y + height / 2.0 - 16
        skey = role_key or "blossom"
        accent = {
            "blossom": BLOSSOM_PINK,
            "bubbles": BUBBLES_BLUE,
            "buttercup": BUTTERCUP_GREEN,
            "mojo": MOJO_PURPLE,
        }.get(skey, BUBBLES_BLUE)
        ring_r = 46.0 + 4.0 * math.sin(t * 10.0)
        draw_circle(int(mid_x), int(mid_y), ring_r, with_alpha(accent, int(48 * check_fade)))
        draw_circle_lines(int(mid_x), int(mid_y), ring_r + 8, with_alpha(BUBBLES_BLUE, int(235 * check_fade)))
        draw_circle_lines(int(mid_x), int(mid_y), ring_r + 16, with_alpha(accent, int(165 * check_fade)))
        for k in range(4):
            ang = t * 4.5 + k * (math.pi / 2.0)
            p1 = Vector2(mid_x + math.cos(ang) * (ring_r + 2), mid_y + math.sin(ang) * (ring_r + 2))
            p2 = Vector2(mid_x + math.cos(ang) * (ring_r + 18), mid_y + math.sin(ang) * (ring_r + 18))
            draw_line_ex(p1, p2, 2.5, with_alpha(TOXIC_GREEN, int(235 * check_fade)))
        scan_y = (mid_y - 42) + ((t * 140.0) % 84.0)
        draw_line_ex(Vector2(mid_x - 62, scan_y), Vector2(mid_x + 62, scan_y), 2.5, with_alpha(TOXIC_GREEN, int(220 * check_fade)))
        draw_sprite_key(sprites, skey, int(mid_x), int(mid_y + math.sin(t * 9.0) * 4.0), 34, tint=with_alpha(WHITE, int(255 * check_fade)))
        ttl = label.upper()
        tw = measure_text_ex(font, ttl, 16, 1.4).x
        draw_ui_text(font, ttl, mid_x - tw / 2.0, y + height - 62, 16, with_alpha(BUBBLES_BLUE, int(255 * check_fade)), spacing=1.4)
        bar_w = min(280.0, width - 64.0)
        bar_x = mid_x - bar_w / 2.0
        bar_y = y + height - 34
        draw_rectangle_rounded(Rectangle(bar_x, bar_y, bar_w, 10), 0.5, 8, with_alpha(CARD_ALT_BG, int(235 * check_fade)))
        draw_rectangle_rounded(Rectangle(bar_x, bar_y, max(12.0, bar_w * eased), 10), 0.5, 8, with_alpha(accent, int(250 * check_fade)))
        return

    draw_rectangle_rounded(Rectangle(x, y, width, height), 0.04, 10, with_alpha(VIOLET_DARK, int(195 * fade)))
    card_w = min(680.0 if mode == "scan" else 560.0, width - 36.0)
    card_h = 336.0 if mode == "scan" else 238.0
    cx0 = x + (width - card_w) / 2.0
    cy0 = y + (height - card_h) / 2.0
    draw_rectangle_rounded(Rectangle(cx0, cy0, card_w, card_h), 0.09, 14, with_alpha(CARD_BG, int(248 * fade)))
    draw_rectangle_rounded_lines(Rectangle(cx0, cy0, card_w, card_h), 0.09, 14, with_alpha(BUBBLES_BLUE, int(255 * fade)))
    draw_rectangle_rounded_lines(Rectangle(cx0 + 3, cy0 + 3, card_w - 6, card_h - 6), 0.09, 14, with_alpha(BLOSSOM_PINK, int(130 * fade)))

    # Subtle cyber grid & neon sweep line inside scanner viewport
    stage_top = cy0 + 54
    stage_h = 166.0 if mode == "scan" else 96.0
    draw_rectangle_rounded(Rectangle(cx0 + 20, stage_top, card_w - 40, stage_h), 0.1, 10, with_alpha(VIOLET_DARK, int(210 * fade)))
    for gx in range(int(cx0 + 44), int(cx0 + card_w - 24), 44):
        draw_line(gx, int(stage_top + 6), gx, int(stage_top + stage_h - 6), with_alpha(BUBBLES_BLUE, int(28 * fade)))
    for gy in range(int(stage_top + 24), int(stage_top + stage_h - 8), 28):
        draw_line(int(cx0 + 26), gy, int(cx0 + card_w - 26), gy, with_alpha(BUBBLES_BLUE, int(28 * fade)))

    sweep_u = 0.5 + 0.5 * math.sin(t * 5.0)
    beam_x = cx0 + 30 + sweep_u * (card_w - 60)
    draw_rectangle(int(beam_x - 16), int(stage_top + 4), 32, int(stage_h - 8), with_alpha(BUBBLES_BLUE, int(34 * fade)))
    draw_line_ex(Vector2(beam_x, stage_top + 4), Vector2(beam_x, stage_top + stage_h - 4), 3.0, with_alpha(TOXIC_GREEN if mode == "scan" else BUBBLES_BLUE, int(225 * fade)))

    # Header title + C++ badge
    draw_ui_text(font, label, cx0 + 24, cy0 + 18, 20, with_alpha(TEXT_LIGHT, int(255 * fade)))
    badge_txt = "CYBER SCAN" if mode == "scan" else "PROCESSING"
    bw = measure_text_ex(font, badge_txt, 12, 1.2).x + 22
    draw_rectangle_rounded(Rectangle(cx0 + card_w - bw - 22, cy0 + 16, bw, 24), 0.5, 8, with_alpha(BLOSSOM_PINK if mode == "scan" else MOJO_PURPLE, int(220 * fade)))
    draw_ui_text(font, badge_txt, cx0 + card_w - bw - 11, cy0 + 22, 12, with_alpha(WHITE, int(255 * fade)), spacing=1.2)

    mid_y = stage_top + stage_h / 2.0
    if mode == "scan":
        # Heroes patrol & radar on left/center; Mojo tracked in cyber target lock on right
        radar_r = 22.0 + ((t * 75.0) % 58.0)
        radar_a = int(max(0.0, 1.0 - (radar_r - 22.0) / 58.0) * 170 * fade)
        heroes = [
            ("bubbles",   cx0 + card_w * 0.20, mid_y + math.sin(t * 6.0) * 12.0,       BUBBLES_BLUE),
            ("blossom",   cx0 + card_w * 0.40, mid_y + math.cos(t * 6.5) * 11.0 - 4.0, BLOSSOM_PINK),
            ("buttercup", cx0 + card_w * 0.60, mid_y - math.sin(t * 7.0) * 12.0,       BUTTERCUP_GREEN),
        ]
        draw_circle_lines(int(heroes[0][1]), int(heroes[0][2]), radar_r, with_alpha(BUBBLES_BLUE, radar_a))
        for skey, hx, hy, hcol in heroes:
            draw_circle(int(hx), int(hy), 34, with_alpha(hcol, int(44 * fade)))
            draw_sprite_key(sprites, skey, int(hx), int(hy), 35, tint=with_alpha(WHITE, int(255 * fade)), tilt=8 * math.cos(t * 5.0))
            draw_sparkle_4pt(hx - 34, hy - 22, 5.0, with_alpha(hcol, int(220 * fade)))

        mx = cx0 + card_w * 0.82
        my = mid_y + math.sin(t * 7.5) * 8.0
        draw_circle(int(mx), int(my), 42, with_alpha(MOJO_PURPLE, int(48 * fade)))
        draw_circle_lines(int(mx), int(my), 44, with_alpha(TOXIC_GREEN, int(230 * fade)))
        for k in range(4):
            ang = t * 3.8 + k * (math.pi / 2.0)
            p1 = Vector2(mx + math.cos(ang) * 34, my + math.sin(ang) * 34)
            p2 = Vector2(mx + math.cos(ang) * 50, my + math.sin(ang) * 50)
            draw_line_ex(p1, p2, 2.5, with_alpha(TOXIC_GREEN, int(235 * fade)))
        draw_sprite_key(sprites, "mojo", int(mx), int(my), 36, tint=with_alpha(WHITE, int(255 * fade)), tilt=-6 * math.sin(t * 6.0))

        stage_txt = (
            "Stage 1/3: Parsing identities & access logs..." if eased < 0.34
            else ("Stage 2/3: Evaluating 4x5 RBAC permission matrix..." if eased < 0.68
                  else "Stage 3/3: Running C++ anomaly detection & risk scoring...")
        )
        draw_ui_text(font, stage_txt, cx0 + 24, stage_top + stage_h + 18, 15, with_alpha(BUBBLES_BLUE, int(245 * fade)))
    else:
        colors = (BUBBLES_BLUE, BLOSSOM_PINK, BUTTERCUP_GREEN, MOJO_PURPLE)
        for i, key in enumerate(("bubbles", "blossom", "buttercup", "mojo")):
            phase = t * 6.0 - i * 0.85
            px = cx0 + card_w * (0.20 + i * 0.20)
            py = mid_y - math.sin(phase) * 9.0
            draw_circle(int(px), int(py), 26, with_alpha(colors[i], int(40 * fade)))
            draw_sprite_key(sprites, key, int(px), int(py), 27, tint=with_alpha(WHITE, int(255 * fade)), tilt=6 * math.cos(phase))

    # Progress bar + percent
    bar_x = cx0 + 24
    bar_w = card_w - 102
    bar_y = cy0 + card_h - 44
    draw_rectangle_rounded(Rectangle(bar_x, bar_y, bar_w, 16), 0.5, 8, with_alpha(CARD_ALT_BG, int(235 * fade)))
    fill_col = BUTTERCUP_GREEN if eased > 0.92 else (BLOSSOM_PINK if mode == "scan" else BUBBLES_BLUE)
    draw_rectangle_rounded(Rectangle(bar_x, bar_y, max(18.0, bar_w * eased), 16), 0.5, 8, with_alpha(fill_col, int(245 * fade)))
    pct = f"{int(eased * 100):3d}%"
    draw_ui_text(font, pct, bar_x + bar_w + 14, bar_y - 1, 16, with_alpha(TEXT_LIGHT, int(255 * fade)))


def draw_pending_user(font, pending, t, x=270, width=986, sprites=None):
    uid, name, role = pending
    scale = max(1.0, width / 986.0)
    draw_rectangle_rounded(Rectangle(x, 116, width, 75), .2, 10, CARD_BG)
    if sprites is not None:
        skey = {"ADMIN": "blossom", "MANAGER": "bubbles", "EMPLOYEE": "buttercup", "GUEST": "mojo"}.get(role, "blossom")
        draw_sprite_key(sprites, skey, int(x + 760 * scale), int(152 + math.sin(t * 7.0) * 4.0), 22)
    for offset, text, color in [(22, uid, TEXT_LIGHT), (150, name, TEXT_LIGHT),
                                (540, role, BUBBLES_BLUE), (820, "Saving", STAR_YELLOW)]:
        draw_ui_text(font, text, x + offset * scale, 143, 17, color)
    for i in range(3):
        draw_circle(int(x + 898 * scale) + i * 12, int(154 - 3 * math.sin(7*t - i)), 3, STAR_YELLOW)

def generate_captcha_challenge() -> tuple[str, str, list[str]]:
    """Generates a 3x3 tile grid with 3 matching tiles of a target character."""
    targets = [
        ("blossom", "Blossom"),
        ("bubbles", "Bubbles"),
        ("buttercup", "Buttercup"),
        ("mojo", "Mojo Jojo"),
    ]
    t_key, t_name = random.choice(targets)
    others = [k for k, _ in targets if k != t_key]
    tiles = [t_key, t_key, t_key] + [random.choice(others) for _ in range(6)]
    random.shuffle(tiles)
    return t_key, t_name, tiles

# ================= AUTHENTICATION HELPER (EXACT USERNAME / PASSWORD / ROLE FEEDBACK) =================

def ensure_system_data_loaded(system: VaultifySystem, *, persist=True) -> tuple[int, int, int, int]:
    ul, us = system.load_users()
    pl, ps = system.load_permissions()
    system.load_inputs()
    system.load_history()
    system.load_review()
    system.update_risk_scores(persist=persist)
    return ul, us, pl, ps

def reload_files(system):
    """Stage a complete reload before replacing the active session's data."""
    candidate = type(system)(system.data_dir)
    try:
        ensure_system_data_loaded(candidate, persist=False)
    except (OSError, ValueError) as exc:
        system.reload_errors = [f"Cannot reload files. {exc}"]
        return system
    problems = [msg for name, group in candidate.issues.items() if name != "requests.txt" for msg in group]
    if not candidate.users:
        problems.append("users.txt - no valid accounts")
    if len(candidate.resources) != 5:
        problems.append("permissions.txt - expected five resource rows")
    if not candidate.requests:
        problems.extend(candidate.issues.get("requests.txt", []))
        problems.append("requests.txt - no valid requests")
    if len(candidate.history) < len(system.history):
        problems.append("access_history.txt - fewer checks than the current session")
    if candidate.analysis_error:
        problems.append(candidate.analysis_error)
    if problems:
        system.reload_errors = problems
        return system
    candidate.batch = system.batch
    candidate.batch_filename = system.batch_filename
    candidate.batch_label = system.batch_label
    candidate.batch_skipped = system.batch_skipped
    if "batch" in system.issues:
        candidate.issues["batch"] = system.issues["batch"]
    candidate.save_locks()
    return candidate


def file_preview(system, index, errors):
    """Expose only display fields. Credentials must never appear in the table."""
    if index == 0:
        return ([(20, "ID"), (156, "Username"), (500, "Role"), (720, "Status")],
                [(u.user_id, u.username[:30], u.role.name, "LOCKED" if u.locked else "Active")
                 for u in system.users])
    if index == 1:
        return ([(20, "Resource")] + [(302 + 165 * r.value, r.name) for r in Role],
                [(name, *("Allow" if row[i] else "Deny" for row in system.permission_matrix))
                 for i, name in enumerate(system.resources)])
    if index == 2:
        names = {int(u.user_id.lstrip("U")): u.username for u in system.users}
        ids = {int(u.user_id.lstrip("U")): u.user_id for u in system.users}
        return ([(20, "Line"), (100, "Time"), (240, "ID"), (380, "Resource"), (655, "Registered user")],
                [(n, time, ids.get(uid, f"U{uid:03d}"), resource, names.get(uid, "No match")) for n, time, uid, resource in system.requests])
    if index == 3:
        return ([(20, "Rule"), (325, "Condition"), (760, "Severity")],
                [(rule, f"{a:02d}:00 to {b:02d}:00" if rule == "OFF_HOURS" else
                  f"{a} {'denials' if rule == 'REPEATED_DENIALS' else 'resources'} in {b} seconds",
                  SEVERITIES[severity]) for rule, (a, b, severity) in system.rules.items()])
    return [(20, "File and line")], [(msg,) for msg in errors]

def authenticate_with_detailed_errors(system, raw_username, raw_password, selected_role):
    if selected_role is None:
        return None, "Select a character role first."
    return system.authenticate(raw_username, raw_password, selected_role)

def history_rows(system, hidden, demo_hidden, mode):
    demo = not system.history and not demo_hidden and not system.history_error
    rows = DEMO_HISTORY if demo else system.history[hidden:]
    return [r for r in reversed(rows) if mode == "ALL" or r.granted == (mode == "GRANTED")], demo

def access_candidates(system, actor, query):
    query = query.strip().lower()
    return [(i, u) for i, u in enumerate(system.users)
            if (actor.role in (Role.ADMIN, Role.MANAGER) or u is actor)
            and (query in u.username.lower() or query in u.user_id.lower())]

# ================= CUSTOM RAYLIB VECTOR ICONS FOR DASHBOARD & TABS =================

def draw_icon_heart(cx: float, cy: float, r: float, color):
    draw_circle(int(cx - r * 0.42), int(cy - r * 0.25), r * 0.48, color)
    draw_circle(int(cx + r * 0.42), int(cy - r * 0.25), r * 0.48, color)
    draw_triangle_ccw(
        Vector2(cx - r * 0.90, cy - r * 0.08),
        Vector2(cx + r * 0.90, cy - r * 0.08),
        Vector2(cx, cy + r * 0.95),
        color,
    )

def draw_icon_bubble(cx: float, cy: float, r: float, color):
    draw_circle(int(cx), int(cy), r, with_alpha(color, 75))
    draw_circle_lines(int(cx), int(cy), r, color)
    draw_circle_lines(int(cx), int(cy), r - 1.2, color)
    draw_circle(int(cx - r * 0.35), int(cy - r * 0.35), r * 0.24, WHITE)

def draw_icon_bolt(cx: float, cy: float, r: float, color):
    p1 = Vector2(cx + r * 0.18, cy - r * 0.95)
    p2 = Vector2(cx - r * 0.55, cy + r * 0.08)
    p3 = Vector2(cx + r * 0.05, cy + r * 0.08)
    p4 = Vector2(cx - r * 0.18, cy + r * 0.95)
    p5 = Vector2(cx + r * 0.58, cy - r * 0.10)
    p6 = Vector2(cx - r * 0.04, cy - r * 0.10)
    draw_triangle_ccw(p1, p2, p3, color)
    draw_triangle_ccw(p1, p3, p6, color)
    draw_triangle_ccw(p6, p3, p5, color)
    draw_triangle_ccw(p3, p4, p5, color)

def draw_icon_crown_m(cx: float, cy: float, r: float, purple_col, green_col):
    base_y = cy + r * 0.65
    top_y = cy - r * 0.55
    mid_y = cy + r * 0.05
    p_bl = Vector2(cx - r * 0.85, base_y)
    p_br = Vector2(cx + r * 0.85, base_y)
    p_tl = Vector2(cx - r * 0.85, top_y)
    p_tm = Vector2(cx, top_y - r * 0.25)
    p_tr = Vector2(cx + r * 0.85, top_y)
    p_vl = Vector2(cx - r * 0.38, mid_y)
    p_vr = Vector2(cx + r * 0.38, mid_y)

    draw_triangle_ccw(p_bl, p_tl, p_vl, purple_col)
    draw_triangle_ccw(p_bl, p_vl, p_tm, purple_col)
    draw_triangle_ccw(p_bl, p_tm, p_br, purple_col)
    draw_triangle_ccw(p_tm, p_vr, p_br, purple_col)
    draw_triangle_ccw(p_vr, p_tr, p_br, purple_col)

    draw_circle(int(p_tl.x), int(p_tl.y - 2), 2.5, green_col)
    draw_circle(int(p_tm.x), int(p_tm.y - 2), 3.0, green_col)
    draw_circle(int(p_tr.x), int(p_tr.y - 2), 2.5, green_col)

def draw_icon_lock(cx: float, cy: float, r: float, color):
    draw_circle_lines(int(cx), int(cy - r * 0.25), r * 0.45, color)
    draw_rectangle_rounded(Rectangle(cx - r * 0.65, cy - r * 0.15, r * 1.3, r * 1.05), 0.25, 6, color)
    draw_circle(int(cx), int(cy + r * 0.32), r * 0.16, VIOLET_DARK)

def draw_icon_grid(cx: float, cy: float, r: float, color):
    step = r * 0.65
    sz = r * 0.48
    for row in (-1, 0, 1):
        for col in (-1, 0, 1):
            draw_rectangle(int(cx + col * step - sz / 2), int(cy + row * step - sz / 2), int(sz), int(sz), color)

def draw_nav_icon(icon_name: str, cx: float, cy: float, r: float, color):
    if icon_name == "dashboard":
        draw_triangle_ccw(Vector2(cx, cy - r * 0.9), Vector2(cx - r * 0.9, cy - r * 0.05), Vector2(cx + r * 0.9, cy - r * 0.05), color)
        draw_rectangle(int(cx - r * 0.6), int(cy - r * 0.05), int(r * 1.2), int(r * 0.85), color)
    elif icon_name == "heart":
        draw_icon_heart(cx, cy, r * 0.85, color)
    elif icon_name == "lock":
        draw_icon_lock(cx, cy, r * 0.85, color)
    elif icon_name == "grid":
        draw_icon_grid(cx, cy, r * 0.85, color)
    elif icon_name == "history":
        draw_circle_lines(int(cx), int(cy), r * 0.85, color)
        draw_line_ex(Vector2(cx, cy), Vector2(cx, cy - r * 0.5), 2.0, color)
        draw_line_ex(Vector2(cx, cy), Vector2(cx + r * 0.42, cy + r * 0.15), 2.0, color)
    elif icon_name == "crown":
        draw_icon_crown_m(cx, cy, r * 0.85, color, TOXIC_GREEN)
    elif icon_name == "report":
        draw_rectangle_rounded(Rectangle(cx - r * 0.62, cy - r * 0.82, r * 1.24, r * 1.64), 0.2, 4, color)
        draw_line_ex(Vector2(cx - r * 0.35, cy - r * 0.3), Vector2(cx + r * 0.35, cy - r * 0.3), 1.8, VIOLET_DARK)
        draw_line_ex(Vector2(cx - r * 0.35, cy + r * 0.1), Vector2(cx + r * 0.35, cy + r * 0.1), 1.8, VIOLET_DARK)
        draw_line_ex(Vector2(cx - r * 0.35, cy + r * 0.5), Vector2(cx + r * 0.15, cy + r * 0.5), 1.8, VIOLET_DARK)
    elif icon_name == "help":
        draw_circle_lines(int(cx), int(cy), r * 0.85, color)
        draw_circle(int(cx), int(cy + r * 0.42), 1.8, color)
        draw_line_ex(Vector2(cx, cy - r * 0.35), Vector2(cx, cy + r * 0.12), 2.2, color)

def draw_check_symbol(cx: float, cy: float, r: float, color):
    draw_line_ex(Vector2(cx - r * 0.65, cy + r * 0.05), Vector2(cx - r * 0.15, cy + r * 0.58), 3.4, color)
    draw_line_ex(Vector2(cx - r * 0.15, cy + r * 0.58), Vector2(cx + r * 0.72, cy - r * 0.52), 3.4, color)

def draw_cross_symbol(cx: float, cy: float, r: float, color):
    draw_line_ex(Vector2(cx - r * 0.52, cy - r * 0.52), Vector2(cx + r * 0.52, cy + r * 0.52), 3.4, color)
    draw_line_ex(Vector2(cx + r * 0.52, cy - r * 0.52), Vector2(cx - r * 0.52, cy + r * 0.52), 3.4, color)

def draw_styled_button(
    font: Font,
    rect: Rectangle,
    label: str,
    mpos: Vector2,
    fill_col,
    border_col=None,
    text_col=WHITE,
    font_size: int = 16,
    disabled: bool = False,
) -> bool:
    hovered = (not disabled) and check_collision_point_rec(mpos, rect)
    if disabled:
        bg = (45, 38, 78, 170)
        bdr = (80, 72, 120, 170)
        tcol = TEXT_MUTED
    else:
        bg = lighten_color(fill_col, 0.16) if hovered else fill_col
        bdr = border_col if border_col is not None else lighten_color(fill_col, 0.38)
        tcol = text_col

    draw_rectangle_rounded(rect, 0.25, 10, bg)
    draw_rectangle_rounded_lines(rect, 0.25, 10, bdr)

    tw = measure_text_ex(font, label, float(font_size), 1.0).x
    tx = rect.x + (rect.width - tw) / 2.0
    ty = rect.y + (rect.height - font_size) / 2.0
    draw_ui_text(font, label, tx, ty, float(font_size), tcol)
    return hovered and is_mouse_button_pressed(MOUSE_BUTTON_LEFT)

# ================= BACKEND COUNTING & PERSISTENCE HELPERS =================

def get_dashboard_counts(system: VaultifySystem) -> tuple[int, int, int, int, int, list[int]]:
    threshold = getattr(system, "ALERT_THRESHOLD", 5)
    total_users = len(system.users)
    flagged_users = sum(1 for u in system.users if u.failed_attempts >= threshold or u.locked)
    safe_users = max(0, total_users - flagged_users)

    history = getattr(system, "history", [])
    granted_count = sum(1 for rec in history if getattr(rec, "granted", False))
    denied_from_history = sum(1 for rec in history if not getattr(rec, "granted", True))
    total_denied = denied_from_history

    resources = system.resources
    denied_per_res = [0] * len(resources)
    for rec in history:
        if not getattr(rec, "granted", True):
            r_name = getattr(rec, "resource", "")
            if r_name in resources:
                denied_per_res[resources.index(r_name)] += 1

    return total_users, granted_count, safe_users, flagged_users, total_denied, denied_per_res

def persist_permission_matrix(system: VaultifySystem, draft=None) -> tuple[bool, str]:
    try:
        if len(system.resources) != 5 or system.issues.get("permissions.txt"):
            return False, "Repair permission rows in Data Files before saving."
        matrix = system.permission_matrix if draft is None else draft
        rows = []
        for c_idx, res_name in enumerate(system.resources):
            vals = ",".join(str(matrix[r.value][c_idx]) for r in Role)
            rows.append(f"{res_name},{vals}\n")
        atomic_write(system.permissions_path, "".join(rows))
        return True, "Saved updated permissions to data/permissions.txt"
    except Exception as exc:
        return False, f"Failed to save permissions: {exc}"

def draw_records(font, x, y, width, height, headers, rows, scroll, empty, sprites, t):
    """Scrollable text table shared by data diagnostics, alerts and batch decisions."""
    draw_rectangle_rounded(Rectangle(x, y, width, height), 0.06, 10, CARD_BG)
    col_scale = max(1.0, width / 986.0)
    scaled_headers = [(20 if offset <= 20 else offset * col_scale, title) for offset, title in headers]
    for offset, title in scaled_headers:
        draw_ui_text(font, title, x + offset, y + 14, 15, BUBBLES_BLUE)
    draw_line(int(x + 14), int(y + 42), int(x + width - 14), int(y + 42), CARD_BORDER)
    count = max(1, int((height - 78) // 34))
    scroll = max(0, min(len(rows) - count, scroll - int(get_mouse_wheel_move())))
    if not rows:
        title = "All clear" if empty.startswith(("No current alerts", "No file issues")) else "No data yet"
        draw_empty(font, sprites, t, x, y + 44, width, height - 44, empty, title)
    for i, values in enumerate(rows[scroll:scroll + count]):
        top = y + 50 + 34 * i
        if i % 2:
            draw_rectangle_rounded(Rectangle(x + 10, top - 3, width - 20, 31), 0.15, 6, CARD_ALT_BG)
        for (offset, _), value in zip(scaled_headers, values):
            color = TOXIC_GREEN if value in ("DENIED", "HIGH", "CRITICAL", "LOCKED") else TEXT_LIGHT
            draw_ui_text(font, str(value), x + offset, top + 3, 15, color)
    if rows:
        draw_ui_text(font, f"{scroll+1}-{min(len(rows), scroll+count)} of {len(rows)}", x + 18, y + height - 24, 13, TEXT_MUTED)
    return scroll


def draw_heatmap(font, x, y, width, data):
    total = sum(sum(row) for row in data.heatmap)
    peak = max(max(row) for row in data.heatmap)
    draw_ui_text(font, f"{total} requests   /   4-hour blocks   /   Dark cells have no requests", x, y, 16, TEXT_MUTED)
    cell_w = (width - 220) / 6
    for j in range(6):
        draw_ui_text(font, f"{4*j:02d}-{4*j+3:02d}", x + 220 + j * cell_w + 28, y + 48, 16, BUBBLES_BLUE)
    for i, resource in enumerate(STANDARD):
        top = y + 80 + i * 68
        draw_ui_text(font, resource, x, top + 19, 15, TEXT_LIGHT)
        for j, value in enumerate(data.heatmap[i]):
            left = x + 220 + j * cell_w
            fill = with_alpha(BUBBLES_BLUE, 65 + int(190 * value / peak)) if value else CARD_BG
            draw_rectangle_rounded(Rectangle(left, top, cell_w - 8, 58), 0.24, 8, fill)
            text_width = measure_text_ex(font, str(value), 21, 1).x
            draw_ui_text(font, str(value), left + (cell_w - 8 - text_width)/2, top + 17, 21,
                         OUTLINE_BLACK if value and value * 2 >= peak else TEXT_LIGHT)


def main(tasks=None):
    if tasks is None:
        tasks = WindowTasks()
    set_config_flags(FLAG_MSAA_4X_HINT | FLAG_WINDOW_RESIZABLE)
    init_window(1280, 720, "Vaultify - Access Control & Permission Management")
    set_window_min_size(800, 450)
    set_target_fps(60)
    hide_cursor()

    ui_font = load_clean_ui_font()
    gui_set_font(ui_font)
    gui_set_style(DEFAULT, TEXT_SIZE, 18)

    sprites = prepare_character_sprites()
    system = VaultifySystem()


    app_stage = "INTRO"
    anim_t = 0.0
    fight_t = 0.0
    fight_sparks: list[list[float]] = []

    current_user: User | None = None
    current_screen = Screen.DASHBOARD

    # Login state
    selected_role: Role | None = None
    login_user = ""
    login_pass = ""
    login_msg = ""
    active_box = 1

    human_checked = False
    captcha_open = False
    cap_target_key, cap_target_name, cap_tiles = generate_captcha_challenge()
    cap_selected = [False] * 9
    cap_error = ""

    stage_glows = {"bubbles": 0.0, "blossom": 0.0, "buttercup": 0.0, "mojo": 0.0}
    role_stars: list[list[float]] = []

    cursor_trail: list[tuple[float, float]] = []
    click_stars: list[list[float]] = []

    bg_stars = [
        (random.uniform(40, 1240), random.uniform(40, 680), random.uniform(3.0, 7.0), random.uniform(0, 6.28))
        for _ in range(32)
    ]

    banner_type = "INFO"
    banner_text = ""
    banner_timer = 5.0
    status_bar_text = "Preparing Vaultify"

    def set_feedback(ftype: str, msg: str):
        nonlocal banner_type, banner_text, banner_timer, status_bar_text
        banner_type = ftype
        banner_text = msg
        banner_timer = 6.0
        status_bar_text = msg

    # Users tab state
    user_search_input = ""
    user_scroll_offset = 0
    selected_user_id: str | None = None
    active_sort_mode = ""
    show_register_form = False
    reg_name = reg_password = edit_password = ""
    reg_role_idx = 2
    reg_inline_error = ""
    show_edit_form = False
    edit_user_id = ""
    edit_name = ""
    edit_role_idx = 2
    edit_inline_error = ""

    # Check Access tab state
    ca_user_id = None
    ca_query = ""
    ca_offset = 0
    ca_res_idx = 0
    ca_result_granted: bool | None = None
    ca_result_reason = ""

    # Access History tab state
    history_filter = "ALL"
    history_hidden_count = 0
    demo_hidden = False
    history_scroll = 0

    # Reports tab state
    report_saved_notice = ""
    report_filename = "security_report.txt"
    report_scroll_offset = 0
    alerts_offset = file_scroll = batch_scroll = 0
    batch_heatmap = False
    file_view = 0
    review_pending = False
    matrix_draft = None

    report_cache = {}
    search_cache = None
    pending_user = None
    previous_page = None
    transition = 0.0
    scan_fx_t = 0.0
    scan_fx_dur = 0.0
    scan_fx_label = ""
    scan_fx_mode = "scan"
    scan_fx_role = None

    def trigger_scan_fx(label: str, mode: str = "scan", duration: float = 0.95, role_key: str | None = None):
        nonlocal scan_fx_t, scan_fx_dur, scan_fx_label, scan_fx_mode, scan_fx_role
        scan_fx_t = duration
        scan_fx_dur = duration
        scan_fx_label = label
        scan_fx_mode = mode
        scan_fx_role = role_key

    def finish_frame():
        end_scissor_mode()
        end_mode_2d()
        end_drawing()
        tasks.dispatch()

    def failed(label):
        nonlocal login_msg, pending_user
        pending_user = None
        if label == "Opening report":
            report_cache[report_filename] = ["Unable to open the report. Reload files to retry."]
        login_msg = "Could not finish the operation. Check local files and try again."
        set_feedback("ERROR", f"{label} failed. Check local files and try again.")

    def loaded(counts):
        users, skipped, resources, _ = counts
        set_feedback("INFO", f"Loaded {users} users ({skipped} skipped) and {resources} resources.")

    def saved_report(message):
        nonlocal report_saved_notice, report_scroll_offset, report_filename
        report_saved_notice = message
        if message.startswith("Exported"):
            report_filename = "security_report.txt"
            report_cache.pop(report_filename, None)
            report_scroll_offset = 0
            set_feedback("SUCCESS", message)
        else:
            set_feedback("ERROR", message)

    def finished_batch(message):
        nonlocal batch_scroll, report_scroll_offset, batch_heatmap, report_filename, report_saved_notice
        if message.startswith("Exported"):
            batch_scroll = report_scroll_offset = 0
            batch_heatmap = True
            report_filename = system.batch_filename
            report_cache.pop(report_filename, None)
            report_saved_notice = message
            set_feedback("SUCCESS", message)
        else:
            set_feedback("ERROR", message)

    def signed_in(result):
        nonlocal current_user, current_screen, app_stage, fight_t, fight_sparks, login_pass, login_msg
        nonlocal ca_user_id, ca_query, ca_offset, history_hidden_count, history_scroll
        nonlocal history_filter, demo_hidden, ca_result_granted, ca_result_reason
        user_obj, msg = result
        if user_obj is None:
            login_msg = msg
            return
        current_user = user_obj
        current_screen = Screen.DASHBOARD
        app_stage = "FIGHT_INTRO"
        fight_t = 0.0
        fight_sparks = []
        login_pass = login_msg = ""
        ca_user_id, ca_query = current_user.user_id, ""
        ca_offset = history_hidden_count = history_scroll = 0
        history_filter, demo_hidden = "ALL", False
        ca_result_granted, ca_result_reason = None, ""
        set_feedback("SUCCESS", f"Signed in as {user_obj.username} ({user_obj.role.name}).")

    def reloaded(refreshed):
        nonlocal system, file_view, current_user, matrix_draft, selected_role, app_stage
        nonlocal login_msg, human_checked, ca_result_granted, ca_res_idx, active_sort_mode
        if refreshed is system:
            file_view = 4
            set_feedback("ERROR", "Reload stopped. Current data and results kept. See file issues below.")
            return
        system = refreshed
        report_cache.clear()
        current_user = next((u for u in system.users if u.user_id == current_user.user_id
                             and u.role == current_user.role and not u.locked
                             and u.password_enc == current_user.password_enc), None)
        matrix_draft = None
        if current_user is None:
            selected_role = None
            app_stage = "LOGIN"
            login_msg = "Account changed. Sign in again."
            human_checked = False
            return
        if file_view == 4:
            file_view = 0
        ca_result_granted = None
        ca_res_idx = 0
        active_sort_mode = ""
        skipped = len(system.issues.get("requests.txt", []))
        notice = f"{skipped} skipped. See File issues." if skipped else "Previous results kept."
        set_feedback("INFO" if skipped else "SUCCESS", f"Reloaded {len(system.users)} users and {len(system.requests)} requests. {notice}")

    tasks.start("Loading Vaultify", loaded, ensure_system_data_loaded, system)
    tasks.dispatch()
    while not window_should_close():
        if tasks.label:
            search_cache = None
        tasks.poll(failed)
        dt = get_frame_time()
        anim_t += dt
        if banner_timer > 0:
            banner_timer = max(0.0, banner_timer - dt)
        if scan_fx_t > 0:
            scan_fx_t = max(0.0, scan_fx_t - dt)

        screen_w, screen_h = max(1, get_screen_width()), max(1, get_screen_height())
        view = Viewport.fit(screen_w, screen_h, fill=app_stage == "APP")
        canvas_w = math.ceil(screen_w / view.scale) if app_stage == "APP" else 1280
        canvas_h = math.ceil(screen_h / view.scale) if app_stage == "APP" else 720
        world_x = math.floor(-view.left / view.scale) - 1
        world_y = math.floor(-view.top / view.scale) - 1
        world_w = math.ceil(screen_w / view.scale) + 2
        world_h = math.ceil(screen_h / view.scale) + 2
        pointer = get_mouse_position()
        mpos = Vector2(*view.pointer(pointer.x, pointer.y))
        cursor_in_window = (0 <= pointer.x < screen_w and 2 <= pointer.y < screen_h)
        if cursor_trail and math.dist(cursor_trail[-1], (mpos.x, mpos.y)) > 110:
            cursor_trail.clear()
        if cursor_in_window:
            cursor_trail.append((mpos.x, mpos.y))
            if len(cursor_trail) > 22:
                cursor_trail.pop(0)
        elif cursor_trail:
            cursor_trail.pop(0)

        if is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
            for i in range(14):
                ang = (i / 14.0) * 2.0 * math.pi + random.uniform(-0.2, 0.2)
                spd = random.uniform(75.0, 210.0)
                col = RAINBOW_COLS[i % len(RAINBOW_COLS)]
                click_stars.append([
                    mpos.x, mpos.y,
                    math.cos(ang) * spd, math.sin(ang) * spd,
                    1.0,
                    col[0], col[1], col[2],
                    random.uniform(6.0, 12.0),
                ])

        begin_drawing()
        clear_background(BG_DEEP_BLUE)
        begin_mode_2d(Camera2D(Vector2(view.left, view.top), Vector2(0, 0), 0, view.scale))
        begin_scissor_mode(0, 0, screen_w, screen_h)

        # ================= STAGE 1 & 2: MULTI-LAYER HEART INTRO & FADING TRAIL TRANSITION =================
        if tasks.label and app_stage != "APP":
            clear_background(VIOLET_DARK)
            draw_skeleton(ui_font, tasks.label, anim_t, x=190, y=94, width=900, sprites=sprites)
        elif app_stage in ("INTRO", "FLY_OUT"):
            clear_background(HEART_BAND_1)

            fly_expand = 0.0
            if app_stage == "FLY_OUT" and anim_t > 0.45:
                t_exp = (anim_t - 0.45) / 0.90
                fly_expand = (t_exp ** 2.0) * 95.0

            pulse = math.sin(anim_t * 3.2) * 0.55
            band_palette = [HEART_BAND_2, HEART_BAND_3, HEART_BAND_1]
            base_scales = [86.0, 77.0, 68.0, 60.0, 52.0, 44.5, 37.0, 29.5, 22.5, 16.0, 10.0, 4.8]

            for idx, b_sc in enumerate(base_scales):
                direction = 1.0 if idx % 2 == 0 else -1.0
                sc = b_sc + pulse * direction + fly_expand * (1.0 + idx * 0.05)
                col = band_palette[idx % 3]
                draw_seamless_heart(640, 325, sc, col)

            star_rot = anim_t * 38.0
            draw_star(190, 155, 24, star_rot, STAR_YELLOW)
            draw_star(1090, 155, 24, -star_rot, STAR_YELLOW)
            draw_star(190, 535, 22, star_rot * 1.2, STAR_YELLOW)
            draw_star(1090, 535, 22, -star_rot * 1.2, STAR_YELLOW)
            draw_star(115, 465, 13, -star_rot, STAR_YELLOW, outline=True)
            draw_star(1165, 465, 13, star_rot, STAR_YELLOW, outline=True)

            if app_stage == "FLY_OUT" and anim_t > 0.55:
                fade_a = int(min((anim_t - 0.55) / 0.80, 1.0) * 255)
                draw_rectangle_gradient_v(world_x, world_y, world_w, world_h, with_alpha(BG_DEEP_BLUE, fade_a), with_alpha(BG_ROYAL_PURPLE, fade_a))

            hover = math.sin(anim_t * 3.8) * 7.0
            if app_stage == "INTRO":
                bux, buy = 305, int(292 - hover)
                bx, by   = 525, int(268 + hover)
                bcx, bcy = 750, int(288 - hover)
                mjx, mjy = 975, int(292 + hover * 0.8)

                draw_intro_white_aura(bux, buy, anim_t, 0.0)
                draw_intro_white_aura(bx, by, anim_t, 1.5)
                draw_intro_white_aura(bcx, bcy, anim_t, 3.0)
                draw_intro_white_aura(mjx, mjy, anim_t, 4.5)
            else:
                p = anim_t
                bux, buy = int(305 - p * 1450), int(292 - p * 620)
                bx, by   = int(525 - p * 135),  int(268 - p * 1320)
                bcx, bcy = int(750 + p * 1450), int(288 - p * 620)
                mjx, mjy = int(975 + p * 1380), int(292 + p * 880)

                draw_cartoon_beam_trail(305, 292, bux, buy, BUBBLES_BLUE, 27.0, anim_t)
                draw_cartoon_beam_trail(525, 268, bx, by, BLOSSOM_PINK, 28.0, anim_t)
                draw_cartoon_beam_trail(750, 288, bcx, bcy, BUTTERCUP_GREEN, 27.0, anim_t)
                draw_cartoon_beam_trail(975, 292, mjx, mjy, MOJO_PURPLE, 26.0, anim_t)

                if anim_t >= 1.35:
                    app_stage = "LOGIN"

            draw_sprite_key(sprites, "bubbles", bux, buy, 86)
            draw_sprite_key(sprites, "blossom", bx, by, 86)
            draw_sprite_key(sprites, "buttercup", bcx, bcy, 86)
            draw_sprite_key(sprites, "mojo", mjx, mjy, 84)

            if app_stage == "INTRO":
                draw_rectangle_rounded(Rectangle(366, 472, 552, 184), 0.16, 16, (20, 8, 18, 95))
                draw_rectangle_rounded(Rectangle(364, 468, 552, 184), 0.16, 16, WHITE)
                draw_rectangle_rounded_lines(Rectangle(364, 468, 552, 184), 0.16, 16, OUTLINE_BLACK)

                draw_cartoon_vaultify_logo(ui_font, "VAULTIFY", 640, 482, 46)
                sub = "Access Control & Permission Management"
                sw = measure_text_ex(ui_font, sub, 19, 1.0).x
                draw_ui_text(ui_font, sub, 640 - sw / 2.0, 538, 19, OUTLINE_BLACK)

                login_btn = Rectangle(430, 578, 420, 52)
                hover_l = check_collision_point_rec(mpos, login_btn)
                btn_lift = -2.0 if hover_l else 0.0
                draw_rectangle_rounded(Rectangle(login_btn.x, login_btn.y + 4, login_btn.width, login_btn.height), 0.5, 20, (165, 24, 98, 255))
                if hover_l:
                    draw_rectangle_rounded(Rectangle(login_btn.x - 4, login_btn.y - 4 + btn_lift, login_btn.width + 8, login_btn.height + 8), 0.5, 20, (255, 95, 180, 90))
                btn_main = (255, 98, 180, 255) if hover_l else (245, 68, 158, 255)
                draw_rectangle_rounded(Rectangle(login_btn.x, login_btn.y + btn_lift, login_btn.width, login_btn.height), 0.5, 20, btn_main)
                draw_rectangle_rounded(Rectangle(login_btn.x + 14, login_btn.y + 5 + btn_lift, login_btn.width - 28, 16), 0.5, 12, (255, 185, 222, 110))
                draw_rectangle_rounded_lines(Rectangle(login_btn.x, login_btn.y + btn_lift, login_btn.width, login_btn.height), 0.5, 20, OUTLINE_BLACK)

                lt = "LOGIN"
                ltw = measure_text_ex(ui_font, lt, 23, 1.8).x
                draw_ui_text(ui_font, lt, 640 - ltw / 2.0, login_btn.y + 14 + btn_lift, 23, WHITE, spacing=1.8)

                if hover_l and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    app_stage = "FLY_OUT"
                    anim_t = 0.0

        # ================= STAGE 3: GRADIENT ROLE-FIRST LOGIN SCREEN =================
        elif app_stage == "LOGIN":
            draw_rectangle_gradient_v(world_x, world_y, world_w, world_h, BG_DEEP_BLUE, BG_ROYAL_PURPLE)

            bar_cols = [BLOSSOM_PINK, BUBBLES_BLUE, BUTTERCUP_GREEN, MOJO_PURPLE]
            bar_w = math.ceil(world_w / 4)
            for i, col in enumerate(bar_cols):
                draw_rectangle(world_x + i * bar_w, world_y, bar_w, 6, col)
                draw_rectangle(world_x + i * bar_w, world_y + world_h - 6, bar_w, 6, col)

            for idx, (sx, sy, sr, ph) in enumerate(bg_stars):
                tw = 0.65 + 0.35 * math.sin(anim_t * 2.8 + ph)
                sc = bar_cols[idx % 4]
                draw_sparkle_4pt(sx, sy, sr * tw, with_alpha(sc, 175))

            back_btn = Rectangle(28, 22, 48, 42)
            hover_bk = check_collision_point_rec(mpos, back_btn)
            draw_rectangle_rounded(back_btn, 0.35, 10, (62, 42, 132, 235) if hover_bk else (40, 26, 98, 215))
            draw_rectangle_rounded_lines(back_btn, 0.35, 10, (130, 105, 215, 220))
            draw_line_ex(Vector2(43, 43), Vector2(61, 43), 3.0, WHITE)
            draw_line_ex(Vector2(43, 43), Vector2(51, 35), 3.0, WHITE)
            draw_line_ex(Vector2(43, 43), Vector2(51, 51), 3.0, WHITE)
            if hover_bk and is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and not captcha_open:
                app_stage = "INTRO"
                anim_t = 0.0

            draw_modern_multicolor_logo(ui_font, "VAULTIFY", 640, 28, 48)
            sub_txt = "ACCESS CONTROL & PERMISSION MANAGEMENT"
            sub_w = measure_text_ex(ui_font, sub_txt, 15, 2.5).x
            draw_ui_text(ui_font, sub_txt, 640 - sub_w / 2.0, 86, 15, TEXT_MUTED, spacing=2.5)

            # Blossom = ADMIN, Bubbles = MANAGER, Buttercup = EMPLOYEE, Mojo Jojo = GUEST
            cast_row = [
                (Role.ADMIN,    "blossom",   "ADMIN",    "Blossom",   310, 222, BLOSSOM_PINK),
                (Role.MANAGER,  "bubbles",   "MANAGER",  "Bubbles",   530, 234, BUBBLES_BLUE),
                (Role.EMPLOYEE, "buttercup", "EMPLOYEE", "Buttercup", 750, 234, BUTTERCUP_GREEN),
                (Role.GUEST,    "mojo",      "GUEST",    "Mojo Jojo", 970, 234, MOJO_PURPLE),
            ]

            for r_enum, skey, role_lbl, char_lbl, cx, cy, col in cast_row:
                stage_y = 306
                hit = Rectangle(cx - 85, 130, 170, 210)
                is_hovered = check_collision_point_rec(mpos, hit) and not captcha_open
                if is_hovered and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    selected_role = r_enum
                    active_box = 1
                    login_msg = ""
                    for _ in range(16):
                        ang = random.uniform(0, 2.0 * math.pi)
                        spd = random.uniform(35.0, 110.0)
                        role_stars.append([
                            cx + random.uniform(-40, 40),
                            230 + random.uniform(-40, 40),
                            math.cos(ang) * spd,
                            math.sin(ang) * spd - 35.0,
                            1.0,
                            col[0], col[1], col[2],
                        ])

                is_lit = (selected_role == r_enum) or is_hovered
                target = 1.0 if is_lit else 0.0
                stage_glows[skey] += (target - stage_glows[skey]) * min(dt * 8.5, 1.0)
                g = stage_glows[skey]

                if selected_role == r_enum and random.random() < 0.25:
                    role_stars.append([
                        cx + random.uniform(-48, 48),
                        230 + random.uniform(-48, 40),
                        random.uniform(-16, 16),
                        random.uniform(-50, -22),
                        1.0,
                        col[0], col[1], col[2],
                    ])

                for rad, base_a in [(72, 16), (54, 28), (36, 42)]:
                    draw_circle(cx, 232, rad + 6 * g, with_alpha(col, int(base_a + g * 68)))

                disc_col = (
                    int(54 + (col[0] - 54) * (0.28 + 0.68 * g)),
                    int(44 + (col[1] - 44) * (0.28 + 0.68 * g)),
                    int(126 + (col[2] - 126) * (0.28 + 0.68 * g)),
                    int(185 + 70 * g),
                )
                draw_ellipse(cx, stage_y, 62 + 8 * g, 12 + 2.5 * g, disc_col)
                if g > 0.05:
                    draw_ellipse_lines(cx, stage_y, 66 + 8 * g, 14 + 3 * g, with_alpha(col, int(235 * g)))

                tint = (
                    int(200 + 55 * g),
                    int(196 + 59 * g),
                    int(220 + 35 * g),
                    255,
                )
                bob = math.sin(anim_t * 5.2) * 4.5 * g
                draw_sprite_key(sprites, skey, cx, int(cy - bob), int(64 + 5 * g), tint=tint)

                rw = measure_text_ex(ui_font, role_lbl, 20, 1.3).x
                draw_ui_text(ui_font, role_lbl, cx - rw / 2.0, stage_y + 18, 20, WHITE if g > 0.3 else TEXT_LIGHT, spacing=1.3)
                cw = measure_text_ex(ui_font, char_lbl, 14, 1.0).x
                draw_ui_text(ui_font, char_lbl, cx - cw / 2.0, stage_y + 44, 14, col if g > 0.3 else TEXT_MUTED)

            for st in role_stars[:]:
                st[0] += st[2] * dt
                st[1] += st[3] * dt
                st[4] -= dt * 1.15
                if st[4] <= 0:
                    role_stars.remove(st)
                else:
                    scol = (int(st[5]), int(st[6]), int(st[7]), int(st[4] * 255))
                    draw_star(st[0], st[1], 6.0 * st[4] + 3.0, anim_t * 160.0, scol)

            u_rect = Rectangle(456, 408, 368, 38)
            p_rect = Rectangle(456, 474, 368, 38)
            if is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and not captcha_open:
                if check_collision_point_rec(mpos, u_rect):
                    active_box = 1
                elif check_collision_point_rec(mpos, p_rect):
                    active_box = 2
            if is_key_pressed(KEY_TAB) and not captcha_open:
                active_box = 2 if active_box == 1 else 1

            role_hint = f"  [{selected_role.name} - {role_to_character_name(selected_role)}]" if selected_role is not None else ""
            draw_ui_text(ui_font, "Username" + role_hint, 456, 386, 16, TEXT_LIGHT)
            login_user = handle_login_field(ui_font, u_rect, login_user, "Enter your username", 32, active_box == 1 and not captcha_open, False, anim_t)

            draw_ui_text(ui_font, "Password", 456, 452, 16, TEXT_LIGHT)
            login_pass = handle_login_field(ui_font, p_rect, login_pass, "Enter your password", 64, active_box == 2 and not captcha_open, True, anim_t)

            robot_box = Rectangle(456, 524, 368, 52)
            draw_rectangle_rounded(robot_box, 0.2, 10, (52, 36, 118, 215))
            draw_rectangle_rounded_lines(robot_box, 0.2, 10, (145, 125, 210, 220))

            chk_sq = Rectangle(474, 537, 26, 26)
            if check_collision_point_rec(mpos, robot_box) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and not captcha_open:
                if not human_checked:
                    cap_target_key, cap_target_name, cap_tiles = generate_captcha_challenge()
                    cap_selected = [False] * 9
                    cap_error = ""
                    captcha_open = True
                else:
                    human_checked = False

            draw_rectangle_rounded(chk_sq, 0.2, 6, WHITE)
            draw_rectangle_rounded_lines(chk_sq, 0.2, 6, (180, 180, 200, 255))
            if human_checked:
                draw_line_ex(Vector2(479, 550), Vector2(485, 557), 3.2, BUTTERCUP_GREEN)
                draw_line_ex(Vector2(485, 557), Vector2(495, 543), 3.2, BUTTERCUP_GREEN)

            draw_ui_text(ui_font, "I'm not a robot", 516, 541, 18, WHITE)
            draw_circle_lines(784, 544, 9.0, BUBBLES_BLUE)
            draw_circle_lines(784, 544, 5.5, MOJO_PURPLE)
            draw_ui_text(ui_font, "reCAPTCHA", 756, 557, 10, TEXT_MUTED)

            submit_btn = Rectangle(456, 588, 368, 44)
            hover_sub = check_collision_point_rec(mpos, submit_btn) and not captcha_open
            draw_rectangle_rounded(submit_btn, 0.26, 12, (122, 68, 182, 245) if hover_sub else (92, 48, 146, 235))
            draw_rectangle_rounded_lines(submit_btn, 0.26, 12, (205, 175, 245, 235))
            stxt = "LOGIN TO VAULTIFY"
            stw = measure_text_ex(ui_font, stxt, 18, 1.3).x
            draw_ui_text(ui_font, stxt, 640 - stw / 2.0, 601, 18, WHITE, spacing=1.3)

            if not captcha_open and ((hover_sub and is_mouse_button_pressed(MOUSE_BUTTON_LEFT)) or (active_box in (1, 2) and is_key_pressed(KEY_ENTER))):
                if not human_checked:
                    login_msg = "Please complete the 'I'm not a robot' verification."
                else:
                    tasks.start("Signing in", signed_in, authenticate_with_detailed_errors,
                                system, login_user, login_pass, selected_role)

            if not system.users:
                login_msg = "No valid accounts. Check data/users.txt and restart."
            if login_msg:
                msg_w = measure_text_ex(ui_font, login_msg, 15, 1.0).x
                draw_ui_text(ui_font, login_msg, 640 - msg_w / 2.0, 644, 15, TOXIC_GREEN if "Wrong" in login_msg else BLOSSOM_PINK)

            foot = "Tab switches field  -  Enter logs in"
            fw = measure_text_ex(ui_font, foot, 13, 1.0).x
            draw_ui_text(ui_font, foot, 640 - fw / 2.0, 690, 13, (155, 142, 200, 210))

            if captcha_open:
                draw_rectangle(world_x, world_y, world_w, world_h, (10, 6, 26, 165))
                modal = Rectangle(465, 165, 350, 435)
                draw_rectangle_rounded(modal, 0.06, 14, (32, 22, 74, 252))
                draw_rectangle_rounded_lines(modal, 0.06, 14, BUBBLES_BLUE)

                draw_rectangle_rounded(Rectangle(477, 177, 326, 62), 0.14, 10, (42, 118, 225, 255))
                draw_ui_text(ui_font, "Select all tiles with", 492, 185, 15, WHITE)
                draw_ui_text(ui_font, cap_target_name.upper(), 492, 206, 23, STAR_YELLOW)

                for idx in range(9):
                    r_i = idx // 3
                    c_i = idx % 3
                    tx = 485 + c_i * 106
                    ty = 250 + r_i * 94
                    t_rect = Rectangle(tx, ty, 98, 86)
                    t_hov = check_collision_point_rec(mpos, t_rect)
                    if t_hov and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                        cap_selected[idx] = not cap_selected[idx]

                    bg_t = (58, 42, 124, 255) if t_hov else (44, 30, 98, 255)
                    draw_rectangle_rounded(t_rect, 0.12, 8, bg_t)
                    draw_sprite_key(sprites, cap_tiles[idx], tx + 49, ty + 43, 30)

                    if cap_selected[idx]:
                        draw_rectangle_rounded_lines(t_rect, 0.12, 8, BUTTERCUP_GREEN)
                        draw_circle(tx + 82, ty + 16, 11, BUTTERCUP_GREEN)
                        draw_line_ex(Vector2(tx + 77, ty + 16), Vector2(tx + 81, ty + 20), 2.5, WHITE)
                        draw_line_ex(Vector2(tx + 81, ty + 20), Vector2(tx + 88, ty + 12), 2.5, WHITE)
                    else:
                        draw_rectangle_rounded_lines(t_rect, 0.12, 8, CARD_BORDER)

                if cap_error:
                    draw_ui_text(ui_font, cap_error, 485, 536, 13, BLOSSOM_PINK)

                cancel_r = Rectangle(485, 554, 110, 34)
                verify_r = Rectangle(675, 554, 120, 34)
                draw_rectangle_rounded(cancel_r, 0.25, 8, (65, 48, 120, 255))
                draw_ui_text(ui_font, "CANCEL", 508, 563, 14, TEXT_LIGHT)
                draw_rectangle_rounded(verify_r, 0.25, 8, BUTTERCUP_GREEN)
                draw_ui_text(ui_font, "VERIFY", 706, 563, 15, OUTLINE_BLACK)

                if check_collision_point_rec(mpos, cancel_r) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    captcha_open = False
                if check_collision_point_rec(mpos, verify_r) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    expected = [t == cap_target_key for t in cap_tiles]
                    if cap_selected == expected:
                        human_checked = True
                        captcha_open = False
                        login_msg = ""
                    else:
                        cap_error = f"Select all 3 {cap_target_name} tiles and try again!"
                        cap_target_key, cap_target_name, cap_tiles = generate_captcha_challenge()
                        cap_selected = [False] * 9

        # ================= STAGE 3.5: POST-LOGIN CHARACTER FIGHT ANIMATION =================
        elif app_stage == "FIGHT_INTRO":
            FIGHT_DURATION = 3.2
            fight_t += dt
            is_mojo_login = (current_user is not None and current_user.role == Role.GUEST)

            # Screen shake during clash & finishing impact
            shake_x = 0.0
            shake_y = 0.0
            if 0.85 <= fight_t <= 2.40:
                intensity = 10.0 if 1.75 <= fight_t <= 2.15 else 4.5
                shake_x = random.uniform(-intensity, intensity)
                shake_y = random.uniform(-intensity, intensity)

            # Dynamic battle background
            clear_background(BG_DEEP_BLUE)
            draw_rectangle_gradient_v(world_x, world_y, world_w, world_h, BG_DEEP_BLUE, BG_ROYAL_PURPLE)

            # Anime-style horizontal speed lines
            for i in range(18):
                ly = int((i * 41 + fight_t * 140) % 720)
                lx_off = int((fight_t * (550 + (i % 5) * 180) + i * 97) % 1600) - 320
                l_len = 140 + (i % 4) * 65
                line_col = with_alpha(RAINBOW_COLS[i % len(RAINBOW_COLS)], 55)
                draw_line_ex(Vector2(lx_off, ly), Vector2(lx_off + l_len, ly), 2.5, line_col)

            # Starfield shimmer
            for sx, sy, sr, sph in bg_stars:
                tw = 0.55 + 0.45 * math.sin(fight_t * 6.0 + sph)
                draw_circle(int(sx + shake_x * 0.3), int(sy + shake_y * 0.3), sr * tw, with_alpha(STAR_YELLOW, int(190 * tw)))

            # Character positions by battle beat
            if fight_t < 0.85:
                p = min(1.0, fight_t / 0.85)
                ease = 1.0 - (1.0 - p) ** 3
                hero_x = -120.0 + ease * 420.0
                mojo_x = 1400.0 - ease * 420.0
                hero_bob = math.sin(fight_t * 12.0) * 12.0
                mojo_bob = math.cos(fight_t * 11.0) * 12.0
            elif fight_t < 1.75:
                hero_x = 300.0 + math.sin(fight_t * 24.0) * 8.0
                mojo_x = 980.0 - math.sin(fight_t * 24.0) * 8.0
                hero_bob = math.sin(fight_t * 16.0) * 8.0
                mojo_bob = math.cos(fight_t * 16.0) * 8.0
            elif fight_t < 2.50:
                p = (fight_t - 1.75) / 0.75
                ease = p * p
                if is_mojo_login:
                    mojo_x = 980.0 - ease * 340.0
                    hero_x = 300.0 - ease * 520.0
                else:
                    hero_x = 300.0 + ease * 340.0
                    mojo_x = 980.0 + ease * 520.0
                hero_bob = math.sin(fight_t * 22.0) * 14.0
                mojo_bob = math.sin(fight_t * 28.0) * 24.0
            else:
                hero_x = 640.0 if not is_mojo_login else -260.0
                mojo_x = 640.0 if is_mojo_login else 1560.0
                hero_bob = math.sin(fight_t * 6.0) * 8.0
                mojo_bob = math.sin(fight_t * 6.0) * 8.0

            # Flight trails behind heroes & Mojo during charge/surge
            if fight_t < 2.50:
                hero_trails = [
                    (hero_x - 25, 240 + hero_bob, BLOSSOM_PINK),
                    (hero_x + 15, 355 + hero_bob * 0.7, BUBBLES_BLUE),
                    (hero_x - 25, 470 - hero_bob, BUTTERCUP_GREEN),
                ]
                for tx, ty, tcol in hero_trails:
                    for seg in range(5):
                        draw_rectangle_rounded(
                            Rectangle(tx - 55 - seg * 46 + shake_x, ty - 14 + shake_y, 52, 28),
                            0.5, 6, with_alpha(tcol, max(20, 165 - seg * 32))
                        )
                for seg in range(5):
                    draw_rectangle_rounded(
                        Rectangle(mojo_x + 35 + seg * 46 + shake_x, 340 + mojo_bob + shake_y, 56, 34),
                        0.5, 6, with_alpha(TOXIC_GREEN if seg % 2 == 0 else MOJO_PURPLE, max(20, 160 - seg * 30))
                    )

            # Beat 2 & early Beat 3: Energy Beam Clash!
            if 0.85 <= fight_t <= 2.15:
                clash_p = min(1.0, (fight_t - 0.85) / 0.90)
                if fight_t < 1.75:
                    clash_x = 640.0 + math.sin(fight_t * 32.0) * 28.0
                else:
                    surge = (fight_t - 1.75) / 0.40
                    clash_x = 640.0 - surge * 380.0 if is_mojo_login else 640.0 + surge * 380.0
                clash_y = 355.0

                # Triple Powerpuff beams
                beam_sources = [
                    (hero_x + 35, 245 + hero_bob, BLOSSOM_PINK),
                    (hero_x + 55, 355 + hero_bob * 0.7, BUBBLES_BLUE),
                    (hero_x + 35, 465 - hero_bob, BUTTERCUP_GREEN),
                ]
                for bx, by, bcol in beam_sources:
                    draw_line_ex(Vector2(bx + shake_x, by + shake_y), Vector2(clash_x + shake_x, clash_y + shake_y), 16.0, with_alpha(bcol, 130))
                    draw_line_ex(Vector2(bx + shake_x, by + shake_y), Vector2(clash_x + shake_x, clash_y + shake_y), 6.5, WHITE)

                # Mojo villain beam
                draw_line_ex(Vector2(mojo_x - 35 + shake_x, 355 + mojo_bob + shake_y), Vector2(clash_x + shake_x, clash_y + shake_y), 24.0, with_alpha(MOJO_PURPLE, 150))
                draw_line_ex(Vector2(mojo_x - 35 + shake_x, 355 + mojo_bob + shake_y), Vector2(clash_x + shake_x, clash_y + shake_y), 11.0, TOXIC_GREEN)

                # Central clash orb & sparks
                orb_r = 34.0 + 18.0 * math.sin(fight_t * 35.0) + clash_p * 14.0
                draw_circle(int(clash_x + shake_x), int(clash_y + shake_y), orb_r * 1.45, with_alpha(STAR_YELLOW, 90))
                draw_circle(int(clash_x + shake_x), int(clash_y + shake_y), orb_r, with_alpha(BLOSSOM_PINK if not is_mojo_login else TOXIC_GREEN, 200))
                draw_circle(int(clash_x + shake_x), int(clash_y + shake_y), orb_r * 0.52, WHITE)

                for _ in range(3):
                    ang = random.uniform(0.0, 6.283)
                    spd = random.uniform(180.0, 480.0)
                    fight_sparks.append([clash_x, clash_y, math.cos(ang) * spd, math.sin(ang) * spd, 0.45, random.choice([0, 1, 2, 3])])

            # Update and render impact sparks
            spark_palette = [STAR_YELLOW, BLOSSOM_PINK, BUBBLES_BLUE, TOXIC_GREEN]
            alive_sparks: list[list[float]] = []
            for sp in fight_sparks:
                sp[0] += sp[2] * dt
                sp[1] += sp[3] * dt
                sp[4] -= dt
                if sp[4] > 0.0:
                    alive_sparks.append(sp)
                    s_col = with_alpha(spark_palette[int(sp[5]) % len(spark_palette)], int(255 * min(1.0, sp[4] / 0.45)))
                    draw_circle(int(sp[0] + shake_x), int(sp[1] + shake_y), 5.0 * (sp[4] / 0.45) + 2.0, s_col)
            fight_sparks = alive_sparks

            # Shockwave ring on finishing blow
            if 1.75 <= fight_t <= 2.45:
                sw_p = (fight_t - 1.75) / 0.70
                sw_r = 40.0 + sw_p * 520.0
                sw_alpha = int(220 * (1.0 - sw_p))
                sw_col = TOXIC_GREEN if is_mojo_login else STAR_YELLOW
                draw_circle_lines(int(640 + shake_x), int(355 + shake_y), sw_r, with_alpha(sw_col, sw_alpha))
                draw_circle_lines(int(640 + shake_x), int(355 + shake_y), sw_r - 4.0, with_alpha(WHITE, sw_alpha))

            # Draw combatant sprites
            if fight_t < 2.50:
                draw_sprite_key(sprites, "blossom", int(hero_x - 20 + shake_x), int(240 + hero_bob + shake_y), 64)
                draw_sprite_key(sprites, "bubbles", int(hero_x + 25 + shake_x), int(355 + hero_bob * 0.7 + shake_y), 66)
                draw_sprite_key(sprites, "buttercup", int(hero_x - 20 + shake_x), int(470 - hero_bob + shake_y), 64)
                draw_sprite_key(sprites, "mojo", int(mojo_x + shake_x), int(355 + mojo_bob + shake_y), 86)

            # Comic impact callouts
            if 1.05 <= fight_t <= 1.70:
                draw_ui_text(ui_font, "CLASH!", 580 + shake_x, 238 + shake_y, 34, STAR_YELLOW, spacing=2.0)
            elif 1.75 <= fight_t <= 2.35:
                boom_txt = "ZAP!! MWAAHAHA!" if is_mojo_login else "POW!! VAULT SECURED!"
                bw = measure_text_ex(ui_font, boom_txt, 36, 2.0).x
                draw_ui_text(ui_font, boom_txt, 640 - bw / 2.0 + shake_x, 195 + shake_y, 36, TOXIC_GREEN if is_mojo_login else STAR_YELLOW, spacing=2.0)

            # Beat 4: Victory pose of the logged-in user's character
            if fight_t >= 2.35 and current_user is not None:
                v_p = min(1.0, (fight_t - 2.35) / 0.40)
                v_col = role_theme_color(current_user.role)
                draw_circle(640, 320, 96.0 + 12.0 * math.sin(fight_t * 10.0), with_alpha(v_col, int(90 * v_p)))
                draw_circle_lines(640, 320, 118.0 * v_p, with_alpha(STAR_YELLOW, int(210 * v_p)))
                draw_sprite_key(sprites, role_to_sprite_key(current_user.role), 640, int(320 + math.sin(fight_t * 8.0) * 6.0), int(96 * v_p))

                acc_txt = "ACCESS GRANTED!"
                aw = measure_text_ex(ui_font, acc_txt, 38, 2.5).x
                draw_ui_text(ui_font, acc_txt, 640 - aw / 2.0, 445, 38, BUTTERCUP_GREEN, spacing=2.5)

                wel_txt = f"Welcome, {current_user.username} ({current_user.role.name})"
                ww = measure_text_ex(ui_font, wel_txt, 22, 1.2).x
                draw_ui_text(ui_font, wel_txt, 640 - ww / 2.0, 498, 22, WHITE, spacing=1.2)

            # Top title banner
            top_txt = "MOJO INFILTRATION SEQUENCE" if is_mojo_login else "VAULTIFY SECURITY CLASH"
            tw = measure_text_ex(ui_font, top_txt, 24, 2.0).x
            draw_ui_text(ui_font, top_txt, 640 - tw / 2.0, 36, 24, lighten_color(BLOSSOM_PINK, 0.2), spacing=2.0)

            # Subtle Skip button & keyboard skip
            skip_rect = Rectangle(1148, 660, 108, 36)
            if (draw_styled_button(ui_font, skip_rect, "SKIP >>", mpos, CARD_BG, border_col=BUBBLES_BLUE, font_size=14)
                    or is_key_pressed(KEY_SPACE) or is_key_pressed(KEY_ENTER)
                    or fight_t >= FIGHT_DURATION):
                app_stage = "APP"

        # ================= STAGE 4: AUTHENTICATED VAULTIFY APPLICATION =================
        else:
            clear_background(VIOLET_DARK)
            if not tasks.label and current_user.locked:
                current_user = selected_role = matrix_draft = None
                human_checked = show_register_form = show_edit_form = False
                login_user = login_pass = reg_password = edit_password = ""
                app_stage = "LOGIN"
                login_msg = "Account locked. Ask an admin to review Alerts."
                finish_frame()
                continue
            threshold = getattr(system, "ALERT_THRESHOLD", 5)
            resources = system.resources

            # --- 1. HEADER BAR (BLOSSOM PINK) ---
            HEADER_H = 60
            draw_rectangle(0, 0, canvas_w, HEADER_H, (236, 62, 152, 255))
            draw_rectangle(0, 0, canvas_w, 4, lighten_color(BLOSSOM_PINK, 0.35))
            draw_rectangle(0, HEADER_H - 3, canvas_w, 3, OUTLINE_BLACK)

            draw_circle(34, 30, 18, WHITE)
            draw_icon_heart(34, 30, 11, BLOSSOM_PINK)
            draw_ui_text(ui_font, "VAULTIFY", 62, 17, 26, WHITE, spacing=2.0)

            fict_rect = Rectangle(216, 17, 134, 26)
            draw_rectangle_rounded(fict_rect, 0.5, 10, (145, 22, 86, 220))
            draw_rectangle_rounded_lines(fict_rect, 0.5, 10, (255, 195, 226, 200))
            draw_ui_text(ui_font, "Data: Fictional", 230, 23, 13, WHITE)

            role_col = role_theme_color(current_user.role)
            draw_sprite_key(sprites, role_to_sprite_key(current_user.role), canvas_w - 420, 30, 18)
            uname_str = current_user.username
            draw_ui_text(ui_font, uname_str, canvas_w - 394, 20, 19, WHITE)
            uname_w = measure_text_ex(ui_font, uname_str, 19, 1.0).x

            badge_x = canvas_w - 382 + uname_w
            badge_rect = Rectangle(badge_x, 16, 114, 28)
            draw_rectangle_rounded(badge_rect, 0.5, 10, OUTLINE_BLACK)
            draw_rectangle_rounded(Rectangle(badge_x + 2, 18, 110, 24), 0.5, 10, role_col)
            r_txt = current_user.role.name
            rtw = measure_text_ex(ui_font, r_txt, 14, 1.0).x
            r_txt_col = OUTLINE_BLACK if current_user.role == Role.EMPLOYEE else WHITE
            draw_ui_text(ui_font, r_txt, badge_x + (114 - rtw) / 2.0, 23, 14, r_txt_col)

            logout_rect = Rectangle(canvas_w - 128, 13, 108, 34)
            if draw_styled_button(ui_font, logout_rect, "Logout", mpos, (56, 20, 74, 245), border_col=WHITE, font_size=15, disabled=bool(tasks.label)):
                current_user = None
                matrix_draft = None
                selected_role = None
                active_sort_mode = ""
                reg_password = edit_password = login_pass = login_user = reg_name = ""
                user_search_input = ""
                selected_user_id = None
                show_edit_form = show_register_form = human_checked = False
                active_box = 1
                scan_fx_t = 0.0
                app_stage = "LOGIN"
                login_msg = "Logged out safely."
                finish_frame()
                continue

            # --- 2. SIDEBAR TABS (BUBBLES BLUE, SELECTED IN BLOSSOM PINK) ---
            SIDEBAR_W = 246
            STATUS_H = 30
            draw_rectangle(0, HEADER_H, SIDEBAR_W, canvas_h - HEADER_H - STATUS_H, SIDEBAR_BLUE_BG)
            draw_rectangle(SIDEBAR_W - 2, HEADER_H, 2, canvas_h - HEADER_H - STATUS_H, with_alpha(BUBBLES_BLUE, 150))

            draw_ui_text(ui_font, "NAVIGATION", 20, HEADER_H + 14, 12, with_alpha(BUBBLES_BLUE, 210), spacing=1.8)
            tab_y = HEADER_H + 36

            for scr, icon_id, label, allowed_roles in SIDEBAR_TABS:
                if current_user.role not in allowed_roles:
                    continue
                is_sel = (current_screen == scr)
                t_rect = Rectangle(12, tab_y, SIDEBAR_W - 24, 42)
                t_hov = check_collision_point_rec(mpos, t_rect)

                if is_sel:
                    draw_rectangle_rounded(t_rect, 0.24, 10, BLOSSOM_PINK)
                    draw_rectangle_rounded_lines(t_rect, 0.24, 10, WHITE)
                    draw_nav_icon(icon_id, 34, tab_y + 21, 10, WHITE)
                    draw_ui_text(ui_font, label, 54, tab_y + 12, 16, WHITE)
                else:
                    bg_tab = with_alpha(BUBBLES_BLUE, 55) if t_hov else with_alpha(BUBBLES_BLUE, 22)
                    bdr_tab = BUBBLES_BLUE if t_hov else with_alpha(BUBBLES_BLUE, 95)
                    draw_rectangle_rounded(t_rect, 0.24, 10, bg_tab)
                    draw_rectangle_rounded_lines(t_rect, 0.24, 10, bdr_tab)
                    draw_nav_icon(icon_id, 34, tab_y + 21, 10, BUBBLES_BLUE)
                    draw_ui_text(ui_font, label, 54, tab_y + 12, 16, TEXT_LIGHT if t_hov else lighten_color(BUBBLES_BLUE, 0.55))

                if t_hov and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    if scr != Screen.USERS:
                        show_register_form = show_edit_form = False
                        reg_password = edit_password = ""
                    if scr == Screen.ACCESS_HISTORY:
                        # Checks are appended in memory. Only Data Files should replace
                        # the active log, after validating the complete snapshot.
                        history_hidden_count = history_scroll = 0
                        history_filter = "ALL"
                        demo_hidden = False
                    if scr == Screen.CHECK_ACCESS:
                        ca_result_granted = None
                    review_pending = False
                    scan_fx_t = 0.0
                    alerts_offset = file_scroll = batch_scroll = 0
                    current_screen = scr
                    active_box = 0
                    set_feedback("INFO", f"Opened {label}.")
                tab_y += 49

            cx = SIDEBAR_W + 24
            cw = canvas_w - SIDEBAR_W - 48
            cy = HEADER_H + 14

            if banner_timer > 0 and banner_text:
                if banner_type == "SUCCESS":
                    b_fill, b_bdr, b_tcol = BUTTERCUP_GREEN, WHITE, OUTLINE_BLACK
                elif banner_type == "ERROR":
                    b_fill, b_bdr, b_tcol = MOJO_PURPLE, TOXIC_GREEN, WHITE
                else:
                    b_fill, b_bdr, b_tcol = BUBBLES_BLUE, WHITE, OUTLINE_BLACK

                b_rect = Rectangle(cx, cy, cw, 34)
                draw_rectangle_rounded(b_rect, 0.25, 10, b_fill)
                draw_rectangle_rounded_lines(b_rect, 0.25, 10, b_bdr)
                draw_ui_text(ui_font, banner_text, cx + 16, cy + 9, 15, b_tcol)
                cy += 44

            # ================= TAB 1: DASHBOARD HOME =================
            if tasks.label:
                if pending_user is None or current_screen != Screen.USERS:
                    draw_skeleton(ui_font, tasks.label, anim_t, cx, cy, cw, sprites=sprites)
            elif current_screen == Screen.DASHBOARD:
                total_u, granted_c, safe_c, flagged_c, denied_c, denied_per_res = get_dashboard_counts(system)

                card_w = (cw - 3 * 16) / 4.0
                card_h = 122
                summary_cards = [
                    ("Total Registered Users", str(total_u), BLOSSOM_PINK, BLOSSOM_PINK, "heart"),
                    ("Access Requests Granted", str(granted_c), BUBBLES_BLUE, BUBBLES_BLUE, "bubble"),
                    ("Safe Accounts", str(safe_c), BUTTERCUP_GREEN, BUTTERCUP_GREEN, "bolt"),
                    ("Flagged / Denied", f"{flagged_c} / {denied_c}", MOJO_PURPLE, TOXIC_GREEN, "crown"),
                ]

                for idx, (c_lbl, c_num, c_main, c_accent, c_icon) in enumerate(summary_cards):
                    bx = cx + idx * (card_w + 16)
                    c_rect = Rectangle(bx, cy, card_w, card_h)
                    draw_rectangle_rounded(c_rect, 0.14, 12, CARD_BG)
                    draw_rectangle_rounded_lines(c_rect, 0.14, 12, c_accent)
                    draw_rectangle(int(bx + 12), int(cy), int(card_w - 24), 4, c_main)

                    draw_circle(int(bx + card_w - 32), int(cy + 34), 19, with_alpha(c_main, 48))
                    if c_icon == "heart":
                        draw_icon_heart(bx + card_w - 32, cy + 34, 11, c_main)
                    elif c_icon == "bubble":
                        draw_icon_bubble(bx + card_w - 32, cy + 34, 11, c_main)
                    elif c_icon == "bolt":
                        draw_icon_bolt(bx + card_w - 32, cy + 34, 11, c_main)
                    elif c_icon == "crown":
                        draw_icon_crown_m(bx + card_w - 32, cy + 34, 11, MOJO_PURPLE, TOXIC_GREEN)

                    draw_ui_text(ui_font, c_num, bx + 18, cy + 22, 34, c_accent if c_icon == "crown" else c_main)
                    draw_ui_text(ui_font, c_lbl, bx + 18, cy + 84, 14, TEXT_LIGHT)

                lower_y = cy + card_h + 16
                lower_h = (canvas_h - STATUS_H - 12) - lower_y
                left_w = int(cw * 0.578)
                right_x = cx + left_w + 18
                right_w = cw - left_w - 18

                act_rect = Rectangle(cx, lower_y, left_w, lower_h)
                draw_rectangle_rounded(act_rect, 0.08, 12, CARD_BG)
                draw_rectangle_rounded_lines(act_rect, 0.08, 12, CARD_BORDER)
                draw_ui_text(ui_font, "Recent Activity (Last 6 Attempts)", cx + 18, lower_y + 14, 18, BUBBLES_BLUE)
                draw_line(int(cx + 16), int(lower_y + 44), int(cx + left_w - 16), int(lower_y + 44), CARD_BORDER)

                recent_items = [r for r in reversed(system.history)
                                if current_user.role in (Role.ADMIN, Role.MANAGER)
                                or (r.user_id == current_user.user_id if r.user_id else r.username == current_user.username)][:6]
                if not recent_items:
                    draw_empty(ui_font, sprites, anim_t, cx, lower_y+44, left_w, lower_h-44, "Use Check Access to test permissions.")
                else:
                    for r_idx, rec in enumerate(recent_items):
                        ry = lower_y + 54 + r_idx * 44
                        if r_idx % 2 == 1:
                            draw_rectangle_rounded(Rectangle(cx + 12, ry - 4, left_w - 24, 36), 0.2, 6, CARD_ALT_BG)
                        t_str = rec.timestamp.split()[-1]
                        u_str = getattr(rec, "username", "unknown")
                        res_str = getattr(rec, "resource", "-")
                        is_gr = getattr(rec, "granted", False)

                        draw_ui_text(ui_font, t_str, cx + 18, ry + 5, 14, TEXT_MUTED)
                        draw_ui_text(ui_font, u_str, cx + 98, ry + 5, 15, TEXT_LIGHT)
                        draw_ui_text(ui_font, res_str, cx + 225, ry + 5, 15, lighten_color(BUBBLES_BLUE, 0.5))

                        tag_col = BUTTERCUP_GREEN if is_gr else MOJO_PURPLE
                        tag_txt = "GRANTED" if is_gr else "DENIED"
                        tag_tcol = OUTLINE_BLACK if is_gr else WHITE
                        draw_rectangle_rounded(Rectangle(cx + left_w - 108, ry, 90, 26), 0.45, 8, tag_col)
                        tw = measure_text_ex(ui_font, tag_txt, 13, 1.0).x
                        draw_ui_text(ui_font, tag_txt, cx + left_w - 108 + (90 - tw) / 2.0, ry + 6, 13, tag_tcol)

                qa_h = 186
                qa_rect = Rectangle(right_x, lower_y, right_w, qa_h)
                draw_rectangle_rounded(qa_rect, 0.08, 12, CARD_BG)
                draw_rectangle_rounded_lines(qa_rect, 0.08, 12, CARD_BORDER)
                draw_ui_text(ui_font, "Quick Actions", right_x + 16, lower_y + 12, 18, BLOSSOM_PINK)

                can_manage = current_user.role in (Role.ADMIN, Role.MANAGER)
                bw_half = (right_w - 42) / 2.0
                if draw_styled_button(ui_font, Rectangle(right_x + 16, lower_y + 44, bw_half, 36), "Check Access", mpos, BUTTERCUP_GREEN, text_col=OUTLINE_BLACK, font_size=14):
                    current_screen = Screen.CHECK_ACCESS
                if draw_styled_button(ui_font, Rectangle(right_x + 26 + bw_half, lower_y + 44, bw_half, 36), "Register New User", mpos, BLOSSOM_PINK, font_size=14, disabled=current_user.role != Role.ADMIN):
                    current_screen = Screen.USERS
                    active_box = 32
                    reg_role_idx = Role.EMPLOYEE.value
                    show_register_form = True
                if draw_styled_button(ui_font, Rectangle(right_x + 16, lower_y + 90, bw_half, 36), "View Alerts", mpos, MOJO_PURPLE, border_col=TOXIC_GREEN, font_size=14, disabled=not can_manage):
                    current_screen = Screen.ALERTS
                if draw_styled_button(ui_font, Rectangle(right_x + 26 + bw_half, lower_y + 90, bw_half, 36), "Generate Report", mpos, BUBBLES_BLUE, text_col=OUTLINE_BLACK, font_size=14, disabled=not can_manage):
                    trigger_scan_fx("Generating Security Report", mode="scan", duration=0.95)
                    tasks.start("Generating report", saved_report, system.export_security_report)
                if draw_styled_button(ui_font, Rectangle(right_x + 16, lower_y + 136, right_w - 32, 36), "Load / Reload Data Files", mpos, (56, 42, 126, 255), border_col=BUBBLES_BLUE, font_size=14, disabled=current_user.role != Role.ADMIN):
                    current_screen = Screen.LOAD_DATA
                    set_feedback("INFO", "Use Reload Files to refresh inputs after saving your edits.")

                bc_y = lower_y + qa_h + 14
                bc_h = (lower_y + lower_h) - bc_y
                bc_rect = Rectangle(right_x, bc_y, right_w, bc_h)
                draw_rectangle_rounded(bc_rect, 0.08, 12, CARD_BG)
                draw_rectangle_rounded_lines(bc_rect, 0.08, 12, MOJO_PURPLE)
                draw_ui_text(ui_font, "Denied Attempts per Resource (1-D Array)", right_x + 16, bc_y + 10, 15, TOXIC_GREEN)

                max_den = max(denied_per_res + [1])
                bar_max_w = right_w - 195
                bar_palette = [BLOSSOM_PINK, BUBBLES_BLUE, MOJO_PURPLE, BUTTERCUP_GREEN]
                for idx, res_name in enumerate(resources[:5]):
                    by = bc_y + 34 + idx * 27
                    cnt = denied_per_res[idx] if idx < len(denied_per_res) else 0
                    draw_ui_text(ui_font, res_name[:17], right_x + 16, by + 3, 13, TEXT_LIGHT)
                    track_x = right_x + 150
                    draw_rectangle_rounded(Rectangle(track_x, by + 2, bar_max_w, 18), 0.4, 6, CARD_ALT_BG)
                    fill_w = max(8.0, (cnt / max_den) * bar_max_w) if cnt > 0 else 6.0
                    draw_rectangle_rounded(Rectangle(track_x, by + 2, fill_w, 18), 0.4, 6, bar_palette[idx % 4])
                    draw_ui_text(ui_font, str(cnt), track_x + bar_max_w + 10, by + 2, 14, WHITE)

            # ================= TAB 2: USERS =================
            elif current_screen == Screen.USERS:
                is_admin = system.is_admin(current_user)
                s_rect = Rectangle(cx, cy, 310, 36)
                if is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    active_box = 30 if check_collision_point_rec(mpos, s_rect) else 0
                prev_search_input = user_search_input
                user_search_input = handle_login_field(ui_font, s_rect, user_search_input, "Live search ID or Name...", 24, active_box == 30, False, anim_t, BUBBLES_BLUE)
                if user_search_input != prev_search_input:
                    user_scroll_offset = 0

                draw_ui_text(ui_font, "Sort:", cx + 332, cy + 9, 15, TEXT_MUTED)
                sort_specs = [
                    ("role",   "Role",            cx + 374, 78,  BLOSSOM_PINK,    WHITE,         14),
                    ("failed", "Failed Attempts", cx + 458, 126, MOJO_PURPLE,     WHITE,         13),
                    ("id",     "ID",              cx + 590, 64,  BUBBLES_BLUE,    OUTLINE_BLACK, 14),
                    ("risk",   "Risk",            cx + 660, 74,  TOXIC_GREEN,     OUTLINE_BLACK, 14),
                ]
                for s_key, s_lbl, sx, sw, s_col, s_active_txt, s_fs in sort_specs:
                    is_s_active = (active_sort_mode == s_key)
                    s_bg = s_col if is_s_active else CARD_BG
                    s_txt_col = s_active_txt if is_s_active else WHITE
                    if draw_styled_button(ui_font, Rectangle(sx, cy, sw, 36), s_lbl, mpos, s_bg, border_col=s_col, text_col=s_txt_col, font_size=s_fs):
                        def sorted_users(result, previous=active_sort_mode, label=s_lbl):
                            nonlocal active_sort_mode, user_scroll_offset
                            if result is False:
                                active_sort_mode = previous
                                set_feedback("ERROR", "Risk calculation failed. Check rules and history.")
                            else:
                                user_scroll_offset = 0
                                set_feedback("INFO", f"Sorted users by {label}.")
                        active_sort_mode = s_key
                        trigger_scan_fx(f"Sorting Users by {s_lbl}", mode="load", duration=0.45)
                        tasks.start(f"Sorting by {s_lbl}", sorted_users, system.insertion_sort, s_key)

                act_y = cy + 46
                if draw_styled_button(ui_font, Rectangle(cx, act_y, 175, 36), "+ Register New User", mpos, BLOSSOM_PINK, font_size=14, disabled=not is_admin):
                    reg_password = edit_password = ""
                    active_box = 32
                    reg_role_idx = Role.EMPLOYEE.value
                    show_register_form = not show_register_form
                    if show_register_form:
                        show_edit_form = False
                        reg_inline_error = ""
                if draw_styled_button(ui_font, Rectangle(cx + 185, act_y, 155, 36), "Edit User", mpos, MOJO_PURPLE, font_size=14, disabled=not is_admin):
                    if selected_user_id is None:
                        set_feedback("ERROR", "Click a user row in the table first to edit.")
                    else:
                        idx_match = next((i for i, u in enumerate(system.users) if u.user_id == selected_user_id), None)
                        if idx_match is not None:
                            u_target = system.users[idx_match]
                            show_register_form = False
                            reg_password = edit_password = ""
                            show_edit_form = True
                            edit_user_id = u_target.user_id
                            edit_name = u_target.username
                            edit_role_idx = u_target.role.value
                            edit_inline_error = ""
                            active_box = 33
                if draw_styled_button(ui_font, Rectangle(cx + 512, act_y, 156, 36), "Check Lock by ID", mpos, CARD_BG, border_col=TOXIC_GREEN, font_size=13):
                    target_id = user_search_input.strip() or selected_user_id or ""
                    locked = system.lookup_lock(target_id)
                    if locked is None:
                        set_feedback("ERROR", "Enter a valid user ID or select a row first.")
                    else:
                        state = "LOCKED" if locked else "ACTIVE"
                        set_feedback("INFO", f"Account {target_id} is {state}.")
                if draw_styled_button(ui_font, Rectangle(cx + 350, act_y, 150, 36), "Binary Search ID", mpos, CARD_BG, border_col=BUBBLES_BLUE, font_size=13):
                    query_id = user_search_input.strip()
                    if not query_id:
                        set_feedback("ERROR", "Enter a User ID (e.g. U004) in the search box first.")
                    else:
                        def found_user(matched, query=query_id):
                            nonlocal active_sort_mode, selected_user_id, user_search_input, user_scroll_offset
                            if matched is not None:
                                active_sort_mode = "id"
                                selected_user_id = user_search_input = matched.user_id
                                user_scroll_offset = 0
                                set_feedback("SUCCESS", f"Found {matched.user_id} ({matched.username}, {matched.role.name}).")
                            else:
                                set_feedback("ERROR", f"User ID '{query}' not found.")
                        trigger_scan_fx("Running Binary Search", mode="load", duration=0.45)
                        tasks.start("Searching users", found_user, system.binary_search_by_id, query_id)

                table_y = act_y + 46
                if show_register_form and is_admin:
                    form_h = 132
                    f_rect = Rectangle(cx, table_y, cw, form_h)
                    draw_rectangle_rounded(f_rect, 0.12, 10, CARD_BG)
                    draw_rectangle_rounded_lines(f_rect, 0.12, 10, BLOSSOM_PINK)
                    next_auto_id = system.generate_next_user_id()
                    draw_ui_text(ui_font, "Register New User (Auto ID)", cx + 16, table_y + 10, 16, BLOSSOM_PINK)

                    id_badge = Rectangle(cx + 16, table_y + 40, 145, 34)
                    draw_rectangle_rounded(id_badge, 0.2, 8, INPUT_DARK_BG)
                    draw_rectangle_rounded_lines(id_badge, 0.2, 8, BUBBLES_BLUE)
                    draw_ui_text(ui_font, f"ID: {next_auto_id}", cx + 30, table_y + 49, 15, BUBBLES_BLUE)

                    nm_box = Rectangle(cx + 172, table_y + 40, 210, 34)
                    if is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and check_collision_point_rec(mpos, nm_box):
                        active_box = 32
                    password_box = Rectangle(cx + 16, table_y + 84, 350, 34)
                    if is_key_pressed(KEY_TAB):
                        active_box = 32 if active_box == 34 else 34
                    if is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and check_collision_point_rec(mpos, password_box):
                        active_box = 34
                    reg_name = handle_login_field(ui_font, nm_box, reg_name, "Full Name / Username", 24, active_box == 32, False, anim_t, BLOSSOM_PINK)

                    reg_password = handle_login_field(ui_font, password_box, reg_password, "Password (required)", 64, active_box == 34, True, anim_t)

                    for r in Role:
                        rb = Rectangle(cx + 394 + r.value * 94, table_y + 40, 88, 34)
                        is_r = (reg_role_idx == r.value)
                        if draw_styled_button(ui_font, rb, r.name[:7], mpos, role_theme_color(r) if is_r else CARD_ALT_BG, border_col=role_theme_color(r), text_col=OUTLINE_BLACK if (is_r and r == Role.EMPLOYEE) else WHITE, font_size=13):
                            reg_role_idx = r.value

                    if draw_styled_button(ui_font, Rectangle(cx + cw - 186, table_y + 40, 82, 34), "Save", mpos, BUTTERCUP_GREEN, text_col=OUTLINE_BLACK, font_size=14):
                        clean_nm = reg_name.strip()
                        if not clean_nm:
                            reg_inline_error = "Error: Name cannot be empty."
                        else:
                            pending_user = (next_auto_id, clean_nm, Role(reg_role_idx).name)
                            def registered(result, uid=next_auto_id):
                                nonlocal pending_user
                                nonlocal reg_name, reg_password, reg_inline_error, user_search_input, ca_query
                                nonlocal selected_user_id, ca_user_id, ca_offset, user_scroll_offset, ca_result_granted
                                nonlocal reg_role_idx, show_register_form
                                pending_user = None
                                ok, msg = result
                                if ok:
                                    reg_name = reg_password = reg_inline_error = ""
                                    user_search_input = ca_query = ""
                                    selected_user_id = ca_user_id = uid
                                    ca_offset = max(0, len(system.users) - 10)
                                    user_scroll_offset = len(system.users) - 1
                                    ca_result_granted = None
                                    reg_role_idx = Role.EMPLOYEE.value
                                    show_register_form = False
                                else:
                                    reg_inline_error = msg
                                set_feedback("SUCCESS" if ok else "ERROR", msg)
                            tasks.start(f"Adding {clean_nm}", registered, system.register_user,
                                        next_auto_id, clean_nm, reg_password, Role(reg_role_idx), actor=current_user)

                    if draw_styled_button(ui_font, Rectangle(cx + cw - 96, table_y + 40, 82, 34), "Cancel", mpos, MOJO_PURPLE, font_size=14):
                        reg_password = ""
                        show_register_form = False
                        reg_inline_error = ""

                    if reg_inline_error:
                        draw_ui_text(ui_font, reg_inline_error, cx + 380, table_y + 94, 14, TOXIC_GREEN)
                    table_y += form_h + 12

                if show_edit_form and is_admin:
                    form_h = 132
                    e_rect = Rectangle(cx, table_y, cw, form_h)
                    draw_rectangle_rounded(e_rect, 0.12, 10, CARD_BG)
                    draw_rectangle_rounded_lines(e_rect, 0.12, 10, MOJO_PURPLE)
                    is_editing_self = (edit_user_id.lower() == current_user.user_id.lower())
                    hdr_edit = f"Edit User: {edit_user_id}  (Self-role change locked for ADMIN)" if is_editing_self else f"Edit User: {edit_user_id}"
                    draw_ui_text(ui_font, hdr_edit, cx + 16, table_y + 10, 16, MOJO_PURPLE)

                    id_badge = Rectangle(cx + 16, table_y + 40, 145, 34)
                    draw_rectangle_rounded(id_badge, 0.2, 8, INPUT_DARK_BG)
                    draw_rectangle_rounded_lines(id_badge, 0.2, 8, MOJO_PURPLE)
                    draw_ui_text(ui_font, f"ID: {edit_user_id}", cx + 30, table_y + 49, 15, TEXT_LIGHT)

                    enm_box = Rectangle(cx + 172, table_y + 40, 210, 34)
                    if is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and check_collision_point_rec(mpos, enm_box):
                        active_box = 33
                    password_box = Rectangle(cx + 16, table_y + 84, 350, 34)
                    if is_key_pressed(KEY_TAB):
                        active_box = 33 if active_box == 35 else 35
                    if is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and check_collision_point_rec(mpos, password_box):
                        active_box = 35
                    edit_name = handle_login_field(ui_font, enm_box, edit_name, "Username", 24, active_box == 33, False, anim_t, MOJO_PURPLE)

                    edit_password = handle_login_field(ui_font, password_box, edit_password, "New password (blank keeps current)", 64, active_box == 35, True, anim_t)

                    for r in Role:
                        rb = Rectangle(cx + 394 + r.value * 94, table_y + 40, 88, 34)
                        is_r = (edit_role_idx == r.value)
                        role_disabled = is_editing_self and (r != Role.ADMIN)
                        if draw_styled_button(ui_font, rb, r.name[:7], mpos, role_theme_color(r) if is_r else CARD_ALT_BG, border_col=role_theme_color(r), text_col=OUTLINE_BLACK if (is_r and r == Role.EMPLOYEE) else WHITE, font_size=13, disabled=role_disabled):
                            edit_role_idx = r.value

                    if draw_styled_button(ui_font, Rectangle(cx + cw - 186, table_y + 40, 82, 34), "Save", mpos, BUTTERCUP_GREEN, text_col=OUTLINE_BLACK, font_size=14):
                        idx_match = next((i for i, u in enumerate(system.users) if u.user_id == edit_user_id), None)
                        if idx_match is None:
                            edit_inline_error = "Error: User no longer exists."
                        else:
                            pending_user = (edit_user_id, edit_name, Role(edit_role_idx).name)
                            def edited(result):
                                nonlocal edit_password, show_edit_form, edit_inline_error, pending_user
                                pending_user = None
                                ok, msg = result
                                if ok:
                                    edit_password = edit_inline_error = ""
                                    show_edit_form = False
                                else:
                                    edit_inline_error = msg
                                set_feedback("SUCCESS" if ok else "ERROR", msg)
                            tasks.start(f"Saving {edit_name}", edited, system.edit_user,
                                        idx_match, edit_name, Role(edit_role_idx), actor=current_user, password=edit_password)

                    if draw_styled_button(ui_font, Rectangle(cx + cw - 96, table_y + 40, 82, 34), "Cancel", mpos, MOJO_PURPLE, font_size=14):
                        edit_password = ""
                        show_edit_form = False
                        edit_inline_error = ""

                    if edit_inline_error:
                        draw_ui_text(ui_font, edit_inline_error, cx + 380, table_y + 94, 14, TOXIC_GREEN)
                    elif is_editing_self:
                        draw_ui_text(ui_font, "Security policy: Admin cannot change their own role.", cx + 380, table_y + 94, 14, BUBBLES_BLUE)
                    table_y += form_h + 12

                live_query = user_search_input.strip()
                if not live_query:
                    filtered_users = system.users
                else:
                    if search_cache is None or search_cache[0] != live_query:
                        search_cache = (live_query, system.linear_search(live_query))
                    filtered_users = search_cache[1]
                tbl_h = (canvas_h - STATUS_H - 12) - table_y
                draw_rectangle_rounded(Rectangle(cx, table_y, cw, tbl_h), 0.06, 12, CARD_BG)
                draw_rectangle_rounded_lines(Rectangle(cx, table_y, cw, tbl_h), 0.06, 12, CARD_BORDER)

                col_scale = max(1.0, cw / 986.0)
                cols_x = [cx + 22, cx + 135 * col_scale, cx + 365 * col_scale, cx + 565 * col_scale, cx + 775 * col_scale]
                headers = ["ID", "Name", "Role", "Risk score" if active_sort_mode == "risk" else "Failed Attempts", "Status"]
                for hx, htxt in zip(cols_x, headers):
                    draw_ui_text(ui_font, htxt, hx, table_y + 14, 16, BUBBLES_BLUE)
                draw_line(int(cx + 14), int(table_y + 42), int(cx + cw - 14), int(table_y + 42), CARD_BORDER)

                max_rows = max(1, int((tbl_h - 54) // 38))
                wheel = int(get_mouse_wheel_move())
                user_scroll_offset = max(0, min(max(0, len(filtered_users) - max_rows), user_scroll_offset - wheel))

                if not filtered_users:
                    draw_empty(ui_font, sprites, anim_t, cx, table_y+48, cw, tbl_h-48,
                               "Try another name or ID." if live_query else "Register a user to begin.",
                               "No matching users" if live_query else "No data yet")
                for row_i, u in enumerate(filtered_users[user_scroll_offset:user_scroll_offset + max_rows]):
                    ry = table_y + 50 + row_i * 38
                    row_rect = Rectangle(cx + 12, ry - 4, cw - 24, 34)
                    is_row_sel = (selected_user_id == u.user_id)
                    if check_collision_point_rec(mpos, row_rect) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                        selected_user_id = u.user_id
                    if is_row_sel:
                        draw_rectangle_rounded(row_rect, 0.2, 6, with_alpha(BLOSSOM_PINK, 65))
                        draw_rectangle_rounded_lines(row_rect, 0.2, 6, BLOSSOM_PINK)
                    elif row_i % 2 == 1:
                        draw_rectangle_rounded(row_rect, 0.2, 6, CARD_ALT_BG)

                    is_flagged = (u.failed_attempts >= threshold)
                    st_lbl = "LOCKED" if u.locked else ("FLAGGED" if is_flagged else "SAFE")
                    st_col = TOXIC_GREEN if is_flagged or u.locked else BUTTERCUP_GREEN

                    draw_ui_text(ui_font, u.user_id, cols_x[0], ry + 4, 16, TEXT_LIGHT)
                    draw_ui_text(ui_font, u.username, cols_x[1], ry + 4, 16, TEXT_LIGHT)
                    draw_ui_text(ui_font, u.role.name, cols_x[2], ry + 4, 16, role_theme_color(u.role))
                    draw_ui_text(ui_font, str(u.risk_score if active_sort_mode == "risk" else u.failed_attempts), cols_x[3] + 45, ry + 4, 16, MOJO_PURPLE if is_flagged else TEXT_LIGHT)
                    draw_ui_text(ui_font, st_lbl, cols_x[4], ry + 4, 15, st_col)

            # ================= TAB 3: CHECK ACCESS =================
            elif current_screen == Screen.CHECK_ACCESS:
                left_panel = Rectangle(cx, cy, 430, (canvas_h - STATUS_H - 12) - cy)
                right_panel = Rectangle(cx + 448, cy, cw - 448, (canvas_h - STATUS_H - 12) - cy)

                draw_rectangle_rounded(left_panel, 0.08, 12, CARD_BG)
                draw_rectangle_rounded_lines(left_panel, 0.08, 12, CARD_BORDER)
                draw_ui_text(ui_font, "1. Select User", cx + 18, cy + 14, 18, BUBBLES_BLUE)

                search_box = Rectangle(cx + 16, cy + 45, 398, 34)
                if is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    active_box = 36 if check_collision_point_rec(mpos, search_box) else 0
                query = handle_login_field(ui_font, search_box, ca_query, "Search by name or ID", 30, active_box == 36, False, anim_t)
                if query != ca_query:
                    ca_query, ca_offset, ca_result_granted = query, 0, None
                candidates = access_candidates(system, current_user, ca_query)
                limit = 10
                total_candidates = len(candidates)
                max_scroll = max(0, total_candidates - limit)
                sel_pos = next((pos for pos, (_, u) in enumerate(candidates) if u.user_id == ca_user_id), 0 if total_candidates else -1)
                if sel_pos >= 0 and (ca_user_id is None or candidates[sel_pos][1].user_id != ca_user_id):
                    ca_user_id = candidates[sel_pos][1].user_id
                    ca_result_granted = None
                if check_collision_point_rec(mpos, left_panel):
                    wheel_delta = int(get_mouse_wheel_move())
                    if wheel_delta:
                        ca_offset = max(0, min(max_scroll, ca_offset - wheel_delta))
                ca_offset = max(0, min(max_scroll, ca_offset))
                pag_y = max(cy + 504, left_panel.y + left_panel.height - 46)
                if draw_styled_button(ui_font, Rectangle(cx + 16, pag_y, 90, 32), "Previous", mpos, CARD_BG, border_col=BUBBLES_BLUE, font_size=14, disabled=sel_pos <= 0):
                    sel_pos -= 1
                    ca_user_id = candidates[sel_pos][1].user_id
                    ca_result_granted = None
                    if sel_pos < ca_offset:
                        ca_offset = sel_pos
                    elif sel_pos >= ca_offset + limit:
                        ca_offset = sel_pos - limit + 1
                if draw_styled_button(ui_font, Rectangle(cx + 324, pag_y, 90, 32), "Next", mpos, CARD_BG, border_col=BUBBLES_BLUE, font_size=14, disabled=sel_pos < 0 or sel_pos >= total_candidates - 1):
                    sel_pos += 1
                    ca_user_id = candidates[sel_pos][1].user_id
                    ca_result_granted = None
                    if sel_pos < ca_offset:
                        ca_offset = sel_pos
                    elif sel_pos >= ca_offset + limit:
                        ca_offset = sel_pos - limit + 1
                ca_offset = max(0, min(max_scroll, ca_offset))
                page = candidates[ca_offset:ca_offset + limit]
                count_text = f"{sel_pos + 1} of {total_candidates}" if sel_pos >= 0 else "No matching users"
                count_w = measure_text_ex(ui_font, count_text, 15, 1.0).x
                draw_ui_text(ui_font, count_text, cx + 215 - count_w / 2.0, pag_y + 8, 15, TEXT_LIGHT)
                if not page:
                    draw_empty(ui_font, sprites, anim_t, cx, cy+90, 430, 390, "Try another name or ID.", "No matching users")
                for row, (idx, u) in enumerate(page):
                    ub = Rectangle(cx + 16, cy + 88 + row * 41, 398, 35)
                    is_u_sel = (ca_user_id == u.user_id)
                    rcol = role_theme_color(u.role)
                    if draw_styled_button(
                        ui_font, ub,
                        f"{u.user_id} - {u.username}  [{u.role.name}]",
                        mpos,
                        with_alpha(rcol, 190) if is_u_sel else CARD_ALT_BG,
                        border_col=rcol if is_u_sel else CARD_BORDER,
                        text_col=OUTLINE_BLACK if (is_u_sel and u.role == Role.EMPLOYEE) else WHITE,
                        font_size=14,
                    ):
                        ca_user_id = u.user_id
                        ca_result_granted = None
                ca_user_idx = candidates[sel_pos][0] if sel_pos >= 0 else None

                draw_rectangle_rounded(right_panel, 0.08, 12, CARD_BG)
                draw_rectangle_rounded_lines(right_panel, 0.08, 12, CARD_BORDER)
                rx = cx + 468
                rw = cw - 488
                draw_ui_text(ui_font, "2. Select Target Resource", rx, cy + 14, 18, BLOSSOM_PINK)

                res_list = system.resources
                if not res_list:
                    draw_empty(ui_font, sprites, anim_t, rx, cy + 34, rw, 150, "Check permissions.txt.")
                ca_res_idx = min(ca_res_idx, max(0, len(res_list)-1))
                btn_w2 = (rw - 14) / 2.0
                for idx, res_name in enumerate(res_list):
                    col_i = idx % 2
                    row_i = idx // 2
                    rb = Rectangle(rx + col_i * (btn_w2 + 14), cy + 48 + row_i * 44, btn_w2, 36)
                    is_r_sel = (ca_res_idx == idx)
                    if draw_styled_button(
                        ui_font, rb, res_name, mpos,
                        BUBBLES_BLUE if is_r_sel else CARD_ALT_BG,
                        border_col=WHITE if is_r_sel else BUBBLES_BLUE,
                        text_col=OUTLINE_BLACK if is_r_sel else TEXT_LIGHT,
                        font_size=14,
                    ):
                        ca_res_idx = idx
                        ca_result_granted = None

                if draw_styled_button(ui_font, Rectangle(rx, cy + 188, rw, 44), "CHECK ACCESS", mpos, BLOSSOM_PINK, border_col=WHITE, font_size=18, disabled=ca_user_idx is None or not res_list):
                    if ca_user_idx is not None and res_list:
                        def checked(result, user=system.users[ca_user_idx], resource=res_list[ca_res_idx]):
                            nonlocal active_sort_mode, ca_result_granted, ca_result_reason
                            granted, reason = result
                            active_sort_mode = ""
                            ca_result_granted, ca_result_reason = granted, reason
                            if granted is None:
                                set_feedback("ERROR", reason)
                            elif system.analysis_error or system.lock_warning:
                                set_feedback("ERROR", system.analysis_error or system.lock_warning)
                            elif user.locked:
                                set_feedback("ERROR", f"{user.username} is locked. Review Alerts for details.")
                            elif granted:
                                set_feedback("SUCCESS", f"GRANTED: {user.username} accessed {resource}.")
                            else:
                                set_feedback("ERROR", f"DENIED: {user.username} blocked from {resource}.")
                        ca_result_granted = None
                        target_u = system.users[ca_user_idx]
                        trigger_scan_fx(
                            f"Scanning {target_u.username} -> {res_list[ca_res_idx]}",
                            mode="check",
                            duration=0.60,
                            role_key=role_to_sprite_key(target_u.role),
                        )
                        tasks.start("Checking access", checked, system.check_access, ca_user_idx, ca_res_idx, actor=current_user)

                res_box = Rectangle(rx, cy + 248, rw, max(220, right_panel.height - 264))
                if ca_result_granted is None:
                    draw_rectangle_rounded(res_box, 0.12, 12, CARD_ALT_BG)
                    draw_rectangle_rounded_lines(res_box, 0.12, 12, CARD_BORDER)
                    draw_ui_text(ui_font, "Select a user and resource, then click CHECK ACCESS.", rx + 24, cy + 345, 16, TEXT_MUTED)
                elif ca_result_granted:
                    draw_rectangle_rounded(res_box, 0.12, 14, BUTTERCUP_GREEN)
                    draw_rectangle_rounded_lines(res_box, 0.12, 14, WHITE)
                    draw_icon_bolt(rx + 56, cy + 306, 22, OUTLINE_BLACK)
                    draw_ui_text(ui_font, "ACCESS GRANTED", rx + 96, cy + 288, 34, OUTLINE_BLACK)
                    draw_ui_text(ui_font, ca_result_reason, rx + 28, cy + 352, 17, OUTLINE_BLACK)
                else:
                    draw_rectangle_rounded(res_box, 0.12, 14, MOJO_PURPLE)
                    draw_rectangle_rounded_lines(res_box, 0.12, 14, TOXIC_GREEN)
                    draw_icon_crown_m(rx + 56, cy + 306, 22, WHITE, TOXIC_GREEN)
                    draw_ui_text(ui_font, "ACCESS DENIED", rx + 96, cy + 288, 34, TOXIC_GREEN)
                    draw_ui_text(ui_font, ca_result_reason, rx + 28, cy + 352, 17, WHITE)

                if scan_fx_t > 0 and scan_fx_mode == "check" and scan_fx_dur > 0:
                    draw_character_scan_overlay(
                        ui_font, sprites, scan_fx_label, "check",
                        1.0 - (scan_fx_t / scan_fx_dur), anim_t,
                        res_box.x, res_box.y, res_box.width, res_box.height,
                        role_key=scan_fx_role,
                    )

            # ================= TAB 4: PERMISSION MATRIX =================
            elif current_screen == Screen.PERMISSION_MATRIX:
                if matrix_draft is None:
                    matrix_draft = [row[:] for row in system.permission_matrix]
                is_admin = system.is_admin(current_user)
                draw_ui_text(ui_font, "Role x Resource Permission Matrix", cx, cy + 4, 22, TEXT_LIGHT)
                mode_note = "Save or discard edits before reloading files." if is_admin else "View-Only Mode (Current user role row highlighted)"
                draw_ui_text(ui_font, mode_note, cx, cy + 34, 15, TOXIC_GREEN if is_admin else TEXT_MUTED)

                if is_admin:
                    if draw_styled_button(ui_font, Rectangle(cx + cw - 380, cy + 8, 132, 40), "Discard edits", mpos,
                                          CARD_BG, border_col=BLOSSOM_PINK, font_size=14, disabled=matrix_draft == system.permission_matrix):
                        matrix_draft = [row[:] for row in system.permission_matrix]
                        set_feedback("INFO", "Restored saved permissions.")
                    if draw_styled_button(ui_font, Rectangle(cx + cw - 235, cy + 8, 235, 40), "Save to permissions.txt", mpos, BUTTERCUP_GREEN, text_col=OUTLINE_BLACK, font_size=15):
                        def saved_matrix(result):
                            ok, msg = result
                            if ok:
                                system.permission_matrix = [row[:] for row in matrix_draft]
                            set_feedback("SUCCESS" if ok else "ERROR", msg)
                        trigger_scan_fx("Saving Permission Matrix", mode="load", duration=0.55)
                        tasks.start("Saving permissions", saved_matrix, persist_permission_matrix, system, matrix_draft)

                if not resources:
                    draw_empty(ui_font, sprites, anim_t, cx + 190, cy + 78, cw - 190, 390, "Check data/permissions.txt.")
                num_cols = len(resources)
                grid_y = cy + 68
                col_w = (cw - 200) / max(1, num_cols)
                row_h = 84

                for c_idx, res_name in enumerate(resources):
                    hx = cx + 195 + c_idx * col_w
                    draw_rectangle_rounded(Rectangle(hx + 4, grid_y, col_w - 8, 42), 0.25, 8, CARD_BG)
                    tw = measure_text_ex(ui_font, res_name, 14, 1.0).x
                    draw_ui_text(ui_font, res_name, hx + (col_w - tw) / 2.0, grid_y + 14, 14, BUBBLES_BLUE)

                for r in Role:
                    ry = grid_y + 52 + r.value * (row_h + 10)
                    is_curr_row = (current_user.role == r)
                    rcol = role_theme_color(r)

                    row_bg = Rectangle(cx, ry, cw, row_h)
                    draw_rectangle_rounded(row_bg, 0.14, 10, with_alpha(rcol, 55) if is_curr_row else CARD_BG)
                    draw_rectangle_rounded_lines(row_bg, 0.14, 10, rcol if is_curr_row else CARD_BORDER)

                    draw_sprite_key(sprites, role_to_sprite_key(r), int(cx + 36), int(ry + row_h / 2), 20)
                    draw_ui_text(ui_font, r.name, cx + 68, ry + 24, 17, WHITE if is_curr_row else TEXT_LIGHT)
                    if is_curr_row:
                        draw_ui_text(ui_font, "(Your Role)", cx + 68, ry + 48, 12, rcol)

                    for c_idx in range(num_cols):
                        cell_x = cx + 195 + c_idx * col_w + 6
                        cell_rect = Rectangle(cell_x, ry + 12, col_w - 12, row_h - 24)
                        allowed = (matrix_draft[r.value][c_idx] == 1)
                        c_hov = is_admin and check_collision_point_rec(mpos, cell_rect)

                        c_bg = with_alpha(BUTTERCUP_GREEN, 55) if allowed else with_alpha(MOJO_PURPLE, 55)
                        c_bdr = BUTTERCUP_GREEN if allowed else MOJO_PURPLE
                        draw_rectangle_rounded(cell_rect, 0.22, 10, lighten_color(c_bg, 0.15) if c_hov else c_bg)
                        draw_rectangle_rounded_lines(cell_rect, 0.22, 10, WHITE if c_hov else c_bdr)

                        mid_x = cell_rect.x + cell_rect.width / 2.0
                        mid_y = cell_rect.y + cell_rect.height / 2.0
                        if allowed:
                            draw_check_symbol(mid_x - 28, mid_y, 11, BUTTERCUP_GREEN)
                            draw_ui_text(ui_font, "ALLOW", mid_x - 8, mid_y - 7, 14, BUTTERCUP_GREEN)
                        else:
                            draw_cross_symbol(mid_x - 28, mid_y, 10, MOJO_PURPLE)
                            draw_ui_text(ui_font, "DENY", mid_x - 8, mid_y - 7, 14, lighten_color(MOJO_PURPLE, 0.35))

                        if c_hov and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                            matrix_draft[r.value][c_idx] = 0 if allowed else 1
                            new_state = "ALLOWED" if matrix_draft[r.value][c_idx] == 1 else "DENIED"
                            set_feedback("INFO", f"Unsaved change. {r.name} -> {resources[c_idx]} set to {new_state}. Click Save to apply.")

            # ================= TAB 5: ACCESS HISTORY =================
            elif current_screen == Screen.ACCESS_HISTORY:
                for idx, (f_key, f_lbl, f_col) in enumerate([
                    ("ALL", "All", BUBBLES_BLUE),
                    ("GRANTED", "Granted", BUTTERCUP_GREEN),
                    ("DENIED", "Denied", MOJO_PURPLE),
                ]):
                    fb = Rectangle(cx + idx * 108, cy, 100, 36)
                    is_f = (history_filter == f_key)
                    if draw_styled_button(ui_font, fb, f_lbl, mpos, f_col if is_f else CARD_BG, border_col=f_col, text_col=OUTLINE_BLACK if (is_f and f_key != "DENIED") else WHITE, font_size=14):
                        if f_key == "ALL":
                            history_hidden_count = 0
                            demo_hidden = False
                        history_filter = f_key
                        history_scroll = 0

                visible_hist, demo = history_rows(system, history_hidden_count, demo_hidden, history_filter)
                if draw_styled_button(ui_font, Rectangle(cx + cw - 244, cy, 116, 36), "Clear View", mpos, CARD_BG, border_col=BLOSSOM_PINK, font_size=14):
                    history_hidden_count = len(system.history)
                    demo_hidden = True
                    visible_hist, demo = [], False
                    history_scroll = 0
                    set_feedback("INFO", "Cleared current view (underlying audit log preserved).")

                if draw_styled_button(ui_font, Rectangle(cx + cw - 120, cy, 120, 36), "Export", mpos, BUTTERCUP_GREEN, text_col=OUTLINE_BLACK, font_size=14, disabled=demo):
                    trigger_scan_fx("Exporting Security Report", mode="scan", duration=0.95)
                    tasks.start("Generating report", saved_report, system.export_security_report)

                note = "Demo only" if demo else ("Click All to restore" if demo_hidden else system.history_error or f"{len(visible_hist)} entries")
                draw_ui_text(ui_font, note, cx + 336, cy + 10, 14, TEXT_MUTED)

                tbl_y = cy + 48
                tbl_h = (canvas_h - STATUS_H - 12) - tbl_y
                draw_rectangle_rounded(Rectangle(cx, tbl_y, cw, tbl_h), 0.06, 12, CARD_BG)
                draw_rectangle_rounded_lines(Rectangle(cx, tbl_y, cw, tbl_h), 0.06, 12, CARD_BORDER)

                col_scale = max(1.0, cw / 986.0)
                h_cols = [cx + 22, cx + 210 * col_scale, cx + 310 * col_scale, cx + 475 * col_scale, cx + 745 * col_scale]
                for hx, htxt in zip(h_cols, ["Time", "User ID", "Name", "Resource", "Result"]):
                    draw_ui_text(ui_font, htxt, hx, tbl_y + 14, 16, BUBBLES_BLUE)
                draw_line(int(cx + 14), int(tbl_y + 42), int(cx + cw - 14), int(tbl_y + 42), CARD_BORDER)

                max_h_rows = max(1, int((tbl_h - 54) // 36))
                wheel = int(get_mouse_wheel_move())
                history_scroll = max(0, min(max(0, len(visible_hist) - max_h_rows), history_scroll - wheel))

                if not visible_hist:
                    hint = "Select All to restore saved checks." if demo_hidden else "Try another filter or use Check Access."
                    draw_empty(ui_font, sprites, anim_t, cx, tbl_y+48, cw, tbl_h-48, hint, "No matching checks")
                elif demo:
                    draw_empty(ui_font, sprites, anim_t, cx, tbl_y+170, cw, tbl_h-170, "The rows above are examples. Use Check Access to add a record.")
                if visible_hist:
                    for r_i, rec in enumerate(visible_hist[history_scroll:history_scroll + max_h_rows]):
                        ry = tbl_y + 50 + r_i * 36
                        if r_i % 2 == 1:
                            draw_rectangle_rounded(Rectangle(cx + 12, ry - 4, cw - 24, 32), 0.2, 6, CARD_ALT_BG)

                        t_val = getattr(rec, "timestamp", "--:--")
                        u_name = getattr(rec, "username", "-")
                        u_id = rec.user_id or next((u.user_id for u in system.users if u.username == u_name), "U---")
                        res_val = getattr(rec, "resource", "-")
                        gr = getattr(rec, "granted", False)

                        draw_ui_text(ui_font, t_val, h_cols[0], ry + 4, 15, TEXT_MUTED)
                        draw_ui_text(ui_font, u_id, h_cols[1], ry + 4, 15, TEXT_LIGHT)
                        draw_ui_text(ui_font, u_name, h_cols[2], ry + 4, 15, TEXT_LIGHT)
                        draw_ui_text(ui_font, res_val, h_cols[3], ry + 4, 15, lighten_color(BUBBLES_BLUE, 0.5))
                        draw_ui_text(ui_font, "GRANTED" if gr else "DENIED", h_cols[4], ry + 4, 15, BUTTERCUP_GREEN if gr else MOJO_PURPLE)

            elif current_screen == Screen.LOAD_DATA:
                draw_ui_text(ui_font, "Data Files", cx, cy + 6, 23, TEXT_LIGHT)
                if draw_styled_button(ui_font, Rectangle(cx + cw - 166, cy, 166, 38), "Reload Files", mpos, BLOSSOM_PINK, disabled=current_user.role != Role.ADMIN):
                    file_scroll = 0
                    if matrix_draft is not None and matrix_draft != system.permission_matrix:
                        set_feedback("ERROR", "Save or discard edits in Permission Matrix before reloading files.")
                    else:
                        trigger_scan_fx("Scanning & Reloading Data Files", mode="scan", duration=0.85)
                        tasks.start("Refreshing files", reloaded, reload_files, system)

                entries = [("users.txt", len(system.users)), ("permissions.txt", len(system.resources)),
                           ("requests.txt", len(system.requests)), ("rules.txt", len(system.rules))]
                errors = system.reload_errors or [msg for group in system.issues.values() for msg in group]
                errors = errors + [msg for msg in (system.analysis_error, system.lock_warning) if msg]
                if draw_styled_button(ui_font, Rectangle(cx + cw - 332, cy, 154, 38), f"File issues ({len(errors)})", mpos,
                                      CARD_BG, border_col=TOXIC_GREEN if errors else CARD_BORDER, font_size=14):
                    file_view, file_scroll = 4, 0
                for i, (filename, count) in enumerate(entries):
                    left = cx + i * (cw + 12) / 4
                    card = Rectangle(left, cy + 58, (cw - 36)/4, 78)
                    hover = check_collision_point_rec(mpos, card)
                    if hover and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                        file_view, file_scroll = i, 0
                    draw_rectangle_rounded(card, 0.18, 8, CARD_ALT_BG if file_view == i or hover else CARD_BG)
                    draw_rectangle_rounded_lines(card, 0.18, 8, BUBBLES_BLUE if file_view == i else CARD_BORDER)
                    draw_ui_text(ui_font, filename, left + 15, cy + 70, 16, BUBBLES_BLUE)
                    draw_ui_text(ui_font, f"{count} loaded", left + 15, cy + 99, 19, TEXT_LIGHT)
                hint = "Select a file above to preview its loaded rows. Scroll to see more."
                if file_view == 2:
                    hint = f"{system.request_matches()} of {len(system.requests)} requests match Users. The bundled sample uses separate demo accounts."
                if system.reload_errors:
                    hint = "Reload failed. Previews show the last good data. Open File issues for details."
                draw_ui_text(ui_font, hint, cx, cy + 153, 15, TEXT_MUTED)
                headers, rows = file_preview(system, file_view, errors)
                file_scroll = draw_records(ui_font, cx, cy + 185, cw, canvas_h - 42 - cy - 185,
                    headers, rows, file_scroll, "No file issues found." if file_view == 4 else "No rows loaded. See File issues.", sprites, anim_t)

            elif current_screen == Screen.PROCESS_REQUESTS:
                matches = system.request_matches()
                draw_ui_text(ui_font, "Process Requests", cx, cy + 6, 21, TEXT_LIGHT)
                draw_ui_text(ui_font, f"requests.txt    /    {len(system.requests)} rows    /    {matches} match Users", cx + 400, cy + 9, 16, BUBBLES_BLUE)
                hint = ("Run User File checks matching requests.txt rows. Replay History retests saved checks with current permissions."
                        if matches else "No file IDs match Users. Run Demo for the sample, or Replay History to test your users with current permissions.")
                draw_ui_text(ui_font, hint, cx, cy + 44, 15, TEXT_MUTED)
                options = [("Run Demo", 0, not system.requests), ("Run User File", 178, not matches),
                           ("Replay History", 356, not system.history)]
                scan_titles = ("Running Demo Security Scan", "Scanning User Request File", "Replaying Access History Scan")
                for i, (label, left, disabled) in enumerate(options):
                    if draw_styled_button(ui_font, Rectangle(cx + left, cy + 78, 166, 38), label, mpos,
                                          BLOSSOM_PINK if i == 0 else MOJO_PURPLE, disabled=disabled):
                        trigger_scan_fx(scan_titles[i], mode="scan", duration=1.05)
                        tasks.start("Processing requests", finished_batch, system.process_batch, i == 0, replay=i == 2)
                batch = system.batch
                if batch:
                    denied = sum(not rec.granted for rec in batch.history)
                    msg = (f"Last run: {system.batch_label}    /    {len(batch.history)} checks    /    {denied} denied    /    "
                           f"{len(batch.alerts)} alerts    /    {len(batch.locked_ids())} locked    /    {system.batch_skipped} skipped")
                    if draw_styled_button(ui_font, Rectangle(cx + cw - 150, cy + 78, 150, 38), "View Report", mpos, CARD_BG, border_col=BUBBLES_BLUE):
                        report_filename = system.batch_filename
                        report_saved_notice = ""
                        report_scroll_offset = 0
                        current_screen = Screen.REPORTS
                    rows = [(r.timestamp[-8:], r.user_id, r.username[:18], r.resource, "GRANTED" if r.granted else "DENIED")
                            for r in batch.history]
                    headers = [(20, "Time"), (140, "ID"), (235, "Name"), (475, "Resource"), (788, "Result")]
                else:
                    msg = f"Input preview    /    {len(system.history)} saved checks available for replay. Simulations leave your accounts and logs unchanged."
                    headers, rows = file_preview(system, 2, [])
                draw_ui_text(ui_font, msg, cx, cy + 134, 15, TEXT_MUTED)
                batch_scroll = draw_records(ui_font, cx, cy + 168, cw, canvas_h - 42 - cy - 168, headers, rows,
                                            batch_scroll, "No requests loaded. Check Data Files or make a check in Check Access.", sprites, anim_t)

            elif current_screen == Screen.HEATMAP:
                draw_ui_text(ui_font, "Access Heatmap", cx, cy + 6, 23, TEXT_LIGHT)
                if draw_styled_button(ui_font, Rectangle(cx + cw - 300, cy, 138, 38), "Saved checks", mpos, BLOSSOM_PINK if not batch_heatmap else CARD_BG):
                    batch_heatmap = False
                if draw_styled_button(ui_font, Rectangle(cx + cw - 150, cy, 150, 38), "Latest batch", mpos, BLOSSOM_PINK if batch_heatmap else CARD_BG, disabled=not system.batch):
                    batch_heatmap = True
                source = system.batch if batch_heatmap and system.batch else system
                if source.analysis_error:
                    draw_ui_text(ui_font, source.analysis_error, cx, cy + 72, 16, TOXIC_GREEN)
                else:
                    if not source.history:
                        draw_empty(ui_font, sprites, anim_t, cx, cy+66, cw, 420, "Run a batch or check access to populate the heatmap.")
                    else:
                        draw_heatmap(ui_font, cx, cy + 66, cw, source)

            elif current_screen == Screen.ALERTS:
                admin = system.is_admin(current_user)
                draw_ui_text(ui_font, "Alerts and account locks", cx, cy + 7, 22, TEXT_LIGHT)
                if draw_styled_button(ui_font, Rectangle(cx + cw - 380, cy, 172, 38), "Reset Attempts", mpos, MOJO_PURPLE, disabled=not admin):
                    def reset_done(ok):
                        set_feedback("SUCCESS" if ok else "ERROR", "Login and denial counts reset. Risk unchanged." if ok else "Reset failed.")
                    trigger_scan_fx("Resetting Security Counters", mode="scan", duration=0.75)
                    tasks.start("Resetting attempts", reset_done, system.reset_attempts, current_user)
                label = "Confirm Review" if review_pending else "Review & Reset Risk"
                if draw_styled_button(ui_font, Rectangle(cx + cw - 198, cy, 198, 38), label, mpos, BLOSSOM_PINK, font_size=15, disabled=not admin):
                    if review_pending:
                        review_pending = False
                        def review_done(ok):
                            set_feedback("SUCCESS" if ok else "ERROR", "Risk reset. Saved history preserved." if ok else "Unable to save review.")
                        trigger_scan_fx("Recalculating Risk & Alerts", mode="scan", duration=0.90)
                        tasks.start("Reviewing risk", review_done, system.review_risk, current_user)
                    else:
                        review_pending = True
                note = "Confirm to clear all active risk alerts and risk locks. Leave this tab to cancel." if review_pending else f"Risk locks at {LOCK_THRESHOLD} points. Login locks after 3 failed logins. Batch alerts appear in their report."
                draw_ui_text(ui_font, system.analysis_error or system.lock_warning or note, cx, cy + 56, 15, TOXIC_GREEN if review_pending else TEXT_MUTED)
                by_id = {int(u.user_id.lstrip("U")): u for u in system.users}
                rows = [(u.user_id, u.username[:18], "Risk threshold" if u.risk_score >= LOCK_THRESHOLD else "Login failures",
                         "LOCKED", u.risk_score) for u in system.users if u.locked]
                for uid, when, severity, rule in system.alerts:
                    user = by_id.get(uid)
                    rows.append((user.user_id if user else f"U{uid:03d}", user.username[:18] if user else "Unknown",
                                 rule.replace("_", " ").title() + "  " + when, severity, user.risk_score if user else "-"))
                rows.extend((u.user_id, u.username[:18], f"{u.failed_attempts} denied checks", "FLAGGED", u.risk_score)
                            for u in system.users if u.failed_attempts >= threshold and not u.locked)
                alerts_offset = draw_records(ui_font, cx, cy + 94, cw, canvas_h - 42 - cy - 94,
                    [(20, "ID"), (112, "Name"), (306, "Event"), (736, "Status"), (880, "Risk")],
                    rows, alerts_offset, "No current alerts or locks.", sprites, anim_t)

            # ================= TAB 7: REPORTS =================
            elif current_screen == Screen.REPORTS:
                if draw_styled_button(ui_font, Rectangle(cx, cy, 260, 44), "Generate Security Report", mpos, BLOSSOM_PINK, border_col=WHITE, font_size=16):
                    trigger_scan_fx("Generating Security Report", mode="scan", duration=0.95)
                    tasks.start("Generating report", saved_report, system.export_security_report)

                if draw_styled_button(ui_font, Rectangle(cx + 274, cy, 170, 44), "Run Demo Batch", mpos, BUBBLES_BLUE, text_col=OUTLINE_BLACK):
                    trigger_scan_fx("Running Demo Batch Scan", mode="scan", duration=1.05)
                    tasks.start("Running demo", finished_batch, system.run_demo)

                if report_saved_notice:
                    draw_ui_text(ui_font, report_saved_notice, cx + 454, cy + 13, 15, BUTTERCUP_GREEN if report_saved_notice.startswith("Exported") else BLOSSOM_PINK)

                prev_y = cy + 58
                prev_h = (canvas_h - STATUS_H - 12) - prev_y
                draw_rectangle_rounded(Rectangle(cx, prev_y, cw, prev_h), 0.06, 12, CARD_BG)
                draw_rectangle_rounded_lines(Rectangle(cx, prev_y, cw, prev_h), 0.06, 12, BUBBLES_BLUE)
                draw_ui_text(ui_font, f"Report Preview (data/{report_filename})", cx + 20, prev_y + 14, 17, BUBBLES_BLUE)
                draw_line(int(cx + 16), int(prev_y + 42), int(cx + cw - 16), int(prev_y + 42), CARD_BORDER)

                if report_filename not in report_cache and not tasks.label:
                    tasks.start("Opening report", lambda lines, key=report_filename: report_cache.update({key: lines}),
                                system.get_security_report_preview_lines, system.data_dir / report_filename)
                rep_lines = report_cache.get(report_filename, [])
                if not rep_lines and tasks.label:
                    for i in range(8):
                        draw_rectangle_rounded(Rectangle(cx+22, prev_y+60+i*42, cw*(.65 if i%3 else .42), 15),
                                               .8, 8, with_alpha(TEXT_MUTED, 75 + 38 * math.sin(4*anim_t-i*.4)))
                elif not rep_lines:
                    draw_empty(ui_font, sprites, anim_t, cx, prev_y+46, cw, prev_h-46, "Generate a report to see the results here.")
                max_rep_rows = max(1, int((prev_h - 58) // 24))
                rep_wheel = int(get_mouse_wheel_move())
                report_scroll_offset = max(0, min(max(0, len(rep_lines) - max_rep_rows), report_scroll_offset - rep_wheel))
                max_chars = max(96, int((cw - 44) / 8.2))
                for idx, line in enumerate(rep_lines[report_scroll_offset:report_scroll_offset + max_rep_rows]):
                    col_l = TOXIC_GREEN if ("LOCKED" in line or "CRITICAL" in line) else (BLOSSOM_PINK if ("===" in line or line.startswith("[")) else TEXT_LIGHT)
                    draw_ui_text(ui_font, line[:max_chars], cx + 22, prev_y + 50 + idx * 24, 14, col_l)

            # ================= TAB 8: HELP / ABOUT =================
            elif current_screen == Screen.ABOUT:
                ab_h = (canvas_h - STATUS_H - 12) - cy
                draw_rectangle_rounded(Rectangle(cx, cy, cw, ab_h), 0.06, 12, CARD_BG)
                draw_rectangle_rounded_lines(Rectangle(cx, cy, cw, ab_h), 0.06, 12, BLOSSOM_PINK)

                draw_ui_text(ui_font, "Vaultify - Access Control & Permission Management", cx + 24, cy + 18, 24, BLOSSOM_PINK)
                draw_ui_text(ui_font, "Notice: All user accounts, credentials, and logs in this application are fictional.", cx + 24, cy + 52, 15, TOXIC_GREEN)

                draw_ui_text(ui_font, "How to Use Vaultify:", cx + 24, cy + 92, 18, BUBBLES_BLUE)
                steps = [
                    "1. Select a character role on the sign-in screen (Blossom=Admin, Bubbles=Manager, Buttercup=Employee, Mojo=Guest).",
                    "2. Use 'Check Access' to test whether a user can open protected company resources.",
                    "3. View the 4x5 'Permission Matrix' (Admins can toggle cells and save to permissions.txt).",
                    "4. Use Data Files to reload inputs, Process Requests to test a batch, and Heatmap to compare time blocks.",
                ]
                for idx, st in enumerate(steps):
                    draw_ui_text(ui_font, st, cx + 32, cy + 122 + idx * 28, 15, TEXT_LIGHT)

                draw_ui_text(ui_font, "Project Team & Role Cast:", cx + 24, cy + 252, 18, BUTTERCUP_GREEN)
                cast_cards = [
                    (Role.ADMIN,    "Blossom (Admin)",     "Full system control, matrix editing, user registration & resets"),
                    (Role.MANAGER,  "Bubbles (Manager)",   "Audit logs, user directory, alerts & security reports"),
                    (Role.EMPLOYEE, "Buttercup (Employee)","Standard resource access & permission inspection"),
                    (Role.GUEST,    "Mojo Jojo (Guest)",   "Restricted visitor access & security alert testing"),
                ]
                for idx, (r_e, title_c, desc_c) in enumerate(cast_cards):
                    ry = cy + 286 + idx * 54
                    draw_sprite_key(sprites, role_to_sprite_key(r_e), int(cx + 46), int(ry + 18), 18)
                    draw_ui_text(ui_font, title_c, cx + 78, ry + 4, 16, role_theme_color(r_e))
                    draw_ui_text(ui_font, desc_c, cx + 275, ry + 4, 15, TEXT_LIGHT)

            if pending_user and current_screen == Screen.USERS:
                draw_rectangle(SIDEBAR_W, HEADER_H, canvas_w-SIDEBAR_W, canvas_h - 90, VIOLET_DARK)
                draw_skeleton(ui_font, "Users", anim_t, cx, 80, cw, sprites=sprites)
                draw_rectangle(cx, 114, cw, 140, VIOLET_DARK)
                draw_pending_user(ui_font, pending_user, anim_t, cx, cw, sprites=sprites)

            if scan_fx_t > 0 and scan_fx_mode != "check" and scan_fx_dur > 0 and not tasks.label:
                draw_character_scan_overlay(
                    ui_font, sprites, scan_fx_label, scan_fx_mode,
                    1.0 - (scan_fx_t / scan_fx_dur), anim_t,
                    SIDEBAR_W + 12, HEADER_H + 8, canvas_w - SIDEBAR_W - 24, canvas_h - HEADER_H - STATUS_H - 16,
                    role_key=scan_fx_role,
                )

            # Fade the content panel only. Navigation and hit areas stay stationary.
            if previous_page != current_screen:
                previous_page, transition = current_screen, 0.20
            if transition > 0:
                amount = (transition / .20) ** 2
                draw_rectangle(SIDEBAR_W, HEADER_H, canvas_w-SIDEBAR_W, canvas_h - 90, with_alpha(VIOLET_DARK, 150 * amount))
                draw_rectangle(SIDEBAR_W, HEADER_H, int((canvas_w-SIDEBAR_W)*(1-amount)), 3, with_alpha(BUBBLES_BLUE, 255*amount))
                transition = max(0, transition - dt)
            # --- PERSISTENT BOTTOM STATUS BAR ---
            sb_y = canvas_h - STATUS_H
            draw_rectangle(0, sb_y, canvas_w, STATUS_H, (12, 18, 48, 255))
            draw_line(0, sb_y, canvas_w, sb_y, with_alpha(BUBBLES_BLUE, 140))
            draw_circle(18, sb_y + 15, 5, BUTTERCUP_GREEN)
            draw_ui_text(ui_font, status_bar_text, 32, sb_y + 8, 13, TEXT_LIGHT)

        if app_stage != "APP":
            previous_page = None
        if tasks.label:
            draw_rectangle(0, canvas_h - 30, canvas_w, 30, BG_DEEP_BLUE)
            draw_ui_text(ui_font, tasks.label + "...", 32, canvas_h - 23, 15, BUBBLES_BLUE)
            draw_rectangle(int((anim_t * 540) % (canvas_w + 210)) - 210, canvas_h - 33, 210, 3, BLOSSOM_PINK)

        # ================= GLOBAL RAINBOW STAR CURSOR & CLICK STAR BURSTS =================
        n_trail = len(cursor_trail)
        for i in range(1, n_trail):
            frac = i / n_trail
            p0 = Vector2(cursor_trail[i - 1][0], cursor_trail[i - 1][1])
            p1 = Vector2(cursor_trail[i][0], cursor_trail[i][1])
            rc = RAINBOW_COLS[i % len(RAINBOW_COLS)]
            draw_line_ex(p0, p1, 2.0 + frac * 7.5, with_alpha(rc, int(frac * 210)))
            if i % 3 == 0:
                draw_sparkle_4pt(p1.x, p1.y, 3.0 + frac * 4.5, with_alpha(rc, int(frac * 230)))

        for cs in click_stars[:]:
            cs[0] += cs[2] * dt
            cs[1] += cs[3] * dt
            cs[3] += 140.0 * dt
            cs[4] -= dt * 1.45
            if cs[4] <= 0:
                click_stars.remove(cs)
            else:
                ccol = (int(cs[5]), int(cs[6]), int(cs[7]), int(cs[4] * 255))
                draw_star(cs[0], cs[1], cs[8] * cs[4] + 2.0, anim_t * 240.0, ccol, outline=True)

        if cursor_in_window:
            draw_star(mpos.x, mpos.y, 13.5, anim_t * 140.0, STAR_YELLOW, outline=True)

        finish_frame()

    tasks.close()
    show_cursor()
    for tex in sprites.values():
        unload_texture(tex)
    if ui_font.texture.id > 0:
        unload_font(ui_font)
    close_window()

if __name__ == "__main__":
    main()
