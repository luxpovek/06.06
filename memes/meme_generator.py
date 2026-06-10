"""
Мем-генератор с поддержкой: deep fried, случайных фраз, демотиваторов, ретро-стиля.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import random
import os

# ──────────────────────────────────────────────
# Вспомогательные функции
# ──────────────────────────────────────────────

def get_font(size=40, bold=False):
    """Пытается загрузить системный шрифт, иначе использует дефолтный."""
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_impact_text(draw, text, x, y, font, fill="white", stroke="black", stroke_w=3):
    """Рисует текст с обводкой (стиль интернет-мемов)."""
    for dx in range(-stroke_w, stroke_w + 1):
        for dy in range(-stroke_w, stroke_w + 1):
            if dx != 0 or dy != 0:
                draw.text((x + dx, y + dy), text, font=font, fill=stroke)
    draw.text((x, y), text, font=font, fill=fill)


def center_text(draw, text, img_width, y, font, **kwargs):
    """Текст с выравниванием по центру."""
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    x = (img_width - tw) // 2
    draw_impact_text(draw, text, x, y, font, **kwargs)


# ──────────────────────────────────────────────
# 1. Классический мем
# ──────────────────────────────────────────────

def make_classic_meme(base_img: Image.Image, top: str, bottom: str,
                      out_path="output_classic.png"):
    img = base_img.copy().convert("RGB")
    draw = ImageDraw.Draw(img)
    font = get_font(size=max(30, img.width // 14))
    margin = 10

    center_text(draw, top.upper(), img.width, margin, font)
    bbox = draw.textbbox((0, 0), bottom.upper(), font=font)
    bh = bbox[3] - bbox[1]
    center_text(draw, bottom.upper(), img.width, img.height - bh - margin, font)

    img.save(out_path)
    print(f"[classic meme] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 2. Deep Fried мем
# ──────────────────────────────────────────────

def make_deep_fried(base_img: Image.Image, top: str, bottom: str,
                    out_path="output_deepfried.png"):
    img = base_img.copy().convert("RGB")

    # Усиливаем насыщенность и резкость
    img = ImageEnhance.Color(img).enhance(3.0)
    img = ImageEnhance.Contrast(img).enhance(2.5)
    img = ImageEnhance.Sharpness(img).enhance(10.0)

    # Добавляем шум
    import struct
    pixels = img.load()
    for _ in range(img.width * img.height // 8):
        rx = random.randint(0, img.width - 1)
        ry = random.randint(0, img.height - 1)
        r, g, b = pixels[rx, ry]
        noise = random.randint(-80, 80)
        pixels[rx, ry] = (
            min(255, max(0, r + noise)),
            min(255, max(0, g + noise // 2)),
            0,
        )

    draw = ImageDraw.Draw(img)
    font = get_font(size=max(28, img.width // 15))
    margin = 10
    center_text(draw, top.upper(), img.width, margin, font,
                fill="yellow", stroke="red", stroke_w=4)
    bbox = draw.textbbox((0, 0), bottom.upper(), font=font)
    bh = bbox[3] - bbox[1]
    center_text(draw, bottom.upper(), img.width, img.height - bh - margin, font,
                fill="yellow", stroke="red", stroke_w=4)

    img.save(out_path)
    print(f"[deep fried] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 3. Случайные шаблоны фраз
# ──────────────────────────────────────────────

RANDOM_PHRASES = [
    ("КОГДА НАКОНЕЦ", "СДАЛ ПРАКТИКУ"),
    ("ME TRYING TO", "UNDERSTAND THE TASK"),
    ("ОЖИДАНИЕ", "РЕАЛЬНОСТЬ"),
    ("ПИТОН:", "МОЙ КОД:"),
    ("PIL ГОВОРИТ:", "ПИКСЕЛИ НЕСОГЛАСНЫ"),
    ("404:", "МОТИВАЦИЯ NOT FOUND"),
]

def make_random_phrase_meme(base_img: Image.Image, out_path="output_random.png"):
    top, bottom = random.choice(RANDOM_PHRASES)
    return make_classic_meme(base_img, top, bottom, out_path)


# ──────────────────────────────────────────────
# 4. Демотиватор
# ──────────────────────────────────────────────

def make_demotivator(base_img: Image.Image, title: str, subtitle: str,
                     out_path="output_demotivator.png"):
    inner = base_img.copy().convert("RGB")
    border = 6
    gap = 14
    bottom_h = 120

    # Внутренний белый бордер
    iw, ih = inner.size
    canvas_w = iw + (border + gap) * 2
    canvas_h = ih + (border + gap) * 2 + bottom_h

    canvas = Image.new("RGB", (canvas_w, canvas_h), "black")

    # Белая рамка
    white_rect = Image.new("RGB", (iw + border * 2, ih + border * 2), "white")
    canvas.paste(white_rect, (gap, gap))
    canvas.paste(inner, (gap + border, gap + border))

    draw = ImageDraw.Draw(canvas)
    font_title = get_font(size=36)
    font_sub = get_font(size=20)

    ty = ih + (gap + border) * 2 + 10
    bbox = draw.textbbox((0, 0), title.upper(), font=font_title)
    tw = bbox[2] - bbox[0]
    draw.text(((canvas_w - tw) // 2, ty), title.upper(),
              font=font_title, fill="white")

    sy = ty + (bbox[3] - bbox[1]) + 8
    bbox2 = draw.textbbox((0, 0), subtitle, font=font_sub)
    sw = bbox2[2] - bbox2[0]
    draw.text(((canvas_w - sw) // 2, sy), subtitle,
              font=font_sub, fill=(180, 180, 180))

    canvas.save(out_path)
    print(f"[demotivator] → {out_path}")
    return canvas


# ──────────────────────────────────────────────
# 5. Ретро-стиль форумов (3D текст + рамка)
# ──────────────────────────────────────────────

def make_retro_forum(text: str, out_path="output_retro.png"):
    W, H = 480, 160
    img = Image.new("RGB", (W, H), (0, 0, 128))   # темно-синий фон

    # Кричащий градиент полосы
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        r = int(0 * (1 - t) + 64 * t)
        g = int(0 * (1 - t) + 0 * t)
        b = int(128 * (1 - t) + 200 * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    # 3D-тень текста
    font = get_font(size=56)
    shadow_offset = 4
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx, ty = (W - tw) // 2, (H - th) // 2

    draw.text((tx + shadow_offset, ty + shadow_offset), text,
              font=font, fill=(20, 20, 20))
    # Жёлтый текст
    for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
        draw.text((tx + dx, ty + dy), text, font=font, fill=(80, 40, 0))
    draw.text((tx, ty), text, font=font, fill=(255, 220, 0))

    # Рамка
    draw.rectangle([2, 2, W - 3, H - 3], outline=(255, 200, 0), width=3)
    draw.rectangle([6, 6, W - 7, H - 7], outline=(180, 140, 0), width=1)

    img.save(out_path)
    print(f"[retro forum] → {out_path}")
    return img


# ──────────────────────────────────────────────
# Точка входа — генерация примеров
# ──────────────────────────────────────────────

if __name__ == "__main__":
    OUT = os.path.join(os.path.dirname(__file__), "..", "gallery", "images")
    os.makedirs(OUT, exist_ok=True)

    # Базовое изображение (генерируем сами — без внешних файлов)
    base = Image.new("RGB", (600, 400))
    pixels = base.load()
    for x in range(600):
        for y in range(400):
            pixels[x, y] = (
                int(255 * x / 600),
                int(255 * y / 400),
                150,
            )

    make_classic_meme(base, "КОГДА ОТКРЫЛ ЗАДАНИЕ", "И УВИДЕЛ PIL",
                      f"{OUT}/meme_classic.png")
    make_deep_fried(base, "ЗАЧЕМ СПАТЬ", "КОГДА ЕСТЬ ДЕДЛАЙН",
                    f"{OUT}/meme_deepfried.png")
    make_random_phrase_meme(base, f"{OUT}/meme_random.png")
    make_demotivator(base, "ПРОГРАММИРОВАНИЕ", "Это не баг, это фича",
                     f"{OUT}/meme_demotivator.png")
    make_retro_forum("ФОРУМ 2003", f"{OUT}/meme_retro.png")

    print("Все мемы сгенерированы!")
