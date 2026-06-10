"""
Процедурные текстуры без готовых изображений:
  1. Шахматная доска
  2. Градиент
  3. Клетчатая сетка
  4. Звёздное небо
  5. Киберпанк-сетка
  6. Procedural dungeon map
"""
from PIL import Image, ImageDraw
import random
import math
import os

W, H = 512, 512


# ──────────────────────────────────────────────
# 1. Шахматная доска
# ──────────────────────────────────────────────
def make_checkerboard(cell=64, out_path="checkerboard.png"):
    img = Image.new("RGB", (W, H))
    pixels = img.load()
    for x in range(W):
        for y in range(H):
            if (x // cell + y // cell) % 2 == 0:
                pixels[x, y] = (240, 217, 181)   # светлая клетка
            else:
                pixels[x, y] = (181, 136, 99)    # тёмная клетка
    img.save(out_path)
    print(f"[checkerboard] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 2. Градиент (многоцветный)
# ──────────────────────────────────────────────
def make_gradient(out_path="gradient.png"):
    img = Image.new("RGB", (W, H))
    pixels = img.load()
    for x in range(W):
        for y in range(H):
            tx = x / W
            ty = y / H
            # Интерполяция 4-х углов
            r = int((1 - tx) * (1 - ty) * 255 + tx * (1 - ty) * 0
                    + (1 - tx) * ty * 0   + tx * ty * 200)
            g = int((1 - tx) * (1 - ty) * 0   + tx * (1 - ty) * 255
                    + (1 - tx) * ty * 100 + tx * ty * 0)
            b = int((1 - tx) * (1 - ty) * 100 + tx * (1 - ty) * 50
                    + (1 - tx) * ty * 255 + tx * ty * 255)
            pixels[x, y] = (r, g, b)
    img.save(out_path)
    print(f"[gradient] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 3. Клетчатая сетка
# ──────────────────────────────────────────────
def make_grid(cell=32, line_w=2, out_path="grid.png"):
    img = Image.new("RGB", (W, H), (20, 20, 40))
    pixels = img.load()
    for x in range(W):
        for y in range(H):
            on_h = (y % cell) < line_w
            on_v = (x % cell) < line_w
            if on_h or on_v:
                pixels[x, y] = (60, 100, 180)
    img.save(out_path)
    print(f"[grid] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 4. Звёздное небо
# ──────────────────────────────────────────────
def make_starfield(n_stars=400, out_path="starfield.png"):
    img = Image.new("RGB", (W, H), (5, 5, 20))
    draw = ImageDraw.Draw(img)
    random.seed(42)
    for _ in range(n_stars):
        sx = random.randint(0, W - 1)
        sy = random.randint(0, H - 1)
        size = random.choices([0, 1, 2], weights=[70, 25, 5])[0]
        brightness = random.randint(160, 255)
        color = (brightness, brightness, random.randint(brightness - 30, brightness))
        if size == 0:
            draw.point((sx, sy), fill=color)
        elif size == 1:
            draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=color)
        else:
            # Звезда с лучами
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=color)
            for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4)]:
                draw.point((sx + dx, sy + dy), fill=color)
    # Туманность
    for _ in range(5):
        nx = random.randint(50, W - 50)
        ny = random.randint(50, H - 50)
        nr = random.randint(20, 60)
        nc = (random.randint(10, 60), random.randint(10, 80), random.randint(60, 120))
        for r in range(nr, 0, -1):
            alpha_factor = (1 - r / nr) * 0.15
            overlay_color = tuple(int(c * alpha_factor) for c in nc)
            draw.ellipse([nx - r, ny - r, nx + r, ny + r],
                         outline=overlay_color)
    img.save(out_path)
    print(f"[starfield] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 5. Киберпанк-сетка
# ──────────────────────────────────────────────
def make_cyberpunk_grid(out_path="cyberpunk_grid.png"):
    img = Image.new("RGB", (W, H), (0, 0, 15))
    pixels = img.load()

    # Перспективная сетка (горизонт по центру)
    draw = ImageDraw.Draw(img)
    horizon_y = H // 2
    vp_x = W // 2  # точка схода

    # Горизонтальные линии (снизу к горизонту)
    n_horiz = 20
    for i in range(n_horiz):
        t = i / n_horiz
        y = int(horizon_y + (H - horizon_y) * (t ** 1.5))
        intensity = int(40 + 180 * t)
        draw.line([(0, y), (W, y)], fill=(0, intensity // 3, intensity), width=1)

    # Вертикальные (уходящие к горизонту)
    n_vert = 24
    for i in range(n_vert + 1):
        t = i / n_vert
        bx = int(t * W)
        draw.line([(vp_x, horizon_y), (bx, H)], fill=(0, 60, 160), width=1)

    # Неоновые акценты
    for _ in range(5):
        lx = random.randint(0, W)
        draw.line([(vp_x, horizon_y), (lx, H)],
                  fill=(random.choice([(255, 0, 200), (0, 255, 200), (200, 0, 255)])),
                  width=2)

    # Горящий горизонт
    for y in range(horizon_y - 4, horizon_y + 4):
        alpha = 1 - abs(y - horizon_y) / 4
        c = int(255 * alpha)
        draw.line([(0, y), (W, y)], fill=(c, int(c * 0.3), int(c * 0.8)))

    img.save(out_path)
    print(f"[cyberpunk grid] → {out_path}")
    return img


# ──────────────────────────────────────────────
# 6. Procedural Dungeon Map
# ──────────────────────────────────────────────
WALL = (40, 30, 20)
FLOOR = (200, 180, 140)
CORRIDOR = (170, 150, 110)
DOOR = (180, 100, 40)
ENTRY = (80, 200, 80)
EXIT = (200, 80, 80)

GRID_W, GRID_H = 64, 64
CELL = W // GRID_W   # 8px per cell


def _carve_room(grid, x, y, rw, rh):
    for ry in range(y, y + rh):
        for rx in range(x, x + rw):
            if 0 <= rx < GRID_W and 0 <= ry < GRID_H:
                grid[ry][rx] = "."


def _carve_corridor(grid, x1, y1, x2, y2):
    cx, cy = x1, y1
    while cx != x2:
        grid[cy][cx] = ","
        cx += 1 if cx < x2 else -1
    while cy != y2:
        grid[cy][cx] = ","
        cy += 1 if cy < y2 else -1


def make_dungeon(n_rooms=14, out_path="dungeon.png"):
    random.seed(7)
    grid = [["#"] * GRID_W for _ in range(GRID_H)]
    rooms = []

    for _ in range(n_rooms * 4):
        rw = random.randint(5, 12)
        rh = random.randint(4, 9)
        rx = random.randint(1, GRID_W - rw - 1)
        ry = random.randint(1, GRID_H - rh - 1)
        # Проверка пересечений
        ok = True
        for (ex, ey, ew, eh) in rooms:
            if (rx < ex + ew + 1 and rx + rw + 1 > ex and
                    ry < ey + eh + 1 and ry + rh + 1 > ey):
                ok = False
                break
        if ok:
            _carve_room(grid, rx, ry, rw, rh)
            rooms.append((rx, ry, rw, rh))
            if len(rooms) == n_rooms:
                break

    # Соединяем комнаты коридорами
    for i in range(1, len(rooms)):
        x1 = rooms[i - 1][0] + rooms[i - 1][2] // 2
        y1 = rooms[i - 1][1] + rooms[i - 1][3] // 2
        x2 = rooms[i][0] + rooms[i][2] // 2
        y2 = rooms[i][1] + rooms[i][3] // 2
        _carve_corridor(grid, x1, y1, x2, y2)

    # Двери между комнатой и коридором
    doors = []
    for (rx, ry, rw, rh) in rooms:
        for edge_x in range(rx, rx + rw):
            for edge_y in [ry - 1, ry + rh]:
                if 0 <= edge_y < GRID_H and grid[edge_y][edge_x] == ",":
                    if random.random() < 0.4:
                        grid[edge_y][edge_x] = "D"
                        doors.append((edge_x, edge_y))

    # Вход и выход
    cx0 = rooms[0][0] + rooms[0][2] // 2
    cy0 = rooms[0][1] + rooms[0][3] // 2
    grid[cy0][cx0] = "S"
    cx1 = rooms[-1][0] + rooms[-1][2] // 2
    cy1 = rooms[-1][1] + rooms[-1][3] // 2
    grid[cy1][cx1] = "E"

    # Отрисовка
    img = Image.new("RGB", (W, H), WALL)
    draw = ImageDraw.Draw(img)
    color_map = {
        "#": WALL, ".": FLOOR, ",": CORRIDOR,
        "D": DOOR,  "S": ENTRY, "E": EXIT,
    }
    for gy in range(GRID_H):
        for gx in range(GRID_W):
            c = color_map.get(grid[gy][gx], WALL)
            px, py = gx * CELL, gy * CELL
            draw.rectangle([px, py, px + CELL - 1, py + CELL - 1], fill=c)

    # Лёгкие тени у стен
    for gy in range(GRID_H):
        for gx in range(GRID_W):
            if grid[gy][gx] in (".", ","):
                if gx > 0 and grid[gy][gx - 1] == "#":
                    px, py = gx * CELL, gy * CELL
                    draw.rectangle([px, py, px + 1, py + CELL - 1],
                                   fill=(120, 100, 70))

    img.save(out_path)
    print(f"[dungeon map] → {out_path}")
    return img


# ──────────────────────────────────────────────
# Точка входа
# ──────────────────────────────────────────────
if __name__ == "__main__":
    OUT = os.path.join(os.path.dirname(__file__), "..", "gallery", "images")
    os.makedirs(OUT, exist_ok=True)

    make_checkerboard(out_path=f"{OUT}/tex_checkerboard.png")
    make_gradient(out_path=f"{OUT}/tex_gradient.png")
    make_grid(out_path=f"{OUT}/tex_grid.png")
    make_starfield(out_path=f"{OUT}/tex_starfield.png")
    make_cyberpunk_grid(out_path=f"{OUT}/tex_cyberpunk.png")
    make_dungeon(out_path=f"{OUT}/tex_dungeon.png")
    print("Все текстуры сгенерированы!")
