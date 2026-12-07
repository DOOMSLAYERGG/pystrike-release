"""Стрельба: патроны, разброс, лучи пуль, мишени. Без графики."""
import math
import random

from gameplay.shop import BY_NAME

TILE = 32
AUTO_CATS = ("ПП", "Винтовки")
SEMI = ("SSG 08", "AWP")
SPREAD = {"Пистолеты": .022, "ПП": .035, "Винтовки": .015, "Тяжёлое": .045}
SNIPERS = ("SSG 08", "AWP", "G3SG1", "SCAR-20")


def raycast(grid, x, y, angle, limit):
    """Расстояние до первой стены (не больше limit)."""
    dx, dy = math.cos(angle), math.sin(angle)
    dist = 0.0
    while dist < limit:
        col, row = int((x + dx * dist) // TILE), int((y + dy * dist) // TILE)
        if not (0 <= row < len(grid) and 0 <= col < len(grid[0])) or grid[row][col]:
            return dist
        dist += 3
    return limit


def circle_hit(x, y, angle, cx, cy, r):
    """Расстояние по лучу до круга или None."""
    dx, dy = math.cos(angle), math.sin(angle)
    along = (cx - x) * dx + (cy - y) * dy
    off2 = (cx - x) ** 2 + (cy - y) ** 2 - along ** 2
    if along < 0 or off2 > r * r:
        return None
    return max(0.0, along - math.sqrt(r * r - off2))


class Target:
    RADIUS = 13

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.hp, self.dead_for, self.flash = 100, 0.0, 0.0

    @property
    def alive(self):
        return self.hp > 0

    def hurt(self, damage):
        self.hp -= damage
        self.flash = 0.1
        if not self.alive:
            self.dead_for = 3.0

    def update(self, dt):
        self.flash = max(0.0, self.flash - dt)
        if not self.alive:
            self.dead_for -= dt
            if self.dead_for <= 0:
                self.hp = 100


class Shot:
    """Результат одной пули (или дробины)."""
    def __init__(self, start, end, kind, damage=0, target=None):
        self.start, self.end, self.kind = start, end, kind
        self.damage, self.target = damage, target


class Gunner:
    def __init__(self):
        self.reset()

    def reset(self):
        self.ammo = {}
        self.cooldown = 0.0
        self.reloading = 0.0
        self.recoil = 0.0
        self.weapon = None

    def clip(self, name):
        item = BY_NAME.get(name)
        if not item or not item.mag:
            return None
        return self.ammo.setdefault(name, [item.mag, item.mag * 3])

    def reload(self, name):
        clip = self.clip(name)
        if clip and not self.reloading and clip[0] < BY_NAME[name].mag and clip[1]:
            self.reloading = BY_NAME[name].reload

    def update(self, dt, name):
        if name != self.weapon:
            self.weapon, self.reloading = name, 0.0
            self.cooldown = 0.25
        self.cooldown = max(0.0, self.cooldown - dt)
        self.recoil = max(0.0, self.recoil - dt * .25)
        if self.reloading:
            self.reloading = max(0.0, self.reloading - dt)
            if not self.reloading:
                clip = self.clip(name)
                take = min(BY_NAME[name].mag - clip[0], clip[1])
                clip[0] += take
                clip[1] -= take

    def is_auto(self, name):
        item = BY_NAME.get(name)
        return bool(item) and (item.cat in AUTO_CATS and name not in SEMI or name in ("M249", "Negev"))

    def fire(self, grid, x, y, angle, name, targets, moving):
        """Выстрел из name. Возвращает список Shot (пустой, если выстрела не было)."""
        if self.cooldown or self.reloading:
            return []
        if name == "Нож":
            self.cooldown = 0.5
            return [self.trace(grid, x, y, angle, 55, 40, targets)]
        if name == "Zeus x27":
            self.cooldown = 1.0
            return [self.trace(grid, x, y, angle, 160, 500, targets)]
        clip = self.clip(name)
        if clip is None:
            return []
        if not clip[0]:
            self.reload(name)
            return []
        item = BY_NAME[name]
        clip[0] -= 1
        self.cooldown = 60 / item.rpm
        spread = SPREAD[item.cat] + self.recoil + (.07 if moving else 0)
        if name in SNIPERS:
            spread = .002 + (.1 if moving else 0)
        aim = angle + random.uniform(-spread, spread)
        shots = []
        for _ in range(item.pellets):
            a = aim + (random.uniform(-.11, .11) if item.pellets > 1 else 0)
            limit = 420 if item.pellets > 1 else 1600
            shots.append(self.trace(grid, x, y, a, limit, item.damage, targets))
        self.recoil = min(.13, self.recoil + (.018 if self.is_auto(name) else .028))
        return shots

    def trace(self, grid, x, y, angle, limit, damage, targets):
        wall = raycast(grid, x, y, angle, limit)
        best, hit = wall, None
        for t in targets:
            d = circle_hit(x, y, angle, t.x, t.y, t.RADIUS) if t.alive else None
            if d is not None and d < best:
                best, hit = d, t
        end = (x + math.cos(angle) * best, y + math.sin(angle) * best)
        if hit:
            hit.hurt(damage)
            return Shot((x, y), end, "target", damage, hit)
        return Shot((x, y), end, "wall" if wall < limit else "air")
