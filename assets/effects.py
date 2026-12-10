"""Трейсеры, вспышки, искры, цифры урона, тряска камеры."""
import math
import random

import pygame

from assets import vfx
from assets.fonts import get_font

TRACER_SPEED = 4600
TRAIL = 38   # длина «хвоста» трейсера, px


class Effects:
    def __init__(self, size):
        self.font = get_font(13, bold=True)
        self.tracers, self.sparks, self.flashes, self.numbers, self.holes = [], [], [], [], []
        self.dust = []
        self.shake = 0.0
        self.size = size
        self.vignette = None

    def add_shots(self, shots, angle, weapon, own=True):
        if not shots:
            return
        melee = weapon == "Нож"
        zeus = weapon == "Zeus x27"
        x, y = shots[0].start
        if not melee:
            self.flashes.append([x + math.cos(angle) * 24, y + math.sin(angle) * 24, angle, .05])
            if own:
                self.shake = min(9.0, self.shake + (6 if weapon == "AWP" else 2))
        for s in shots:
            if not melee:
                length = math.dist(s.start, s.end)
                color = (90, 170, 255) if zeus else (255, 190, 80)
                trail = 80 if weapon == "AWP" else 55 if zeus else TRAIL
                self.tracers.append([s.start, s.end, length, 0.0, color, trail])
            if s.kind == "wall":
                self.burst(s.end, (255, 210, 120), 9, angle + math.pi)
                self.dust.append([s.end[0], s.end[1], 0.0, random.uniform(.35, .55),
                                  math.cos(angle) * -14, math.sin(angle) * -14])
                self.holes = (self.holes + [(s.end[0], s.end[1], 2, (45, 38, 30))])[-150:]
            elif s.kind == "target":
                self.burst(s.end, (200, 30, 30), 12, angle)
                for _ in range(3):
                    d = random.uniform(4, 16)
                    a = angle + random.uniform(-.6, .6)
                    self.holes = (self.holes + [(s.end[0] + math.cos(a) * d, s.end[1] + math.sin(a) * d,
                                                 random.choice((1, 2, 2, 3)), (92, 14, 14))])[-150:]
                self.numbers.append([s.end[0], s.end[1] - 15, s.damage, .8])

    def burst(self, pos, color, count, direction):
        for _ in range(count):
            a, v = direction + random.uniform(-1.1, 1.1), random.uniform(60, 260)
            self.sparks.append([pos[0], pos[1], math.cos(a) * v, math.sin(a) * v,
                                random.uniform(.1, .3), color])

    def update(self, dt):
        for t in self.tracers:
            t[3] += TRACER_SPEED * dt
        self.tracers = [t for t in self.tracers if t[3] < t[2] + t[5]]
        for d in self.dust:
            d[2] += dt
            d[0] += d[4] * dt
            d[1] += d[5] * dt
        self.dust = [d for d in self.dust if d[2] < d[3]]
        for s in self.sparks:
            s[0] += s[2] * dt
            s[1] += s[3] * dt
            s[4] -= dt
        self.sparks = [s for s in self.sparks if s[4] > 0]
        for f in self.flashes:
            f[3] -= dt
        self.flashes = [f for f in self.flashes if f[3] > 0]
        for n in self.numbers:
            n[1] -= 40 * dt
            n[3] -= dt
        self.numbers = [n for n in self.numbers if n[3] > 0]
        self.shake = max(0.0, self.shake - 30 * dt)

    def draw(self, screen, cam_x, cam_y):
        def at(x, y):
            return x - cam_x, y - cam_y

        for x, y, r, color in self.holes:
            pygame.draw.circle(screen, color, at(x, y), r)

        for x, y, age, life, vx, vy in self.dust:
            t = age / life
            sz = vfx.bucket(5 + 11 * t)
            vfx.blit_center(screen, vfx.puff(sz, 150), int(x - cam_x), int(y - cam_y), 120 * (1 - t))

        for start, end, length, head, color, trail in self.tracers:
            if not length:
                continue
            ux, uy = (end[0] - start[0]) / length, (end[1] - start[1]) / length
            front, back = min(head, length), max(0.0, head - trail)
            if front <= back:
                continue
            # хвост трейсера: три сегмента, к голове всё ярче и толще
            span = front - back
            for i in range(3):
                f0 = back + span * i / 3
                f1 = back + span * (i + 1) / 3
                k = (i + 1) / 3
                a = at(start[0] + ux * f0, start[1] + uy * f0)
                b = at(start[0] + ux * f1, start[1] + uy * f1)
                col = tuple(int(c * (.35 + .65 * k)) for c in color)
                if i == 2:
                    pygame.draw.line(screen, tuple(c * 2 // 3 for c in color), a, b, 3)
                pygame.draw.line(screen, col, a, b, 2 if i else 1)
            head_pos = at(start[0] + ux * front, start[1] + uy * front)
            pygame.draw.circle(screen, (255, 255, 235), head_pos, 1)

        for x, y, angle, life in self.flashes:
            c = at(x, y)
            k = min(1.0, life / .05)
            vfx.add_glow(screen, int(c[0]), int(c[1]), 26, (200, 120, 40), 1.4)
            points = []
            for i in range(10):
                r = (random.uniform(13, 24) if i % 2 == 0 else 4) * (.7 + .3 * k)
                a = angle + i * math.pi / 5
                points.append((c[0] + math.cos(a) * r, c[1] + math.sin(a) * r))
            pygame.draw.polygon(screen, (255, 200, 90), points)
            pygame.draw.circle(screen, (255, 245, 200), c, 5)
        for x, y, vx, vy, life, color in self.sparks:
            pygame.draw.line(screen, color, at(x, y), at(x - vx * .03, y - vy * .03), 2)
            pygame.draw.circle(screen, (255, 245, 210), at(x, y), 1)

        for x, y, damage, life in self.numbers:
            screen.blit(self.font.render(str(damage), True, (255, 240, 120)), at(x - 10, y))

        # лёгкое затемнение по краям кадра
        if self.vignette is None:
            self.vignette = self._make_vignette()
        screen.blit(self.vignette, (0, 0))

    def _make_vignette(self):
        w, h = self.size
        small = pygame.Surface((64, 36), pygame.SRCALPHA)
        for yy in range(36):
            for xx in range(64):
                d = math.hypot((xx - 31.5) / 32, (yy - 17.5) / 18)
                small.set_at((xx, yy), (0, 0, 8, int(max(0.0, d - .62) ** 1.6 * 105)))
        return pygame.transform.smoothscale(small, (w, h)).convert_alpha()
