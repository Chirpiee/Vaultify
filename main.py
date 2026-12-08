import os
import math
import random
from PIL import Image as PILImage, ImageDraw, ImageFilter
from pyray import *
from backend import VaultifySystem, Role, Screen, User

# R9: Named Color Constants (4-tuples compatible with all pyray versions)
HEART_BAND_1     = (218, 22, 46, 255)
HEART_BAND_2     = (247, 152, 176, 255)
HEART_BAND_3     = (235, 84, 114, 255)
STAR_YELLOW      = (255, 240, 45, 255)

BLOSSOM_PINK     = (255, 85, 170, 255)
BUBBLES_BLUE     = (38, 195, 255, 255)
BUTTERCUP_GREEN  = (45, 225, 105, 255)
MOJO_PURPLE      = (162, 82, 255, 255)

OUTLINE_BLACK    = (24, 20, 32, 255)
BG_DEEP_BLUE     = (14, 22, 58, 255)
BG_ROYAL_PURPLE  = (54, 18, 108, 255)
VIOLET_DARK      = (20, 12, 48, 255)
CARD_BG          = (40, 24, 92, 255)
CARD_BORDER      = (115, 88, 190, 255)
INPUT_DARK_BG    = (26, 34, 68, 255)
INPUT_PURPLE_BG  = (38, 22, 92, 255)

TEXT_LIGHT       = (246, 244, 255, 255)
TEXT_MUTED       = (182, 175, 218, 255)

RAINBOW_COLS = [
    (255, 65, 110, 255),
    (255, 155, 45, 255),
    (255, 235, 50, 255),
    (55, 225, 110, 255),
    (45, 195, 255, 255),
    (165, 85, 255, 255),
]

TAB_META = [
    (Screen.DASHBOARD,         ICON_HOUSE,        "1. Dashboard",         BLOSSOM_PINK,    [Role.ADMIN, Role.MANAGER, Role.EMPLOYEE, Role.GUEST]),
    (Screen.LOAD_DATA,         ICON_FOLDER_OPEN,  "2. Load Data",         BUBBLES_BLUE,    [Role.ADMIN]),
    (Screen.USERS,             ICON_PLAYER_PLAY,  "3. Users",             BUBBLES_BLUE,    [Role.ADMIN, Role.MANAGER]),
    (Screen.REGISTER_USER,     ICON_FILE_ADD,     "4. Register User",     BLOSSOM_PINK,    [Role.ADMIN]),
    (Screen.CHANGE_ROLE,       ICON_SHIELD,       "5. Change Role",       BLOSSOM_PINK,    [Role.ADMIN]),
    (Screen.CHECK_ACCESS,      ICON_LOCK_OPEN,    "6. Check Access",      BUTTERCUP_GREEN, [Role.ADMIN, Role.MANAGER, Role.EMPLOYEE, Role.GUEST]),
    (Screen.PERMISSION_MATRIX, ICON_GRID,         "7. Permission Matrix", BUTTERCUP_GREEN, [Role.ADMIN, Role.MANAGER]),
    (Screen.ACCESS_HISTORY,    ICON_CLOCK,        "8. Access History",    BUBBLES_BLUE,    [Role.ADMIN, Role.MANAGER]),
    (Screen.SEARCH,            ICON_LENS,         "9. Search",            BUBBLES_BLUE,    [Role.ADMIN, Role.MANAGER]),
    (Screen.SORT,              ICON_ARROW_DOWN,   "10. Sort",             BUBBLES_BLUE,    [Role.ADMIN, Role.MANAGER]),
    (Screen.ALERTS,            ICON_WARNING,      "11. Alerts (5+)",      MOJO_PURPLE,     [Role.ADMIN]),
    (Screen.REPORTS,           ICON_FILE_SAVE,    "12. Reports",          BLOSSOM_PINK,    [Role.ADMIN]),
    (Screen.ABOUT,             ICON_INFO,         "13. About / Help",     BLOSSOM_PINK,    [Role.ADMIN, Role.MANAGER, Role.EMPLOYEE, Role.GUEST]),
    (Screen.LOGOUT,            ICON_EXIT,         "14. Logout",           MOJO_PURPLE,     [Role.ADMIN, Role.MANAGER, Role.EMPLOYEE, Role.GUEST]),
]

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

def text_box(rect: Rectangle, text: str, max_len: int, edit_mode: bool) -> str:
    """Wrapper around raygui's C char-buffer gui_text_box for Python strings."""
    buf = ffi.new(f"char[{max_len + 1}]", text.encode("utf-8")[:max_len])
    gui_text_box(rect, buf, max_len, edit_mode)
    return ffi.string(buf).decode("utf-8", errors="ignore")

def handle_login_field(
    font: Font,
    rect: Rectangle,
    value: str,
    placeholder: str,
    max_len: int,
    is_focused: bool,
    is_password: bool,
    anim_t: float,
) -> str:
    """Renders sleek rounded login inputs with focus glow."""
    if is_focused:
        draw_rectangle_rounded(
            Rectangle(rect.x - 3, rect.y - 3, rect.width + 6, rect.height + 6),
            0.25, 10, (255, 85, 170, 50)
        )
    bg = INPUT_DARK_BG if is_focused else INPUT_PURPLE_BG
    border = BLOSSOM_PINK if is_focused else (115, 88, 195, 230)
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
    ty = rect.y + (rect.height - 19) / 2
    if shown:
        draw_ui_text(font, shown, tx, ty, 19, TEXT_LIGHT)
    elif not is_focused:
        draw_ui_text(font, placeholder, tx, ty, 17, TEXT_MUTED)

    if is_focused and int(anim_t * 2.2) % 2 == 0:
        tw = measure_text_ex(font, shown, 19, 1.0).x
        draw_rectangle(int(tx + tw + 2), int(rect.y + 8), 2, int(rect.height - 16), BLOSSOM_PINK)

    return value

def _find_asset(base_name: str) -> str | None:
    """Finds ppg/mojo image regardless of extension."""
    for folder in ("assets", "."):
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

    # Soft two-layer whitish silhouette glow so characters stand out gently without looking harsh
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
    os.makedirs("assets", exist_ok=True)
    sprites: dict[str, Texture2D] = {}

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
            out_file = f"assets/v10_sprite_{key}.png"
            clean_im.save(out_file)
            tex = load_texture(out_file)
            set_texture_filter(tex, TEXTURE_FILTER_BILINEAR)
            sprites[key] = tex

    if mojo_path:
        mojo_img = PILImage.open(mojo_path).convert("RGBA")
        clean_mojo = _extract_single_character(mojo_img, None)
        out_mojo = "assets/v10_sprite_mojo.png"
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

    # Slower tail_lift keeps the trail visibly longer while still dissolving smoothly from the bottom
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

    # Delicate sparkles along the upper half of the elongated trail
    for i in range(1, 7):
        frac = tail_lift + (1.0 - tail_lift) * (0.32 + 0.65 * (i / 7.0))
        sx = start_x + dx * frac + math.sin(anim_t * 14.0 + i * 2.1) * 10.0
        sy = start_y + dy * frac + math.cos(anim_t * 14.0 + i * 2.1) * 10.0
        sp_alpha = int(215 * (i / 7.0) * fade_out)
        if sp_alpha > 4:
            draw_sparkle_4pt(sx, sy, 4.5 + 3.5 * (i / 7.0), with_alpha(inner_glow, sp_alpha))

def draw_sprite_key(sprites: dict[str, Texture2D], key: str, cx: int, cy: int, size: int, tint=WHITE):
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
        dst = Rectangle(cx - draw_w / 2, cy - draw_h / 2, draw_w, draw_h)
        draw_texture_pro(tex, src, dst, Vector2(0, 0), 0.0, tint)

def role_to_sprite_key(role: Role) -> str:
    return {
        Role.ADMIN: "bubbles",
        Role.MANAGER: "blossom",
        Role.EMPLOYEE: "buttercup",
        Role.GUEST: "mojo",
    }[role]

def generate_captcha_challenge() -> tuple[str, str, list[str]]:
    """Generates a 3x3 tile grid with 3 matching tiles of a target character."""
    targets = [
        ("bubbles", "Bubbles"),
        ("blossom", "Blossom"),
        ("buttercup", "Buttercup"),
        ("mojo", "Mojo Jojo"),
    ]
    t_key, t_name = random.choice(targets)
    others = [k for k, _ in targets if k != t_key]
    tiles = [t_key, t_key, t_key] + [random.choice(others) for _ in range(6)]
    random.shuffle(tiles)
    return t_key, t_name, tiles

def main():
    set_config_flags(FLAG_MSAA_4X_HINT)
    init_window(1280, 720, "Vaultify - Access Control & Permission Management")
    set_target_fps(60)
    hide_cursor()

    ui_font = load_clean_ui_font()
    gui_set_font(ui_font)
    gui_set_style(DEFAULT, TEXT_SIZE, 19)

    sprites = prepare_character_sprites()
    system = VaultifySystem()
    u_loaded, u_skipped = system.load_users()
    p_loaded, p_skipped = system.load_permissions()

    app_stage = "INTRO"
    anim_t = 0.0

    current_user: User | None = None
    current_screen = Screen.DASHBOARD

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

    load_status = f"Initial load: {u_loaded} users ({u_skipped} skipped), {p_loaded} resources."
    reg_id, reg_name, reg_pass = "", "", ""
    reg_role_idx = 2
    reg_msg = ""

    sel_user_idx = 0
    sel_role_idx = 0
    sel_res_idx = 0
    access_banner = ""
    access_granted_state: bool | None = None

    search_query = ""
    binary_id_query = ""
    binary_result_msg = ""
    report_msg = ""

    while not window_should_close():
        dt = get_frame_time()
        anim_t += dt

        mpos = get_mouse_position()
        cursor_trail.append((mpos.x, mpos.y))
        if len(cursor_trail) > 22:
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

        # ================= STAGE 1 & 2: MULTI-LAYER HEART INTRO & FADING TRAIL TRANSITION =================
        if app_stage in ("INTRO", "FLY_OUT"):
            clear_background(HEART_BAND_1)

            fly_expand = 0.0
            if app_stage == "FLY_OUT" and anim_t > 0.45:
                t_exp = (anim_t - 0.45) / 0.90
                fly_expand = (t_exp ** 2.0) * 95.0

            pulse = math.sin(anim_t * 3.2) * 0.55
            band_palette = [HEART_BAND_2, HEART_BAND_3, HEART_BAND_1]
            base_scales = [68.0, 60.0, 52.0, 44.5, 37.0, 29.5, 22.5, 16.0, 10.0, 4.8]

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
                draw_rectangle_gradient_v(0, 0, 1280, 720, with_alpha(BG_DEEP_BLUE, fade_a), with_alpha(BG_ROYAL_PURPLE, fade_a))

            hover = math.sin(anim_t * 3.8) * 7.0
            if app_stage == "INTRO":
                bux, buy = 305, int(292 - hover)
                bx, by   = 525, int(268 + hover)
                bcx, bcy = 750, int(288 - hover)
                mjx, mjy = 975, int(292 + hover * 0.8)

                # Subtle whitish ambient glow behind each character on the first screen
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
            draw_rectangle_gradient_v(0, 0, 1280, 720, BG_DEEP_BLUE, BG_ROYAL_PURPLE)

            bar_cols = [BUBBLES_BLUE, BLOSSOM_PINK, BUTTERCUP_GREEN, MOJO_PURPLE]
            for i, col in enumerate(bar_cols):
                draw_rectangle(i * 320, 0, 320, 6, col)
                draw_rectangle(i * 320, 714, 320, 6, col)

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

            cast_row = [
                (Role.ADMIN,    "bubbles",   "ADMIN",    "Bubbles",   310, 234, BUBBLES_BLUE),
                (Role.MANAGER,  "blossom",   "MANAGER",  "Blossom",   530, 222, BLOSSOM_PINK),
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

            role_hint = f"  [{selected_role.name}]" if selected_role is not None else ""
            draw_ui_text(ui_font, "Username" + role_hint, 456, 386, 16, TEXT_LIGHT)
            login_user = handle_login_field(ui_font, u_rect, login_user, "Enter your username", 32, active_box == 1 and not captcha_open, False, anim_t)

            draw_ui_text(ui_font, "Password", 456, 452, 16, TEXT_LIGHT)
            login_pass = handle_login_field(ui_font, p_rect, login_pass, "Enter your password", 32, active_box == 2 and not captcha_open, True, anim_t)

            # Interactive Tile-Challenge reCAPTCHA Box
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
                if selected_role is None:
                    login_msg = "Please select a character role above."
                elif not login_user.strip():
                    login_msg = "Please enter your username."
                elif not human_checked:
                    login_msg = "Please complete the 'I'm not a robot' verification."
                else:
                    user_obj, msg = system.authenticate(login_user, login_pass)
                    if user_obj:
                        if user_obj.role != selected_role:
                            login_msg = f"Role mismatch: '{user_obj.username}' is {user_obj.role.name}, not {selected_role.name}."
                        else:
                            current_user = user_obj
                            current_screen = Screen.DASHBOARD
                            app_stage = "APP"
                            login_pass = ""
                            login_msg = ""
                    else:
                        login_msg = msg

            if login_msg:
                msg_w = measure_text_ex(ui_font, login_msg, 14, 1.0).x
                draw_ui_text(ui_font, login_msg, 640 - msg_w / 2.0, 646, 14, BLOSSOM_PINK)

            foot = "Tab switches field  -  Enter logs in"
            fw = measure_text_ex(ui_font, foot, 13, 1.0).x
            draw_ui_text(ui_font, foot, 640 - fw / 2.0, 690, 13, (155, 142, 200, 210))

            # ---- POPUP TILE-SELECTION reCAPTCHA MODAL ----
            if captcha_open:
                draw_rectangle(0, 0, 1280, 720, (10, 6, 26, 165))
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

        # ================= STAGE 4: VIOLET DASHBOARD APP =================
        else:
            clear_background(VIOLET_DARK)

            draw_rectangle(0, 0, 255, 720, (16, 10, 42, 255))
            draw_line(255, 0, 255, 720, CARD_BORDER)
            draw_sprite_key(sprites, role_to_sprite_key(current_user.role), 52, 60, 28)
            draw_ui_text(ui_font, current_user.username.upper(), 98, 36, 21, TEXT_LIGHT)
            draw_ui_text(ui_font, current_user.role.name, 98, 63, 17, BLOSSOM_PINK)

            btn_y = 115
            for scr, icon_id, label, theme_col, allowed_roles in TAB_META:
                if current_user.role not in allowed_roles:
                    continue
                is_active = (current_screen == scr)
                if is_active:
                    draw_rectangle_rounded(Rectangle(8, btn_y - 2, 239, 38), 0.25, 10, with_alpha(theme_col, 75))
                    draw_rectangle_rounded(Rectangle(8, btn_y + 4, 5, 26), 0.5, 4, theme_col)
                if gui_button(Rectangle(14, btn_y, 229, 34), gui_icon_text(icon_id, " " + label)):
                    if scr == Screen.LOGOUT:
                        current_user = None
                        app_stage = "LOGIN"
                        login_msg = "Logged out safely."
                        break
                    current_screen = scr
                btn_y += 41

            if current_user is None:
                draw_star(mpos.x, mpos.y, 13.0, anim_t * 140.0, STAR_YELLOW, outline=True)
                end_drawing()
                continue

            theme_color = BLOSSOM_PINK
            tab_title = ""
            for scr, icon_id, label, col, _ in TAB_META:
                if scr == current_screen:
                    theme_color = col
                    tab_title = label
                    break

            draw_rectangle(256, 0, 1024, 68, CARD_BG)
            draw_rectangle(256, 65, 1024, 3, theme_color)
            draw_ui_text(ui_font, tab_title, 285, 21, 26, TEXT_LIGHT)

            cx, cy = 285, 92

            if current_screen == Screen.DASHBOARD:
                draw_ui_text(ui_font, f"Welcome to Vaultify, {current_user.username}!", cx, cy + 10, 28, TEXT_LIGHT)
                draw_sprite_key(sprites, role_to_sprite_key(current_user.role), cx + 875, cy + 60, 52)
                flagged_cnt = sum(1 for u in system.users if u.failed_attempts >= 5)
                total_denied = sum(system.denied_per_role)

                cards = [
                    ("Total Users", str(len(system.users)), BUBBLES_BLUE),
                    ("Total Denials", str(total_denied), MOJO_PURPLE),
                    ("Flagged (5+)", str(flagged_cnt), BLOSSOM_PINK),
                ]
                for idx, (ctitle, cval, ccol) in enumerate(cards):
                    bx = cx + idx * 305
                    draw_rectangle_rounded(Rectangle(bx, cy + 95, 280, 135), 0.12, 14, CARD_BG)
                    draw_rectangle_rounded_lines(Rectangle(bx, cy + 95, 280, 135), 0.12, 14, ccol)
                    draw_ui_text(ui_font, ctitle, bx + 22, cy + 115, 20, TEXT_MUTED)
                    draw_ui_text(ui_font, cval, bx + 22, cy + 155, 44, ccol)

            elif current_screen == Screen.LOAD_DATA:
                if gui_button(Rectangle(cx, cy + 20, 250, 45), gui_icon_text(ICON_FOLDER_OPEN, " Reload users.txt")):
                    ld, sk = system.load_users()
                    load_status = f"Users: {ld} loaded, {sk} malformed lines skipped."
                if gui_button(Rectangle(cx + 270, cy + 20, 280, 45), gui_icon_text(ICON_FILE_OPEN, " Reload permissions.txt")):
                    ld, sk = system.load_permissions()
                    load_status = f"Permissions: {ld} loaded, {sk} malformed lines skipped."
                draw_rectangle_rounded(Rectangle(cx, cy + 95, 900, 65), 0.12, 12, CARD_BG)
                draw_rectangle_rounded_lines(Rectangle(cx, cy + 95, 900, 65), 0.12, 12, BUBBLES_BLUE)
                draw_ui_text(ui_font, load_status, cx + 22, cy + 116, 20, BUTTERCUP_GREEN)

            elif current_screen == Screen.USERS:
                draw_ui_text(ui_font, "ID        Username          Role          Failed Attempts    Status", cx, cy + 10, 20, BUBBLES_BLUE)
                draw_line(cx, cy + 38, cx + 920, cy + 38, CARD_BORDER)
                for idx, u in enumerate(system.users[:14]):
                    ry = cy + 50 + idx * 38
                    status_txt = "FLAGGED" if u.failed_attempts >= 5 else ("LOCKED" if u.locked else "OK")
                    scol = HEART_BAND_1 if u.failed_attempts >= 5 else BUTTERCUP_GREEN
                    draw_ui_text(ui_font, f"{u.user_id:<9} {u.username:<17} {u.role.name:<13} {u.failed_attempts:<18} {status_txt}", cx, ry, 19, scol if status_txt != "OK" else TEXT_LIGHT)

            elif current_screen == Screen.REGISTER_USER:
                draw_ui_text(ui_font, "User ID (e.g. U012):", cx, cy + 10, 19, TEXT_LIGHT)
                if check_collision_point_rec(mpos, Rectangle(cx, cy + 35, 310, 36)) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    active_box = 10
                reg_id = text_box(Rectangle(cx, cy + 35, 310, 36), reg_id, 20, active_box == 10)

                draw_ui_text(ui_font, "Username:", cx, cy + 85, 19, TEXT_LIGHT)
                if check_collision_point_rec(mpos, Rectangle(cx, cy + 110, 310, 36)) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    active_box = 11
                reg_name = text_box(Rectangle(cx, cy + 110, 310, 36), reg_name, 25, active_box == 11)

                draw_ui_text(ui_font, "Password:", cx, cy + 160, 19, TEXT_LIGHT)
                if check_collision_point_rec(mpos, Rectangle(cx, cy + 185, 310, 36)) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    active_box = 12
                reg_pass = text_box(Rectangle(cx, cy + 185, 310, 36), reg_pass, 25, active_box == 12)

                draw_ui_text(ui_font, "Select Role:", cx, cy + 235, 19, TEXT_LIGHT)
                for r in Role:
                    if gui_button(Rectangle(cx + r.value * 145, cy + 260, 135, 38), r.name):
                        reg_role_idx = r.value
                draw_ui_text(ui_font, f"Selected: {Role(reg_role_idx).name}", cx, cy + 308, 19, BLOSSOM_PINK)

                if gui_button(Rectangle(cx, cy + 348, 240, 44), gui_icon_text(ICON_FILE_ADD, " Register User")):
                    ok, reg_msg = system.register_user(reg_id, reg_name, reg_pass, Role(reg_role_idx))
                    if ok:
                        reg_id, reg_name, reg_pass = "", "", ""
                draw_ui_text(ui_font, reg_msg, cx, cy + 410, 20, BUTTERCUP_GREEN if "Registered" in reg_msg else HEART_BAND_1)

            elif current_screen == Screen.CHANGE_ROLE:
                draw_ui_text(ui_font, "Select User:", cx, cy + 10, 20, TEXT_LIGHT)
                for idx, u in enumerate(system.users[:10]):
                    if gui_button(Rectangle(cx, cy + 40 + idx * 42, 330, 36), f"{u.user_id} - {u.username} ({u.role.name})"):
                        sel_user_idx = idx
                draw_ui_text(ui_font, "Pick New Role:", cx + 385, cy + 10, 20, TEXT_LIGHT)
                for r in Role:
                    if gui_button(Rectangle(cx + 385, cy + 40 + r.value * 48, 220, 40), r.name):
                        sel_role_idx = r.value
                if gui_button(Rectangle(cx + 385, cy + 260, 220, 45), gui_icon_text(ICON_OK_TICK, " Confirm Change")):
                    system.change_role(sel_user_idx, Role(sel_role_idx))

            elif current_screen == Screen.CHECK_ACCESS:
                draw_ui_text(ui_font, "1. Choose User:", cx, cy + 10, 20, TEXT_LIGHT)
                for idx, u in enumerate(system.users[:10]):
                    if gui_button(Rectangle(cx, cy + 40 + idx * 40, 285, 34), f"{u.username} ({u.role.name})"):
                        sel_user_idx = idx

                draw_ui_text(ui_font, "2. Choose Resource:", cx + 320, cy + 10, 20, TEXT_LIGHT)
                for idx, res in enumerate(system.resources):
                    if gui_button(Rectangle(cx + 320, cy + 40 + idx * 46, 260, 38), res):
                        sel_res_idx = idx

                if gui_button(Rectangle(cx + 320, cy + 310, 260, 50), gui_icon_text(ICON_LOCK_OPEN, " TEST ACCESS")):
                    granted, info = system.check_access(sel_user_idx, sel_res_idx)
                    access_granted_state = granted
                    access_banner = info

                if access_granted_state is not None:
                    bcol = BUTTERCUP_GREEN if access_granted_state else HEART_BAND_1
                    btext = "ACCESS GRANTED" if access_granted_state else "ACCESS DENIED"
                    draw_rectangle_rounded(Rectangle(cx + 615, cy + 80, 335, 185), 0.12, 14, bcol)
                    draw_ui_text(ui_font, btext, cx + 650, cy + 135, 28, WHITE)
                    draw_ui_text(ui_font, access_banner, cx + 650, cy + 180, 19, WHITE)

            elif current_screen == Screen.PERMISSION_MATRIX:
                for c_idx, res in enumerate(system.resources):
                    draw_ui_text(ui_font, res, cx + 180 + c_idx * 165, cy + 20, 19, TEXT_LIGHT)
                for r in Role:
                    ry = cy + 65 + r.value * 75
                    draw_ui_text(ui_font, r.name, cx + 10, ry + 18, 20, TEXT_LIGHT)
                    for c_idx in range(len(system.resources)):
                        val = system.permission_matrix[r.value][c_idx]
                        cell_col = BUTTERCUP_GREEN if val == 1 else HEART_BAND_1
                        draw_rectangle_rounded(Rectangle(cx + 180 + c_idx * 165, ry, 145, 55), 0.25, 10, cell_col)
                        draw_ui_text(ui_font, "ALLOWED" if val == 1 else "DENIED", cx + 205 + c_idx * 165, ry + 18, 17, WHITE)

            elif current_screen == Screen.ACCESS_HISTORY:
                if not system.history:
                    draw_ui_text(ui_font, "No access checks recorded yet. Use 'Check Access' tab first.", cx, cy + 30, 20, TEXT_MUTED)
                for idx, rec in enumerate(system.history[:13]):
                    ry = cy + 20 + idx * 40
                    col = BUTTERCUP_GREEN if rec.granted else HEART_BAND_1
                    status = "GRANTED" if rec.granted else "DENIED"
                    draw_ui_text(ui_font, f"[{rec.timestamp}]  {rec.username:<14} ->  {rec.resource:<15}  [{status}]", cx, ry, 19, col)

            elif current_screen == Screen.SEARCH:
                draw_ui_text(ui_font, "Linear Search (ID or Name):", cx, cy + 10, 19, TEXT_LIGHT)
                if check_collision_point_rec(mpos, Rectangle(cx, cy + 35, 300, 36)) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    active_box = 20
                search_query = text_box(Rectangle(cx, cy + 35, 300, 36), search_query, 25, active_box == 20)
                results = system.linear_search(search_query)
                for idx, u in enumerate(results[:8]):
                    draw_ui_text(ui_font, f"{u.user_id} | {u.username} | {u.role.name} | Denials: {u.failed_attempts}", cx, cy + 85 + idx * 32, 19, BUBBLES_BLUE)

                draw_ui_text(ui_font, "Binary Search (Exact ID, e.g. U004):", cx + 480, cy + 10, 19, TEXT_LIGHT)
                if check_collision_point_rec(mpos, Rectangle(cx + 480, cy + 35, 240, 36)) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    active_box = 21
                binary_id_query = text_box(Rectangle(cx + 480, cy + 35, 240, 36), binary_id_query, 15, active_box == 21)
                if gui_button(Rectangle(cx + 735, cy + 35, 175, 36), gui_icon_text(ICON_LENS, " Binary Find")):
                    found = system.binary_search_by_id(binary_id_query)
                    binary_result_msg = f"Found: {found.username} ({found.role.name})" if found else "ID not found"
                draw_ui_text(ui_font, binary_result_msg, cx + 480, cy + 85, 20, BUTTERCUP_GREEN)

            elif current_screen == Screen.SORT:
                if gui_button(Rectangle(cx, cy + 10, 205, 42), gui_icon_text(ICON_ARROW_DOWN, " Sort by Role")):
                    system.insertion_sort("role")
                if gui_button(Rectangle(cx + 225, cy + 10, 275, 42), gui_icon_text(ICON_ARROW_DOWN, " Sort by Failed Attempts")):
                    system.insertion_sort("failed")
                if gui_button(Rectangle(cx + 520, cy + 10, 185, 42), gui_icon_text(ICON_ARROW_DOWN, " Sort by ID")):
                    system.insertion_sort("id")
                for idx, u in enumerate(system.users[:12]):
                    draw_ui_text(ui_font, f"{u.user_id}   {u.username:<15}   {u.role.name:<10}   Failed: {u.failed_attempts}", cx, cy + 72 + idx * 36, 19, TEXT_LIGHT)

            elif current_screen == Screen.ALERTS:
                draw_ui_text(ui_font, "HIGH-RISK ACCOUNTS (5+ DENIED REQUESTS)", cx, cy + 10, 22, MOJO_PURPLE)
                flagged = [u for u in system.users if u.failed_attempts >= 5]
                for idx, u in enumerate(flagged):
                    ry = cy + 55 + idx * 65
                    draw_rectangle_rounded(Rectangle(cx, ry, 885, 54), 0.15, 10, CARD_BG)
                    draw_rectangle_rounded_lines(Rectangle(cx, ry, 885, 54), 0.15, 10, MOJO_PURPLE)
                    draw_ui_text(ui_font, f"WARNING: {u.user_id} ({u.username}) - {u.role.name} has {u.failed_attempts} denied attempts!", cx + 22, ry + 16, 20, STAR_YELLOW)

            elif current_screen == Screen.REPORTS:
                if gui_button(Rectangle(cx, cy + 10, 295, 45), gui_icon_text(ICON_FILE_SAVE, " Export security_report.txt")):
                    report_msg = system.export_security_report()
                draw_ui_text(ui_font, report_msg, cx + 315, cy + 22, 19, BUTTERCUP_GREEN)

                draw_ui_text(ui_font, "Denied Requests per Role (1-D Array Visualization)", cx, cy + 80, 20, TEXT_LIGHT)
                bar_colors = [BLOSSOM_PINK, BUBBLES_BLUE, BUTTERCUP_GREEN, MOJO_PURPLE]
                for r in Role:
                    bx = cx + 60 + r.value * 210
                    count = system.denied_per_role[r.value]
                    bar_h = max(min(count * 18, 320), 6)
                    draw_rectangle_rounded(Rectangle(bx, cy + 450 - bar_h, 110, bar_h), 0.14, 10, bar_colors[r.value])
                    draw_ui_text(ui_font, str(count), bx + 42, cy + 418 - bar_h, 22, TEXT_LIGHT)
                    draw_ui_text(ui_font, r.name, bx + 10, cy + 465, 19, TEXT_LIGHT)

            elif current_screen == Screen.ABOUT:
                draw_ui_text(ui_font, "Vaultify - Access Control & Permission Management", cx, cy + 15, 24, BLOSSOM_PINK)
                draw_ui_text(ui_font, "Built with Python & raylib/raygui.", cx, cy + 55, 19, TEXT_MUTED)
                legend = [
                    (Role.ADMIN, "Bubbles / Blossom (Admin) - Full system access"),
                    (Role.MANAGER, "Blossom / Bubbles (Manager) - View users, matrix, history, search & sort"),
                    (Role.EMPLOYEE, "Buttercup (Employee) - Dashboard & Access Check"),
                    (Role.GUEST, "Mojo Jojo (Guest) - Limited access & flagged behavior demo"),
                ]
                for idx, (r, desc) in enumerate(legend):
                    ly = cy + 145 + idx * 100
                    draw_sprite_key(sprites, role_to_sprite_key(r), cx + 48, ly, 36)
                    draw_ui_text(ui_font, desc, cx + 115, ly - 10, 20, TEXT_LIGHT)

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

        draw_star(mpos.x, mpos.y, 13.5, anim_t * 140.0, STAR_YELLOW, outline=True)

        end_drawing()

    show_cursor()
    for tex in sprites.values():
        unload_texture(tex)
    if ui_font.texture.id > 0:
        unload_font(ui_font)
    close_window()

if __name__ == "__main__":
    main()