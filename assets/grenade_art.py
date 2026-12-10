"""Модельки гранат и их эффекты."""
import math
import random

import pygame

from assets import vfx

from gameplay.grenades import DECOY, FIRE_KINDS, FLASH, HE, INCENDIARY, MOLOTOV, SMOKE

DARK, METAL = (30, 30, 30), (175, 180, 185)


def model(kind):
    """Спрайт 24x32."""
    s = pygame.Surface((24, 32), pygame.SRCALPHA)
    if kind == HE:
        pygame.draw.circle(s, (84, 105, 55), (12, 20), 10)
        pygame.draw.circle(s, (130, 150, 90), (9, 17), 3)
        pygame.draw.line(s, (55, 70, 35), (3, 20), (21, 20), 2)
    elif kind == MOLOTOV:
        pygame.draw.rect(s, (110, 70, 30), (6, 13, 12, 18), border_radius=4)
        pygame.draw.rect(s, (110, 70, 30), (9, 8, 6, 7))
        pygame.draw.rect(s, (225, 205, 160), (7, 19, 10, 6))
        pygame.draw.circle(s, (255, 130, 20), (12, 6), 5)
        pygame.draw.circle(s, (255, 230, 90), (12, 7), 2)
        return s
    else:
        body = {FLASH: METAL, SMOKE: (110, 125, 115), INCENDIARY: (165, 55, 40),
                DECOY: (80, 75, 105)}[kind]
        stripe = {FLASH: (60, 110, 200), SMOKE: (225, 225, 225), INCENDIARY: (240, 180, 40),
                  DECOY: (190, 190, 90)}[kind]
        pygame.draw.rect(s, body, (6, 10, 12, 21), border_radius=3)
        pygame.draw.rect(s, stripe, (6, 17, 12, 4))
        if kind == FLASH:
            for y in (13, 24, 28):
                for x in (9, 15):
                    pygame.draw.circle(s, DARK, (x, y), 1)
    pygame.draw.rect(s, (90, 90, 90), (9, 6, 6, 5))
    pygame.draw.line(s, METAL, (13, 7), (20, 15), 2)
    pygame.draw.circle(s, (220, 190, 80), (7, 6), 3, 1)
    return s


# цвета «тела» пламени: от жёлто-оранжевого до тёмно-красного
BODY = [(255, 190, 40), (255, 130, 20), (225, 80, 12), (150, 40, 8)]


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def clamp01(v):
    return max(0.0, min(1.0, v))


class GrenadeArt:
    """Огонь, дым и взрывы собраны из частиц с мягкими спрайтами."""

    def __init__(self, size):
        self.models = {k: model(k) for k in (HE, FLASH, SMOKE, MOLOTOV, INCENDIARY, DECOY)}
        self.size = size
        self.layer = pygame.Surface(size, pygame.SRCALPHA)
        self.fires = {}      # id(area) -> состояние огня
        self.smokes = {}     # id(area) -> облако дыма
        self.balls = []      # огненные шары взрыва
        self.clouds = []     # тёмный дым после взрыва
        self.sparks = []     # искры и угольки
        self.rings = []      # ударные волны
        self.blasts = []     # вспышки (флешка, ядро взрыва)
        self.scorches = []   # подпалины на земле
        self._stretched = {}
        self._flat = {}
        self._last = pygame.time.get_ticks()

    # ---------- события ----------
    def handle(self, events, fx):
        for name, x, y, *rest in events:
            if name == "boom":
                self.explode(x, y, rest[0] if rest else 220, fx)
            elif name == "flash":
                self.blasts.append([x, y, 0.0, .45, 170, (255, 255, 255)])
                self.blasts.append([x, y, 0.0, .18, 60, (255, 255, 255)])
            elif name == "fake_shot":
                fx.flashes.append([x, y, random.uniform(0, math.tau), .05])

    def explode(self, x, y, radius, fx):
        radius *= .55     # визуальный размер взрыва (урон считается отдельно)
        big = radius >= 150
        fx.shake = max(fx.shake, 14 if radius > 190 else 9 if big else 3)
        self.blasts.append([x, y, 0.0, .22, radius * 1.05, (255, 236, 190)])
        self.rings.append([x, y, 0.0, .42, radius * 1.2])
        for _ in range(int(radius / 14) + 3):
            a, v = random.uniform(0, math.tau), random.uniform(0, radius * 1.7)
            self.balls.append([x, y, math.cos(a) * v, math.sin(a) * v, 0.0,
                               random.uniform(.4, .8), radius * random.uniform(.1, .26)])
        for _ in range(int(radius / 10) + 3):
            a, v = random.uniform(0, math.tau), random.uniform(radius * .6, radius * 3.2)
            life = random.uniform(.35, .9)
            self.sparks.append([x, y, math.cos(a) * v, math.sin(a) * v, life, life])
        for _ in range(int(radius / 7) + 3):
            a, v = random.uniform(0, math.tau), random.uniform(radius * .35, radius * 1.25)
            life = random.uniform(2.2, 3.8)
            self.clouds.append([x, y, math.cos(a) * v, math.sin(a) * v - 8, 0.0, life,
                                radius * random.uniform(.08, .15), random.uniform(.8, 1.6),
                                random.randint(34, 70)])
        self.scorches = (self.scorches + [[x, y, radius * .42, 0.0]])[-24:]

    # ---------- общий шаг ----------
    def _tick(self, world):
        now = pygame.time.get_ticks()
        dt = min(.05, max(0.0, (now - self._last) / 1000))
        self._last = now
        alive = {id(a): a for a in world.areas}

        for key, a in alive.items():
            if a.kind in FIRE_KINDS and key not in self.fires:
                self.fires[key] = {"area": a, "flames": [], "embers": [], "wisps": [], "acc": 0.0,
                                   "wacc": 0.0, "eacc": 0.0}
            elif a.kind == SMOKE and key not in self.smokes:
                self.smokes[key] = self._new_smoke(a)
        for key in list(self.fires):
            f = self.fires[key]
            if key not in alive:
                f["area"] = None
            self._step_fire(f, dt)
            if f["area"] is None and not (f["flames"] or f["embers"] or f["wisps"]):
                del self.fires[key]
        for key in list(self.smokes):
            if key not in alive:
                del self.smokes[key]

        for b in self.balls:
            b[4] += dt
            k = max(0.0, 1 - 3.2 * dt)
            b[2] *= k
            b[3] *= k
            b[0] += b[2] * dt
            b[1] += b[3] * dt
        self.balls = [b for b in self.balls if b[4] < b[5]]
        for c in self.clouds:
            c[4] += dt
            k = max(0.0, 1 - 1.8 * dt)
            c[2] *= k
            c[3] = c[3] * k - 5 * dt
            c[0] += c[2] * dt
            c[1] += c[3] * dt
        self.clouds = [c for c in self.clouds if c[4] < c[5]]
        for s in self.sparks:
            k = max(0.0, 1 - 2.4 * dt)
            s[2] *= k
            s[3] = s[3] * k + 60 * dt
            s[0] += s[2] * dt
            s[1] += s[3] * dt
            s[4] -= dt
        self.sparks = [s for s in self.sparks if s[4] > 0]
        for r in self.rings:
            r[2] += dt
        self.rings = [r for r in self.rings if r[2] < r[3]]
        for b in self.blasts:
            b[2] += dt
        self.blasts = [b for b in self.blasts if b[2] < b[3]]
        for sc in self.scorches:
            sc[3] += dt
        self.scorches = [sc for sc in self.scorches if sc[3] < 30]

    def _step_fire(self, f, dt):
        a = f["area"]
        if a is not None and a.blobs:
            k = a.radius / 85
            fade = clamp01(a.life / 1.2)
            f["acc"] += 340 * k * k * fade * dt
            f["wacc"] += 5 * k * fade * dt
            f["eacc"] += 16 * k * fade * dt
            while f["acc"] >= 1 and len(f["flames"]) < 360:
                f["acc"] -= 1
                bx, by, size = random.choice(a.blobs)
                x = a.x + bx * k + random.uniform(-5, 5) * k
                y = a.y + by * k + random.uniform(-4, 4) * k
                life = random.uniform(.5, 1.0)
                f["flames"].append([x, y, random.uniform(-6, 6), -random.uniform(30, 70) * (.6 + .4 * k),
                                    0.0, life, size * random.uniform(.6, 1.1) * max(.4, k),
                                    random.uniform(0, 6.3), random.random() < .6])
            while f["wacc"] >= 1:
                f["wacc"] -= 1
                bx, by, size = random.choice(a.blobs)
                f["wisps"].append([a.x + bx * k, a.y + by * k - 14, random.uniform(-8, 8),
                                   -random.uniform(14, 26), 0.0, random.uniform(1.4, 2.2), size * 1.3 * max(.5, k)])
            while f["eacc"] >= 1:
                f["eacc"] -= 1
                bx, by, size = random.choice(a.blobs)
                f["embers"].append([a.x + bx * k, a.y + by * k, random.uniform(-20, 20),
                                    -random.uniform(35, 90), random.uniform(.6, 1.4), 0.0])
        for p in f["flames"]:
            p[4] += dt
            p[0] += (p[2] + math.sin(p[4] * 9 + p[7]) * 16) * dt
            p[1] += p[3] * dt
        f["flames"] = [p for p in f["flames"] if p[4] < p[5]]
        for p in f["wisps"]:
            p[4] += dt
            p[0] += (p[2] + math.sin(p[4] * 2 + p[0]) * 6) * dt
            p[1] += p[3] * dt
        f["wisps"] = [p for p in f["wisps"] if p[4] < p[5]]
        for p in f["embers"]:
            p[4] -= dt
            p[5] += dt
            p[0] += (p[2] + math.sin(p[5] * 8) * 14) * dt
            p[1] += p[3] * dt
        f["embers"] = [p for p in f["embers"] if p[4] > 0]

    def _new_smoke(self, a):
        puffs = []
        for bx, by, r in a.blobs:
            puffs.append((bx, by, r))
        for _ in range(16):
            ang, d = random.uniform(0, math.tau), 62 * math.sqrt(random.random())
            puffs.append((math.cos(ang) * d, math.sin(ang) * d, random.uniform(30, 48)))
        out = []
        for i, (bx, by, r) in enumerate(puffs):
            dn = clamp01(math.hypot(bx, by) / 85)
            out.append({"bx": bx, "by": by, "r": r * 1.15, "delay": random.uniform(0, .45) * (.3 + dn),
                        "shade": 132 + (i % 4) * 13, "ph": random.uniform(0, 6.3), "dn": dn})
        return out

    # ---------- кэш деформированных спрайтов ----------
    def _tongue(self, r, color):
        key = (r, color)
        s = self._stretched.get(key)
        if s is None:
            base = vfx.glow(r, color, 1.3)
            s = self._stretched[key] = pygame.transform.smoothscale(
                base, (max(2, int(r * 1.5)), int(r * 2.9))).convert()
        return s

    def _flat_sprite(self, r, shade, squash):
        key = (r, shade, squash)
        s = self._flat.get(key)
        if s is None:
            base = vfx.puff(r, shade, 1.1)
            s = self._flat[key] = pygame.transform.smoothscale(
                base, (r * 2, max(2, int(r * 2 * squash)))).convert_alpha()
        return s

    # ---------- рисование ----------
    def draw_ground(self, screen, world, cam_x, cam_y):
        self._tick(world)
        w, h = screen.get_size()

        for x, y, r, age in self.scorches:
            sx, sy = int(x - cam_x), int(y - cam_y)
            if -r < sx < w + r and -r < sy < h + r:
                s = self._flat_sprite(vfx.bucket(r * 1.15), 18, 1.0)
                vfx.blit_center(screen, s, sx, sy, 105 * clamp01((age - .25) / .6) * clamp01((30 - age) / 8))

        for f in self.fires.values():
            a = f["area"]
            if a is None:
                continue
            cx, cy = int(a.x - cam_x), int(a.y - cam_y)
            rad = a.radius
            if rad < 4:
                continue
            fade = clamp01(a.life / 1.2)
            flick = .85 + .15 * math.sin(a.age * 17) * math.sin(a.age * 6.3 + 1)
            soot = self._flat_sprite(vfx.bucket(rad * 1.25), 16, .74)
            vfx.blit_center(screen, soot, cx, cy, 170 * fade * clamp01(a.age / .6))
            lvl = int(clamp01(fade * flick) * 5)
            r = vfx.bucket(rad * 1.55)
            glow = self._flat_glow(r, lvl)
            screen.blit(glow, (cx - glow.get_width() // 2, cy - glow.get_height() // 2),
                        special_flags=pygame.BLEND_RGB_ADD)

        for a in world.areas:
            if a.kind == DECOY:
                s = self.models[DECOY]
                screen.blit(s, s.get_rect(center=(a.x - cam_x, a.y - cam_y)))

    def _flat_glow(self, r, lvl):
        key = ("g", r, lvl)
        s = self._flat.get(key)
        if s is None:
            col = (int(70 * lvl / 5), int(26 * lvl / 5), int(5 * lvl / 5))
            base = vfx.glow(r, col, 1.2)
            s = self._flat[key] = pygame.transform.smoothscale(
                base, (r * 2, int(r * 2 * .76))).convert()
        return s

    def draw_air(self, screen, world, cam_x, cam_y, dt):
        w, h = screen.get_size()

        def vis(x, y, m=120):
            return -m < x < w + m and -m < y < h + m

        for g in world.flying:
            x, y = g.x - cam_x, g.y - cam_y
            pygame.draw.circle(screen, (20, 18, 15), (x, y), max(3, 7 - g.z * .04))
            s = pygame.transform.rotozoom(self.models[g.kind], g.spin, .75 + g.z * .006)
            screen.blit(s, s.get_rect(center=(x, y - g.z * .5)))

        # --- тёмный дым после взрыва ---
        for x, y, vx, vy, age, life, size, spread, shade in self.clouds:
            t = age / life
            sx, sy = int(x - cam_x), int(y - cam_y)
            alpha = 125 * clamp01((age - .3) / .5) * (1 - t) ** 1.3
            sz = size * (1 + 1.5 * ease_out(age / 1.8)) * spread
            if alpha > 2 and vis(sx, sy, sz):
                vfx.blit_center(screen, vfx.puff(vfx.bucket(sz), shade + int(60 * t)), sx, sy, alpha)

        # --- взрыв: огненные шары и ядро (аддитивно) ---
        for blast in self.blasts:
            x, y, age, life, rad, color = blast
            t = clamp01(age / life)
            lvl = int((1 - t) ** 1.4 * 7)
            col = tuple(int(c * lvl / 7) for c in color)
            sx, sy = int(x - cam_x), int(y - cam_y)
            if vis(sx, sy, rad) and lvl:
                vfx.add_glow(screen, sx, sy, rad * (.35 + .65 * ease_out(t * 1.4)), col, 1.4)
        for x, y, vx, vy, age, life, size in self.balls:
            sx, sy = int(x - cam_x), int(y - cam_y)
            if not vis(sx, sy):
                continue
            t = age / life
            idx = min(len(vfx.FIRE_RAMP) - 1, int(t ** .8 * (len(vfx.FIRE_RAMP) - 1)))
            sz = size * (.7 + 1.1 * ease_out(t))
            body = BODY[min(len(BODY) - 1, int(t * len(BODY)))]
            vfx.blit_center(screen, vfx.blob(vfx.bucket(sz * 1.15), body), sx, sy, 235 * (1 - t ** 3))
            vfx.add_glow(screen, sx, sy, sz, vfx.FIRE_RAMP[idx], 1.2)

        # --- дым гранат ---
        for key, puffs in self.smokes.items():
            a = next((ar for ar in world.areas if id(ar) == key), None)
            if a is None:
                continue
            dissip = clamp01(1 - a.life / 4)
            for p in puffs:
                t = a.age - p["delay"]
                if t <= 0:
                    continue
                e = ease_out(t / 1.6)
                sw = (math.cos(a.age * .45 + p["ph"]) * 5, math.sin(a.age * .37 + p["ph"] * 1.3) * 5)
                grow = .15 + .85 * e
                spread = 1 + .14 * dissip
                sx = a.x - cam_x + p["bx"] * grow * spread + sw[0]
                sy = a.y - cam_y + p["by"] * grow * spread + sw[1] - dissip * 6
                size = p["r"] * (.35 + .65 * e) * (1 + .18 * dissip)
                vanish = p["dn"] * 2.6
                alpha = 225 * clamp01(t / .3) * clamp01((a.life - vanish) / 1.6)
                if alpha > 2 and vis(sx, sy, size):
                    sprite = vfx.puff(vfx.bucket(size), p["shade"], 1.15)
                    vfx.blit_center(screen, sprite, int(sx), int(sy), alpha)

        # --- огонь молотова ---
        for f in self.fires.values():
            for x, y, vx, vy, age, life, size, ph, tongue in f["flames"]:
                sx, sy = int(x - cam_x), int(y - cam_y)
                if not vis(sx, sy):
                    continue
                t = age / life
                idx = min(len(vfx.FIRE_RAMP) - 1, int(2 + t ** .85 * (len(vfx.FIRE_RAMP) - 3)))
                sz = size * (1 - .5 * t) * (.8 + .2 * math.sin(age * 20 + ph))
                color = vfx.FIRE_RAMP[idx]
                if sz >= 4 and t < .8:
                    vfx.blit_center(screen, vfx.blob(vfx.bucket(sz * 1.2), BODY[min(3, int(t * 4.5) + 1)]),
                                    sx, sy - int(sz * .3), 235 * (1 - t ** 2))
                if tongue and sz >= 4:
                    sprite = self._tongue(vfx.bucket(sz), color)
                    screen.blit(sprite, (sx - sprite.get_width() // 2, sy - sprite.get_height() * 2 // 3),
                                special_flags=pygame.BLEND_RGB_ADD)
                else:
                    vfx.add_glow(screen, sx, sy, sz, color, 1.3)
            for x, y, vx, vy, age, life, size in f["wisps"]:
                t = age / life
                sx, sy = int(x - cam_x), int(y - cam_y)
                alpha = 46 * clamp01(age / .5) * (1 - t)
                sz = size * (.8 + 1.2 * t)
                if alpha > 2 and vis(sx, sy, sz):
                    vfx.blit_center(screen, vfx.puff(vfx.bucket(sz), 58), sx, sy, alpha)
            for x, y, vx, vy, life, age in f["embers"]:
                sx, sy = int(x - cam_x), int(y - cam_y)
                if vis(sx, sy, 10):
                    hot = clamp01(life / 1.0)
                    pygame.draw.circle(screen, (255, int(120 + 110 * hot), int(30 + 60 * hot)), (sx, sy), 1)

        # --- искры взрыва ---
        for x, y, vx, vy, life, total in self.sparks:
            sx, sy = x - cam_x, y - cam_y
            if vis(sx, sy):
                t = life / total
                col = (255, int(90 + 150 * t), int(30 + 80 * t * t))
                pygame.draw.line(screen, col, (sx, sy), (sx - vx * .035, sy - vy * .035), 2 if t > .4 else 1)

        # --- ударная волна ---
        if self.rings:
            self.layer.fill((0, 0, 0, 0))
            for x, y, age, life, rad in self.rings:
                t = age / life
                sx, sy = int(x - cam_x), int(y - cam_y)
                r = int(rad * ease_out(t))
                if r > 2:
                    pygame.draw.circle(self.layer, (255, 235, 200, int(130 * (1 - t))), (sx, sy), r,
                                       max(1, int(7 * (1 - t))))
                    pygame.draw.circle(self.layer, (255, 255, 255, int(60 * (1 - t))), (sx, sy),
                                       max(1, int(r * .93)), max(1, int(3 * (1 - t))))
            screen.blit(self.layer, (0, 0))
