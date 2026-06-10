"""
Генератор аватарок: базовый + cyberpunk + pixel-art + RPG guild icon + магические символы + минимализм.
"""
from PIL import Image, ImageDraw, ImageFont
import random
import math
import os


def get_font(size=60):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _rand_color(seed=None):
    rng = random.Random(seed)
    return (rng.randint(30, 230), rng.randint(30, 230), rng.randint(30, 230))


SIZE = 256


# ──────────────────────────────────────────────
# 1. Базовый аватар
# ──────────────────────────────────────────────
def make_basic_avatar(initials: str, out_path="avatar_basic.png"):
    seed = sum(ord(c) for c in initials)
    bg = _rand_color(seed)
    img = Image.new("RGB", (SIZE, SIZE), bg)
    draw = ImageDraw.Draw(img)

    # Геометрическая фигура — круг
    cx, cy, r = SIZE // 2, SIZE // 2, SIZE // 2 - 10
    circle_color = tuple(min(255, c + 50) for c in bg)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=circle_color)

    # Инициалы
    font = get_font(size=90 if len(initials) == 1 else 70)
    bbox = draw.textbbox((0, 0), initials.upper(), font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((SIZE - tw) // 2, (SIZE - th) // 2), initials.upper(),
              font=font, fill="white")

    img.save(out_path)
    print(f"[basic avatar] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 2. Cyberpunk аватар
# ──────────────────────────────────────────────
def make_cyberpunk_avatar(initials: str, out_path="avatar_cyberpunk.png"):
    img = Image.new("RGB", (SIZE, SIZE), (5, 5, 20))
    draw = ImageDraw.Draw(img)

    # Фоновые линии
    for y in range(0, SIZE, 6):
        draw.line([(0, y), (SIZE, y)], fill=(0, 30, 60))

    # Скошенная форма
    pts = [(20, 60), (SIZE - 20, 20), (SIZE - 10, SIZE - 30), (10, SIZE - 10)]
    draw.polygon(pts, fill=(10, 10, 40), outline=(0, 255, 200))

    # Неоновые декоры
    for _ in range(8):
        x = random.randint(0, SIZE)
        draw.line([(x, 0), (x + random.randint(-30, 30), SIZE)],
                  fill=(random.choice([(0, 255, 200), (255, 0, 200)])), width=1)

    # Угловые уголки
    corner = 18
    for cx, cy, ex, ey in [(0,0,corner,0),(0,0,0,corner),
                            (SIZE,0,SIZE-corner,0),(SIZE,0,SIZE,corner),
                            (0,SIZE,corner,SIZE),(0,SIZE,0,SIZE-corner),
                            (SIZE,SIZE,SIZE-corner,SIZE),(SIZE,SIZE,SIZE,SIZE-corner)]:
        draw.line([(cx, cy), (ex, ey)], fill=(0, 255, 200), width=3)

    font = get_font(size=80 if len(initials) == 1 else 60)
    bbox = draw.textbbox((0, 0), initials.upper(), font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    # Тень
    draw.text(((SIZE - tw) // 2 + 3, (SIZE - th) // 2 + 3),
              initials.upper(), font=font, fill=(255, 0, 200))
    draw.text(((SIZE - tw) // 2, (SIZE - th) // 2),
              initials.upper(), font=font, fill=(0, 255, 200))

    img.save(out_path)
    print(f"[cyberpunk avatar] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 3. Pixel-art аватар
# ──────────────────────────────────────────────
PIXEL_FACE = [
    "  XXXXX  ",
    " XXXXXXX ",
    "XXXXXXXXX",
    "XX X X XX",
    "XXXXXXXXX",
    "XX XXX XX",
    " XXXXXXX ",
    "  XXXXX  ",
]

def make_pixel_avatar(initials: str, out_path="avatar_pixel.png"):
    seed = sum(ord(c) for c in initials)
    rng = random.Random(seed)
    bg = (rng.randint(20, 80), rng.randint(20, 80), rng.randint(20, 80))
    fg = (rng.randint(150, 255), rng.randint(150, 255), rng.randint(150, 255))

    BLOCK = SIZE // max(len(PIXEL_FACE), len(PIXEL_FACE[0]))
    img = Image.new("RGB", (SIZE, SIZE), bg)
    draw = ImageDraw.Draw(img)

    off_x = (SIZE - len(PIXEL_FACE[0]) * BLOCK) // 2
    off_y = (SIZE - len(PIXEL_FACE) * BLOCK) // 2

    for row_i, row in enumerate(PIXEL_FACE):
        for col_i, ch in enumerate(row):
            color = fg if ch == "X" else bg
            px = off_x + col_i * BLOCK
            py = off_y + row_i * BLOCK
            draw.rectangle([px, py, px + BLOCK - 1, py + BLOCK - 1], fill=color)

    # Наложить инициалы маленько
    font = get_font(size=22)
    bbox = draw.textbbox((0, 0), initials.upper(), font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((SIZE - tw) // 2, SIZE - 30), initials.upper(),
              font=font, fill=(255, 255, 100))

    img.save(out_path)
    print(f"[pixel avatar] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 4. RPG Guild Icon
# ──────────────────────────────────────────────
def make_rpg_avatar(initials: str, out_path="avatar_rpg.png"):
    img = Image.new("RGB", (SIZE, SIZE), (15, 10, 5))
    draw = ImageDraw.Draw(img)

    # Щит
    shield = [
        (SIZE // 2, 20),
        (SIZE - 20, 60),
        (SIZE - 20, SIZE * 2 // 3),
        (SIZE // 2, SIZE - 20),
        (20, SIZE * 2 // 3),
        (20, 60),
    ]
    draw.polygon(shield, fill=(80, 50, 20), outline=(200, 160, 60))
    draw.polygon(shield, outline=(240, 200, 80))

    # Крест на щите
    cx = SIZE // 2
    bar_color = (200, 160, 60)
    draw.rectangle([cx - 6, 50, cx + 6, SIZE - 40], fill=bar_color)
    draw.rectangle([35, SIZE // 2 - 6, SIZE - 35, SIZE // 2 + 6], fill=bar_color)

    # Инициалы
    font = get_font(size=58 if len(initials) == 1 else 44)
    bbox = draw.textbbox((0, 0), initials.upper(), font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((SIZE - tw) // 2 + 2, (SIZE - th) // 2 + 2),
              initials.upper(), font=font, fill=(40, 25, 5))
    draw.text(((SIZE - tw) // 2, (SIZE - th) // 2),
              initials.upper(), font=font, fill=(255, 240, 160))

    img.save(out_path)
    print(f"[RPG avatar] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 5. Магические символы
# ──────────────────────────────────────────────
def make_magic_avatar(initials: str, out_path="avatar_magic.png"):
    img = Image.new("RGB", (SIZE, SIZE), (10, 5, 30))
    draw = ImageDraw.Draw(img)

    cx, cy = SIZE // 2, SIZE // 2

    # Магический круг
    for r, col in [(110, (80, 40, 160)), (100, (120, 60, 200)), (90, (60, 20, 120))]:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=2)

    # Пентаграмма
    n = 5
    outer_r = 85
    inner_r = 35
    pts = []
    for i in range(n * 2):
        angle = math.pi / 2 + i * 2 * math.pi / (n * 2)
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((cx + r * math.cos(angle), cy - r * math.sin(angle)))
    for i in range(len(pts)):
        draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=(180, 100, 255), width=2)

    # Руны по кругу
    runes = "ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ"
    rune_r = 118
    for i in range(24):
        angle = i * 2 * math.pi / 24 - math.pi / 2
        rx = int(cx + rune_r * math.cos(angle))
        ry = int(cy + rune_r * math.sin(angle))
        rf = get_font(size=12)
        draw.text((rx - 5, ry - 6), runes[i % len(runes)], font=rf,
                  fill=(140, 80, 220))

    font = get_font(size=70 if len(initials) == 1 else 54)
    bbox = draw.textbbox((0, 0), initials.upper(), font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((SIZE - tw) // 2, (SIZE - th) // 2), initials.upper(),
              font=font, fill=(220, 180, 255))

    img.save(out_path)
    print(f"[magic avatar] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 6. Минимализм
# ──────────────────────────────────────────────
def make_minimal_avatar(initials: str, out_path="avatar_minimal.png"):
    seed = sum(ord(c) for c in initials)
    rng = random.Random(seed)
    palettes = [
        [(245, 245, 240), (30, 30, 30)],
        [(255, 248, 230), (180, 80, 40)],
        [(230, 240, 255), (40, 60, 120)],
        [(255, 240, 245), (140, 40, 80)],
    ]
    bg, fg = rng.choice(palettes)
    img = Image.new("RGB", (SIZE, SIZE), bg)
    draw = ImageDraw.Draw(img)

    # Тонкая рамка
    draw.rectangle([12, 12, SIZE - 13, SIZE - 13], outline=fg, width=1)

    # Акцент — горизонтальная линия
    draw.line([(30, SIZE // 3), (SIZE - 30, SIZE // 3)], fill=fg, width=2)

    font = get_font(size=96 if len(initials) == 1 else 72)
    bbox = draw.textbbox((0, 0), initials.upper(), font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((SIZE - tw) // 2, (SIZE - th) // 2 + 10), initials.upper(),
              font=font, fill=fg)

    img.save(out_path)
    print(f"[minimal avatar] → {out_path}")
    return img


# ──────────────────────────────────────────────
# Точка входа
# ──────────────────────────────────────────────
if __name__ == "__main__":
    OUT = os.path.join(os.path.dirname(__file__), "..", "gallery", "images")
    os.makedirs(OUT, exist_ok=True)

    names = [("АП", "АП"), ("JD", "JD"), ("МС", "МС")]
    for initials, label in names:
        make_basic_avatar(initials, f"{OUT}/avatar_basic_{label}.png")
        make_cyberpunk_avatar(initials, f"{OUT}/avatar_cyberpunk_{label}.png")
        make_pixel_avatar(initials, f"{OUT}/avatar_pixel_{label}.png")
        make_rpg_avatar(initials, f"{OUT}/avatar_rpg_{label}.png")
        make_magic_avatar(initials, f"{OUT}/avatar_magic_{label}.png")
        make_minimal_avatar(initials, f"{OUT}/avatar_minimal_{label}.png")

    print("Все аватарки сгенерированы!")
