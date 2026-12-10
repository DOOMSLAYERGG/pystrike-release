"""Физика и действие гранат. Без графики."""
import math
import random

from gameplay.vision import can_see, cast

TILE = 32
HE, FLASH, SMOKE, MOLOTOV, INCENDIARY, DECOY = (
    "HE-граната", "Флешка", "Дым", "Молотов", "Зажигательная", "Приманка")
FIRE_KINDS = (MOLOTOV, INCENDIARY)
FUSE = {HE: 1.6, FLASH: 1.5, SMOKE: 1.8, MOLOTOV: 2.2, INCENDIARY: 2.2, DECOY: 2.0}
FAR, SHORT = 400, 210
HE_RADIUS, SMOKE_RADIUS, FIRE_RADIUS = 170, 100, 85
GRAVITY = 520


def solid(grid, x, y):
    col, row = int(x // TILE), int(y // TILE)
    return not (0 <= row < len(grid) and 0 <= col < len(grid[0])) or grid[row][col]


class Grenade:
    R = 5

    def __init__(self, kind, x, y, angle, speed):
        self.kind = kind
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(angle) * speed, math.sin(angle) * speed
        self.z, self.vz = 20.0, speed * .3
        self.spin = 0.0
        self.fuse = FUSE[kind]
        self.landed = False

    def step(self, grid, dt):
        """Полёт с отскоками. True - пора срабатывать."""
        for _ in range(4):
            h = dt / 4
            nx = self.x + self.vx * h
            if solid(grid, nx + math.copysign(self.R, self.vx), self.y):
                self.vx *= -.55
                self.vy *= .85
            else:
                self.x = nx
            ny = self.y + self.vy * h
            if solid(grid, self.x, ny + math.copysign(self.R, self.vy)):
                self.vy *= -.55
                self.vx *= .85
            else:
                self.y = ny
            self.vz -= GRAVITY * h
            self.z += self.vz * h
            if self.z <= 0:
                self.z = 0
                self.vz = -self.vz * .4 if self.vz < -60 else 0
                self.vx *= .75
                self.vy *= .75
                self.landed = True
            if self.z == 0:
                k = max(0.0, 1 - 2.5 * h)
                self.vx *= k
                self.vy *= k
        self.spin = (self.spin + math.hypot(self.vx, self.vy) * dt * 2) % 360
        self.fuse -= dt
        return self.fuse <= 0 or (self.kind in FIRE_KINDS and self.landed)


def preview(grid, kind, x, y, angle, speed):
    """Точки будущей траектории (та же физика)."""
    g, points = Grenade(kind, x, y, angle, speed), []
    for i in range(200):
        done = g.step(grid, 1 / 60)
        if i % 4 == 0:
            points.append((g.x, g.y - g.z * .5))
        if done:
            break
    return points + [(g.x, g.y)]


class Area:
    """Дым, огонь или приманка на земле."""
    owner = None

    def __init__(self, kind, x, y, life, blobs=()):
        self.kind, self.x, self.y = kind, x, y
        self.life = self.total = life
        self.age, self.timer = 0.0, 0.0
        self.blobs = list(blobs)

    @property
    def radius(self):
        if self.kind == SMOKE:
            # дым плавно раскрывается и так же плавно рассеивается
            grow = 1 - (1 - min(1.0, self.age / 1.4)) ** 3
            fade = min(1.0, self.life / 4.0)
            return SMOKE_RADIUS * grow * fade
        grow = min(1.0, self.age / .7)
        fade = min(1.0, self.life / 1.5)
        return FIRE_RADIUS * grow * fade


def clear_line(grid, x1, y1, x2, y2):
    d = math.hypot(x2 - x1, y2 - y1)
    return d < 1 or cast(grid, x1, y1, math.atan2(y2 - y1, x2 - x1), d) >= d


class GrenadeWorld:
    def __init__(self):
        self.clear()

    def clear(self):
        self.flying, self.areas, self.events = [], [], []
        self.owner = None

    def throw(self, kind, x, y, angle, speed, owner=None):
        g = Grenade(kind, x, y, angle, speed)
        g.owner = owner
        self.flying.append(g)

    def smokes(self):
        return [(a.x, a.y, a.radius) for a in self.areas if a.kind == SMOKE and a.radius > 10]

    def update(self, grid, dt, player, targets):
        """player: x, y, angle, hurt(). События для картинки складываются в self.events."""
        self.events = []
        for g in self.flying[:]:
            if g.step(grid, dt):
                self.flying.remove(g)
                before = len(self.areas)
                self.owner = g.owner
                self.detonate(grid, g, player, targets)
                for area in self.areas[before:]:
                    area.owner = g.owner

        for a in self.areas[:]:
            a.age += dt
            a.life -= dt
            a.timer -= dt
            if a.kind in FIRE_KINDS:
                if any(math.hypot(a.x - x, a.y - y) < r for x, y, r in self.smokes()):
                    a.life = 0
                elif a.timer <= 0:
                    a.timer = .25
                    for who in [player, *targets]:
                        if math.hypot(who.x - a.x, who.y - a.y) < a.radius and who.alive:
                            who.last_source = a.owner
                            who.hurt(10)
            elif a.kind == DECOY and a.timer <= 0:
                a.timer = random.choice((.1, .1, .12, .7))
                self.events.append(("fake_shot", a.x, a.y))
            if a.life <= 0:
                self.areas.remove(a)
                if a.kind == DECOY:
                    self.owner = a.owner
                    self.explode(grid, a.x, a.y, 60, 5, player, targets)

    def explode(self, grid, x, y, radius, damage, player, targets):
        self.events.append(("boom", x, y, radius))
        for who in [player, *targets]:
            d = math.hypot(who.x - x, who.y - y)
            if who.alive and d < radius and clear_line(grid, x, y, who.x, who.y):
                amount = damage * (1 - d / radius * .8)
                if who is player and player.armor:
                    amount *= .58
                who.last_source = self.owner
                who.hurt(max(1, round(amount)))

    def detonate(self, grid, g, player, targets):
        x, y = g.x, g.y
        if g.kind == HE:
            self.explode(grid, x, y, HE_RADIUS, 98, player, targets)
        elif g.kind == FLASH:
            self.events.append(("flash", x, y))
            d = math.hypot(player.x - x, player.y - y)
            if d < 800 and clear_line(grid, player.x, player.y, x, y) and not any(
                    math.hypot(x - sx, y - sy) < r for sx, sy, r in self.smokes()):
                looking = can_see(grid, player.x, player.y, player.angle, x, y)
                strength = (5.0 if looking else 1.5) * (1 - d / 1000)
                player.blind = max(player.blind, strength)
            for bot in targets:
                if math.hypot(bot.x - x, bot.y - y) < 600 and clear_line(grid, bot.x, bot.y, x, y):
                    looking = can_see(grid, bot.x, bot.y, bot.angle, x, y)
                    bot.blind = max(bot.blind, 4.0 if looking else 1.0)
        elif g.kind == SMOKE:
            blobs = [(random.uniform(-60, 60), random.uniform(-60, 60), random.uniform(35, 55))
                     for _ in range(26)]
            self.areas.append(Area(SMOKE, x, y, 20, blobs))
        elif g.kind in FIRE_KINDS:
            blobs = []
            while len(blobs) < 45:
                a, r = random.uniform(0, math.tau), FIRE_RADIUS * math.sqrt(random.random())
                bx, by = x + math.cos(a) * r, y + math.sin(a) * r
                if clear_line(grid, x, y, bx, by):
                    blobs.append((bx - x, by - y, random.uniform(6, 13)))
            self.areas.append(Area(g.kind, x, y, 7 if g.kind == MOLOTOV else 5.5, blobs))
        elif g.kind == DECOY:
            self.areas.append(Area(DECOY, x, y, 15))
