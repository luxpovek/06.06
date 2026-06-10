"""
Цветовые фильтры реализованы ВРУЧНУЮ через попиксельный обход:
  - Оттенки серого
  - Инверсия
  - Сепия
Дополнительно: пикселизация, постеризация, хром.
"""
from PIL import Image
import os


# ──────────────────────────────────────────────
# Вспомогательная: базовое изображение для тестов
# ──────────────────────────────────────────────
def _make_test_image(w=400, h=300) -> Image.Image:
    """Генерирует красочное тестовое изображение без сторонних файлов."""
    img = Image.new("RGB", (w, h))
    pixels = img.load()
    import math
    for x in range(w):
        for y in range(h):
            r = int(128 + 127 * math.sin(x / 30))
            g = int(128 + 127 * math.sin(y / 20))
            b = int(128 + 127 * math.cos((x + y) / 40))
            pixels[x, y] = (r, g, b)
    return img


# ──────────────────────────────────────────────
# 1. Оттенки серого  (ПОПИКСЕЛЬНО)
# ──────────────────────────────────────────────
def apply_grayscale(img: Image.Image) -> Image.Image:
    """
    Формула: Y = 0.299·R + 0.587·G + 0.114·B
    Это взвешенное среднее отражает чувствительность человеческого глаза.
    """
    result = Image.new("RGB", img.size)
    src = img.convert("RGB").load()
    dst = result.load()
    width, height = img.size

    for x in range(width):
        for y in range(height):
            r, g, b = src[x, y]
            gray = int(0.299 * r + 0.587 * g + 0.114 * b)
            dst[x, y] = (gray, gray, gray)

    return result


# ──────────────────────────────────────────────
# 2. Инверсия  (ПОПИКСЕЛЬНО)
# ──────────────────────────────────────────────
def apply_invert(img: Image.Image) -> Image.Image:
    """
    Формула: R' = 255 - R,  G' = 255 - G,  B' = 255 - B
    """
    result = Image.new("RGB", img.size)
    src = img.convert("RGB").load()
    dst = result.load()
    width, height = img.size

    for x in range(width):
        for y in range(height):
            r, g, b = src[x, y]
            dst[x, y] = (255 - r, 255 - g, 255 - b)

    return result


# ──────────────────────────────────────────────
# 3. Сепия  (ПОПИКСЕЛЬНО)
# ──────────────────────────────────────────────
def apply_sepia(img: Image.Image) -> Image.Image:
    """
    Классическая матрица сепии.
    Сначала взвешивается яркость, затем применяются коэффициенты
    «тёплого» коричневого тона, имитирующего старые фотографии.

    Почему именно эти числа?
    Строка R: (0.393, 0.769, 0.189) суммирует ≈ 1.35 —
      усиливает красный канал, создавая «рыжеватый» тон.
    Строка G: (0.349, 0.686, 0.168) суммирует ≈ 1.2 —
      умеренный зелёный вклад.
    Строка B: (0.272, 0.534, 0.131) суммирует ≈ 0.94 —
      синий подавлен, что и создаёт тёплый коричневый цвет.
    Значения ограничиваются до 255, чтобы не выйти за пределы байта.
    """
    result = Image.new("RGB", img.size)
    src = img.convert("RGB").load()
    dst = result.load()
    width, height = img.size

    for x in range(width):
        for y in range(height):
            r, g, b = src[x, y]
            nr = min(255, int(r * 0.393 + g * 0.769 + b * 0.189))
            ng = min(255, int(r * 0.349 + g * 0.686 + b * 0.168))
            nb = min(255, int(r * 0.272 + g * 0.534 + b * 0.131))
            dst[x, y] = (nr, ng, nb)

    return result


# ──────────────────────────────────────────────
# 4. Пикселизация  (ПОПИКСЕЛЬНО)
# ──────────────────────────────────────────────
def apply_pixelate(img: Image.Image, block=12) -> Image.Image:
    """Заменяет блоки block×block средним цветом блока."""
    result = Image.new("RGB", img.size)
    src = img.convert("RGB").load()
    dst = result.load()
    width, height = img.size

    for bx in range(0, width, block):
        for by in range(0, height, block):
            # Среднее по блоку
            rs = gs = bs = cnt = 0
            for x in range(bx, min(bx + block, width)):
                for y in range(by, min(by + block, height)):
                    r, g, b = src[x, y]
                    rs += r; gs += g; bs += b; cnt += 1
            avg = (rs // cnt, gs // cnt, bs // cnt)
            for x in range(bx, min(bx + block, width)):
                for y in range(by, min(by + block, height)):
                    dst[x, y] = avg

    return result


# ──────────────────────────────────────────────
# 5. Постеризация  (ПОПИКСЕЛЬНО)
# ──────────────────────────────────────────────
def apply_posterize(img: Image.Image, levels=4) -> Image.Image:
    """
    Квантует каждый канал до `levels` уровней.
    Формула: new_val = round(val / step) * step,  где step = 255 / (levels - 1)
    """
    result = Image.new("RGB", img.size)
    src = img.convert("RGB").load()
    dst = result.load()
    width, height = img.size
    step = 255 / (levels - 1)

    for x in range(width):
        for y in range(height):
            r, g, b = src[x, y]
            nr = min(255, int(round(r / step) * step))
            ng = min(255, int(round(g / step) * step))
            nb = min(255, int(round(b / step) * step))
            dst[x, y] = (nr, ng, nb)

    return result


# ──────────────────────────────────────────────
# 6. Хром-эффект  (ПОПИКСЕЛЬНО)
# ──────────────────────────────────────────────
def apply_chrome(img: Image.Image) -> Image.Image:
    """
    Усиливает яркие области (>128) и подавляет тёмные.
    Добавляет холодный голубоватый оттенок.
    """
    result = Image.new("RGB", img.size)
    src = img.convert("RGB").load()
    dst = result.load()
    width, height = img.size

    for x in range(width):
        for y in range(height):
            r, g, b = src[x, y]
            brightness = (r + g + b) // 3
            if brightness > 128:
                factor = 1.0 + (brightness - 128) / 255
            else:
                factor = brightness / 128
            nr = min(255, int(r * factor * 0.85))
            ng = min(255, int(g * factor * 0.92))
            nb = min(255, int(b * factor * 1.15))
            dst[x, y] = (nr, ng, nb)

    return result


# ──────────────────────────────────────────────
# Точка входа
# ──────────────────────────────────────────────
if __name__ == "__main__":
    OUT = os.path.join(os.path.dirname(__file__), "..", "gallery", "images")
    os.makedirs(OUT, exist_ok=True)

    src = _make_test_image(400, 300)
    src.save(f"{OUT}/filter_original.png")

    filters = [
        ("grayscale",  apply_grayscale),
        ("invert",     apply_invert),
        ("sepia",      apply_sepia),
        ("pixelate",   apply_pixelate),
        ("posterize",  apply_posterize),
        ("chrome",     apply_chrome),
    ]

    for name, fn in filters:
        result = fn(src)
        result.save(f"{OUT}/filter_{name}.png")
        print(f"[filter {name}] → {OUT}/filter_{name}.png")

    print("Все фильтры применены!")
