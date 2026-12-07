"""Поле зрения: конус обзора, который обрезается стенами."""
import math

import pygame

TILE = 32
FOV = math.radians(90)
VIEW_DIST = 650
NEAR = 45
RAYS = 160
DARK = (180, 180, 190)


def cast(grid, x, y, angle, limit):
    """Расстояние до стены: перебираем только границы клеток (алгоритм DDA)."""
    dx, dy = math.cos(angle), math.sin(angle)
    col, row = int(x // TILE), int(y // TILE)
    sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
    step_x = TILE / abs(dx) if dx else math.inf
    step_y = TILE / abs(dy) if dy else math.inf
    next_x = ((col + (dx > 0)) * TILE - x) / dx if dx else math.inf
    next_y = ((row + (dy > 0)) * TILE - y) / dy if dy else math.inf
    while True:
        if next_x < next_y:
            dist, next_x, col = next_x, next_x + step_x, col + sx
        else:
            dist, next_y, row = next_y, next_y + step_y, row + sy
        if dist >= limit:
            return limit
        if not (0 <= row < len(grid) and 0 <= col < len(grid[0])) or grid[row][col]:
            return dist


def smoke_cast(x, y, angle, limit, smokes):
    """Обрезает луч там, где он входит в дым."""
    dx, dy = math.cos(angle), math.sin(angle)
    for sx, sy, r in smokes:
        along = (sx - x) * dx + (sy - y) * dy
        off2 = (sx - x) ** 2 + (sy - y) ** 2 - along ** 2
        if off2 < r * r:
            half = math.sqrt(r * r - off2)
            if along + half > 0:
                limit = min(limit, max(0.0, along - half))
    return limit


def can_see(grid, x, y, facing, tx, ty, radius=13, smokes=()):
    """Видна ли цель (центр или один из краёв)."""
    dist = math.hypot(tx - x, ty - y)
    if dist > NEAR and smoke_cast(x, y, math.atan2(ty - y, tx - x), dist, smokes) < dist:
        return False
    if dist <= NEAR + radius:
        return cast(grid, x, y, math.atan2(ty - y, tx - x), dist) >= dist
    if dist > VIEW_DIST:
        return False
    base = math.atan2(ty - y, tx - x)
    side = math.atan2(radius * .8, dist)
    for angle in (base, base - side, base + side):
        off = (angle - facing + math.pi) % math.tau - math.pi
        if abs(off) <= FOV / 2 and cast(grid, x, y, angle, dist) >= dist - radius:
            return True
    return False


class Vision:
    SHRINK = 2

    def __init__(self, size):
        self.size = size
        self.mask = None
        self.small = pygame.Surface((size[0] // self.SHRINK, size[1] // self.SHRINK)).convert()

    def draw(self, screen, grid, x, y, facing, cam_x, cam_y, smokes=(), strength=1.0):
        if strength <= 0:
            return
        k = self.SHRINK

        def at(px, py):
            return (px - cam_x) / k, (py - cam_y) / k

        points = [at(x, y)]
        for i in range(RAYS + 1):
            a = facing - FOV / 2 + FOV * i / RAYS
            d = min(cast(grid, x, y, a, VIEW_DIST) + 14, VIEW_DIST)
            d = smoke_cast(x, y, a, d, smokes)
            points.append(at(x + math.cos(a) * d, y + math.sin(a) * d))

        self.small.fill([int(255 - (255 - c) * strength) for c in DARK])
        pygame.draw.polygon(self.small, (255, 255, 255), points)
        pygame.draw.circle(self.small, (255, 255, 255), at(x, y), NEAR / k)
        if self.mask is None:
            self.mask = pygame.Surface(self.size).convert()
        pygame.transform.smoothscale(self.small, self.size, self.mask)
        screen.blit(self.mask, (0, 0), special_flags=pygame.BLEND_MULT)
