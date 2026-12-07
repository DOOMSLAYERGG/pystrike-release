"""Графика карты: полы, стены, тени и укрытия. Всё рисуется по пикселям, без растягивания."""
import random

TILE = 32

FLOORS = {
    "sand": (178, 152, 108),
    "stone": (142, 138, 128),
    "wood": (146, 104, 66),
    "concrete": (120, 122, 126),
    "tile": (150, 112, 92),
}
MATERIAL = {
    "База T": "sand", "База CT": "stone", "Точка A": "stone", "Точка B": "tile",
    "Мид": "sand", "Дворец": "wood", "Подвал": "concrete", "Тоннель": "concrete",
    "Склад": "wood", "Кухня": "tile", "Лавка": "wood", "Балкон": "wood",
    "Сток": "concrete", "Киоск": "tile", "Окна": "wood", "Комната": "tile",
    "Галерея": "sand", "Арка": "stone", "Связка A": "stone", "Связка B": "concrete",
    "Окно CT": "stone", "Джунгли": "stone",
}
WALL, WALL_LIGHT, WALL_DARK, ROOF = (92, 78, 62), (128, 112, 90), (52, 44, 36), (44, 40, 38)


def shade(color, k):
    return tuple(max(0, min(255, int(c * k))) for c in color)


def floor_tile(paint, material, x, y, rnd):
    base = shade(FLOORS[material], rnd.uniform(.96, 1.04))
    paint.rect(base, x, y, TILE, TILE)
    if material == "sand":
        for _ in range(9):
            paint.rect(shade(base, rnd.choice((.84, .9, 1.12))), x + rnd.randrange(30), y + rnd.randrange(30),
                       rnd.choice((1, 2, 2)), rnd.choice((1, 2)))
        if rnd.random() < .08:
            paint.circle(shade(base, .72), x + rnd.randrange(6, 26), y + rnd.randrange(6, 26), 3)
    elif material in ("stone", "tile"):
        step = 32 if material == "stone" else 16
        for ox in range(0, TILE, step):
            for oy in range(0, TILE, step):
                if material == "tile":
                    paint.rect(shade(base, 1.07 if (ox + oy) % 32 else .93), x + ox, y + oy, 16, 16)
                paint.rect(shade(base, .74), x + ox, y + oy, step, 1)
                paint.rect(shade(base, .74), x + ox, y + oy, 1, step)
                paint.rect(shade(base, 1.14), x + ox + 1, y + oy + 1, step - 2, 1)
        if rnd.random() < .12:
            cx, cy = x + rnd.randrange(6, 20), y + rnd.randrange(6, 20)
            paint.line(shade(base, .66), (cx, cy), (cx + 6, cy + 4), 1)
            paint.line(shade(base, .66), (cx + 6, cy + 4), (cx + 8, cy + 11), 1)
    elif material == "wood":
        for row in range(4):
            top = y + row * 8
            paint.rect(shade(base, rnd.uniform(.9, 1.08)), x, top, TILE, 8)
            paint.rect(shade(base, .66), x, top, TILE, 1)
            joint = x + (row * 13 + (x // TILE) * 7) % TILE
            paint.rect(shade(base, .66), joint, top, 1, 8)
            paint.rect(shade(base, .55), min(joint + 3, x + 30), top + 3, 2, 2)
    else:
        for _ in range(5):
            paint.rect(shade(base, rnd.choice((.88, 1.1))), x + rnd.randrange(30), y + rnd.randrange(30), 2, 2)
        if (x // TILE) % 3 == 0:
            paint.rect(shade(base, .72), x, y, 1, TILE)
        if (y // TILE) % 3 == 0:
            paint.rect(shade(base, .72), x, y, TILE, 1)


def wall_tile(paint, grid, col, row, rnd):
    def open_at(c, r):
        return 0 <= r < len(grid) and 0 <= c < len(grid[0]) and not grid[r][c]

    x, y = col * TILE, row * TILE
    near = any(open_at(col + dc, row + dr) for dc in (-1, 0, 1) for dr in (-1, 0, 1))
    if not near:
        paint.rect(ROOF, x, y, TILE, TILE)
        if rnd.random() < .06:
            paint.rect(shade(ROOF, 1.35), x + 8, y + 8, 14, 10)
            paint.rect(shade(ROOF, .6), x + 10, y + 10, 10, 6)
        return
    paint.rect(WALL, x, y, TILE, TILE)
    for line in range(4):
        top = y + line * 8
        paint.rect(WALL_DARK, x, top, TILE, 1)
        offset = 0 if (line + row) % 2 else 8
        for joint in range(offset, TILE, 16):
            paint.rect(WALL_DARK, x + joint, top, 1, 8)
    if open_at(col, row + 1):
        paint.rect(WALL_DARK, x, y + TILE - 5, TILE, 5)
    if open_at(col, row - 1):
        paint.rect(WALL_LIGHT, x, y, TILE, 4)
    if open_at(col - 1, row):
        paint.rect(WALL_LIGHT, x, y, 3, TILE)
    if open_at(col + 1, row):
        paint.rect(WALL_DARK, x + TILE - 3, y, 3, TILE)


def cover(paint, kind, x, y, w, h):
    """Укрытие по размерам в пикселях."""
    if kind == "crate":
        for ox in range(0, w, TILE):
            for oy in range(0, h, TILE):
                a, b = x + ox, y + oy
                paint.rect((52, 34, 20), a, b, TILE, TILE)
                paint.rect((176, 124, 68), a + 2, b + 2, 28, 28)
                paint.rect((142, 96, 50), a + 6, b + 6, 20, 20)
                paint.line((190, 140, 82), (a + 6, b + 25), (a + 25, b + 6), 4)
                paint.rect((205, 155, 95), a + 2, b + 2, 28, 2)
                for nx, ny in ((4, 4), (26, 4), (4, 26), (26, 26)):
                    paint.rect((60, 56, 52), a + nx, b + ny, 2, 2)
    elif kind == "container":
        paint.rect((26, 34, 40), x, y, w, h)
        paint.rect((62, 112, 120), x + 2, y + 2, w - 4, h - 4)
        long_side = w >= h
        for i in range(8, (w if long_side else h) - 6, 8):
            if long_side:
                paint.rect((42, 82, 90), x + i, y + 4, 3, h - 8)
                paint.rect((92, 146, 152), x + i + 3, y + 4, 1, h - 8)
            else:
                paint.rect((42, 82, 90), x + 4, y + i, w - 8, 3)
                paint.rect((92, 146, 152), x + 4, y + i + 3, w - 8, 1)
    elif kind == "sandbags":
        paint.rect((74, 64, 44), x, y, w, h)
        for row, oy in enumerate(range(1, h - 7, 11)):
            for ox in range(1 - (row % 2) * 10, w - 3, 21):
                a, bw = max(x + 1, x + ox), min(19, w - ox - 2)
                bw -= max(0, 1 - ox)
                if bw > 5:
                    paint.rect((164, 146, 100), a, y + oy, bw, 9)
                    paint.rect((192, 174, 126), a + 1, y + oy + 1, bw - 2, 2)
                    paint.rect((122, 106, 70), a + 1, y + oy + 7, bw - 2, 2)
    else:
        paint.rect((40, 36, 32), x, y, w, h)
        for ox in range(0, w, TILE):
            for oy in range(0, h, TILE):
                cx, cy = x + ox + 16, y + oy + 16
                body = (150, 62, 48) if (ox + oy + x) // TILE % 2 else (72, 100, 70)
                paint.circle((20, 18, 16), cx, cy, 15)
                paint.circle(body, cx, cy, 13)
                paint.circle(shade(body, .7), cx, cy, 9)
                paint.circle(shade(body, 1.15), cx, cy, 7)
                paint.circle((30, 28, 26), cx + 4, cy - 3, 2)


OUTSIDE = [(0, 0, 23, 3), (39, 0, 21, 5), (0, 41, 12, 3), (44, 38, 16, 6), (0, 0, 3, 44), (58, 0, 2, 44),
           (0, 0, 8, 12), (49, 38, 11, 6), (0, 36, 9, 8), (55, 0, 5, 17), (55, 28, 5, 16)]


def outside_cells(grid):
    """Стены на краю карты, которые выглядят как улица за забором."""
    rows, cols = len(grid), len(grid[0])
    return {(c, r) for x, y, w, h in OUTSIDE for c in range(x, min(cols, x + w))
            for r in range(y, min(rows, y + h)) if grid[r][c]}


def sight_grid(grid):
    """Для обзора улица прозрачна: стены только там, где они есть на самом деле."""
    rows, cols = len(grid), len(grid[0])
    outside = {(c, r) for c, r in outside_cells(grid)
               if any(0 <= r + dr < rows and 0 <= c + dc < cols and not grid[r + dr][c + dc]
                      for dc in range(-2, 3) for dr in range(-2, 3))}
    return [[wall and (c, r) not in outside for c, wall in enumerate(row)] for r, row in enumerate(grid)]


def outside_tile(paint, grid, col, row, outside, rnd):
    x, y = col * TILE, row * TILE
    rows, cols = len(grid), len(grid[0])

    def play(c, r):
        return 0 <= r < rows and 0 <= c < cols and not grid[r][c]

    road = col <= 1 or col >= cols - 1 or row == 0
    base = (82, 82, 86) if road else (96, 124, 66)
    paint.rect(shade(base, rnd.uniform(.95, 1.05)), x, y, TILE, TILE)
    for _ in range(6):
        paint.rect(shade(base, rnd.choice((.85, 1.15))), x + rnd.randrange(30), y + rnd.randrange(30), 2, 2)
    sides = [(dc, dr) for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)) if play(col + dc, row + dr)]
    if road and (col == 0 or col == cols - 1) and row % 3:
        paint.rect((222, 205, 110), x + 14, y + 4, 4, 22)
    if road and row == 0 and col % 3:
        paint.rect((222, 205, 110), x + 4, y + 14, 22, 4)
    if not sides:
        if not road and rnd.random() < .16:
            paint.circle((40, 62, 32), x + 18, y + 19, 13)
            paint.circle((64, 104, 46), x + 15, y + 15, 12)
            paint.circle((92, 136, 62), x + 12, y + 12, 6)
        return
    style = ((col // 7) + (row // 7)) % 3
    for dc, dr in sides:
        vertical = dc != 0
        edge_x = x + (TILE - 8 if dc == 1 else 0)
        edge_y = y + (TILE - 8 if dr == 1 else 0)
        w, h = (8, TILE) if vertical else (TILE, 8)
        if style == 0:
            paint.rect((60, 62, 66), edge_x + (3 if vertical else 0), edge_y + (0 if vertical else 3),
                       2 if vertical else w, h if vertical else 2)
            for i in range(2, TILE, 10):
                paint.rect((186, 190, 196), edge_x + (1 if vertical else i), edge_y + (i if vertical else 1), 6, 6)
        elif style == 1:
            paint.rect((176, 172, 160), edge_x, edge_y, w, h)
            for i in range(0, TILE, 16):
                paint.rect((190, 60, 46), edge_x, edge_y + i, 8, 8) if vertical else \
                    paint.rect((190, 60, 46), edge_x + i, edge_y, 8, 8)
        else:
            paint.rect((98, 68, 40), edge_x, edge_y, w, h)
            for i in range(0, TILE, 8):
                paint.rect((142, 102, 62), edge_x + (1 if vertical else i), edge_y + (i if vertical else 1), 6, 6)


def street_props(paint, grid, outside):
    """Шлагбаумы и машины там, где за забором хватает места."""
    def fits(c, r, w, h):
        return all((x, y) in outside for x in range(c, c + w) for y in range(r, r + h))

    rows, cols = len(grid), len(grid[0])
    used, gates, cars = set(), 0, 0
    for r in range(1, rows - 3, 2):
        for c in range(1, cols - 3):
            area = {(x, y) for x in range(c - 1, c + 4) for y in range(r - 1, r + 3)}
            if used & area:
                continue
            x, y = c * TILE, r * TILE
            if gates < 6 and (c + r) % 5 == 0 and fits(c, r, 3, 1):
                paint.rect((50, 52, 56), x, y + 6, 14, 20)
                paint.rect((235, 200, 60), x + 3, y + 10, 8, 8)
                for i in range(8):
                    paint.rect((215, 50, 40) if i % 2 else (240, 240, 236), x + 12 + i * 10, y + 13, 10, 7)
                gates += 1
                used |= area
            elif cars < 10 and (c * 3 + r) % 7 == 0 and fits(c, r, 2, 1):
                body = ((170, 60, 50), (60, 96, 150), (210, 210, 205), (200, 160, 50))[cars % 4]
                for wx in (6, 44):
                    paint.rect((18, 18, 20), x + wx, y + 2, 12, 28)
                paint.rect(shade(body, .6), x + 2, y + 5, 60, 22)
                paint.rect(body, x + 4, y + 6, 56, 19)
                paint.rect((120, 170, 200), x + 36, y + 8, 10, 15)
                paint.rect((90, 130, 160), x + 16, y + 8, 6, 15)
                paint.rect(shade(body, 1.2), x + 23, y + 8, 12, 15)
                cars += 1
                used |= area


def draw_map(paint, grid, areas, boxes, sites):
    rnd = random.Random(7)
    rows, cols = len(grid), len(grid[0])
    material = {}
    for name, x, y, w, h in areas:
        for row in range(y, y + h):
            for col in range(x, x + w):
                material.setdefault((col, row), MATERIAL.get(name, "sand"))
    boxed = {(c, r) for x, y, w, h in boxes for c in range(x, x + w) for r in range(y, y + h)}
    outside = outside_cells(grid) - boxed
    for row in range(rows):
        for col in range(cols):
            if (col, row) in outside:
                outside_tile(paint, grid, col, row, outside, rnd)
            elif not grid[row][col] or (col, row) in boxed:
                floor_tile(paint, material.get((col, row), "sand"), col * TILE, row * TILE, rnd)
            else:
                wall_tile(paint, grid, col, row, rnd)

    street_props(paint, grid, outside)

    for row in range(1, rows):
        for col in range(1, cols):
            if grid[row][col]:
                continue
            x, y = col * TILE, row * TILE
            if grid[row - 1][col] and (col, row - 1) not in boxed:
                paint.shadow(x, y, TILE, 9)
            if grid[row][col - 1] and (col - 1, row) not in boxed:
                paint.shadow(x, y, 7, TILE)

    for sx, sy, w, h in sites.values():
        x, y, w, h = sx * TILE, sy * TILE, w * TILE, h * TILE
        for ox in range(0, w, 28):
            paint.rect((214, 66, 48), x + ox, y, 16, 4)
            paint.rect((214, 66, 48), x + ox, y + h - 4, min(16, w - ox), 4)
        for oy in range(0, h, 28):
            paint.rect((214, 66, 48), x, y + oy, 4, 16)
            paint.rect((214, 66, 48), x + w - 4, y + oy, 4, min(16, h - oy))

    kinds = ("crate", "crate", "barrel", "container", "crate", "sandbags")
    for i, (bx, by, w, h) in enumerate(boxes):
        kind = kinds[i % len(kinds)]
        if kind in ("container", "sandbags") and w * h < 2:
            kind = "crate"
        paint.shadow(bx * TILE + 6, by * TILE + 6, w * TILE, h * TILE)
        cover(paint, kind, bx * TILE, by * TILE, w * TILE, h * TILE)


class PygamePaint:
    def __init__(self, surface):
        import pygame

        self.pygame, self.surface = pygame, surface
        self.shade = None

    def rect(self, color, x, y, w, h):
        self.surface.fill(color, (x, y, w, h))

    def circle(self, color, x, y, r):
        self.pygame.draw.circle(self.surface, color, (x, y), r)

    def line(self, color, a, b, width):
        self.pygame.draw.line(self.surface, color, a, b, width)

    def shadow(self, x, y, w, h):
        layer = self.pygame.Surface((w, h), self.pygame.SRCALPHA)
        layer.fill((0, 0, 0, 70))
        self.surface.blit(layer, (x, y))
