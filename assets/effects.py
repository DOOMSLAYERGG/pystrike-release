"""Трейсеры, вспышки, искры, цифры урона, тряска камеры."""
import math
import random

import pygame

from assets.fonts import get_font


class Effects:
    def __init__(self, size):
        self.font = get_font(13, bold=True)
        self.tracers, self.sparks, self.flashes, self.numbers, self.holes = [], [], [], [], []
        self.shake = 0.0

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
                self.tracers.append([s.start, s.end, length, 0.0, color])
            if s.kind == "wall":
                self.burst(s.end, (255, 210, 120), 7, angle + math.pi)
                self.holes = (self.holes + [s.end])[-150:]
            elif s.kind == "target":
                self.burst(s.end, (200, 30, 30), 10, angle)
                self.numbers.append([s.end[0], s.end[1] - 15, s.damage, .8])

    def burst(self, pos, color, count, direction):
        for _ in range(count):
            a, v = direction + random.uniform(-1.1, 1.1), random.uniform(60, 260)
            self.sparks.append([pos[0], pos[1], math.cos(a) * v, math.sin(a) * v,
                                random.uniform(.1, .3), color])

    def update(self, dt):
        for t in self.tracers:
            t[3] += 3800 * dt
        self.tracers = [t for t in self.tracers if t[3] < t[2] + 220]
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

        for hole in self.holes:
            pygame.draw.circle(screen, (45, 38, 30), at(*hole), 2)

        for start, end, length, head, color in self.tracers:
            if not length:
                continue
            ux, uy = (end[0] - start[0]) / length, (end[1] - start[1]) / length
            front, back = min(head, length), max(0.0, head - 220)
            if front <= back:
                continue
            a = at(start[0] + ux * back, start[1] + uy * back)
            b = at(start[0] + ux * front, start[1] + uy * front)
            dim = tuple(c * 2 // 3 for c in color)
            pygame.draw.line(screen, dim, a, b, 5)
            pygame.draw.line(screen, color, a, b, 3)
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            pygame.draw.line(screen, (255, 255, 230), mid, b, 1)
        for x, y, angle, life in self.flashes:
            c = at(x, y)
            pygame.draw.circle(screen, (255, 170, 50), c, 9)
            points = []
            for i in range(10):
                r = random.uniform(11, 20) if i % 2 == 0 else 4
                a = angle + i * math.pi / 5
                points.append((c[0] + math.cos(a) * r, c[1] + math.sin(a) * r))
            pygame.draw.polygon(screen, (255, 220, 110), points)
        for x, y, vx, vy, life, color in self.sparks:
            pygame.draw.line(screen, color, at(x, y), at(x - vx * .03, y - vy * .03), 2)

        for x, y, damage, life in self.numbers:
            screen.blit(self.font.render(str(damage), True, (255, 240, 120)), at(x - 10, y))
