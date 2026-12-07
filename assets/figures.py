"""Фигурки бойцов вид сверху: тело, руки, ноги и оружие в руках."""
import math

import pygame

SKIN = (214, 168, 128)
SKIN_DARK = (176, 132, 96)
PANTS = (48, 52, 62)
BOOT = (28, 26, 24)
OUTLINE = (18, 16, 16)
METAL = (62, 66, 74)
METAL_DARK = (32, 34, 38)
WOOD = (146, 92, 46)
OLIVE = (78, 90, 58)

SNIPERS = ("SSG 08", "AWP", "G3SG1", "SCAR-20")
MG = ("M249", "Negev")

NADE_COLOR = {
    "HE-граната": (90, 112, 58),
    "Флешка": (186, 190, 196),
    "Дым": (150, 160, 150),
    "Молотов": (120, 74, 32),
    "Зажигательная": (170, 58, 42),
    "Приманка": (92, 84, 120),
}

W = 96
C = W // 2


def _style(name, category):
    if name in ("Нож",):
        return "knife"
    if name == "Zeus x27":
        return "zeus"
    if name == "Dual Berettas":
        return "dual"
    if category == "Гранаты":
        return "nade"
    if name in SNIPERS:
        return "sniper"
    if name in MG:
        return "mg"
    if category == "Тяжёлое":
        return "shotgun"
    if category == "Пистолеты":
        return "pistol"
    return "rifle"


def _tone(color, alive, flash):
    if not alive:
        g = int(color[0] * .25 + color[1] * .25 + color[2] * .25)
        color = (g, g, g)
    if flash:
        color = tuple(min(255, c + 150) for c in color)
    return color


def _p(x, y):
    return int(C + x), int(C + y)


class Figures:
    def __init__(self):
        self.phase = {}
        self.prev = {}

    def draw(self, screen, who, sx, sy, angle, team, weapon, category,
             alive=True, flash=False, ring=None, aiming=False, armor=False):
        dist = 0.0
        last = self.prev.get(id(who))
        self.prev[id(who)] = (who.x, who.y)
        if last and alive:
            dist = min(12.0, math.hypot(who.x - last[0], who.y - last[1]))
        phase = self.phase.get(id(who), 0.0) + dist * 0.05
        self.phase[id(who)] = phase
        moving = dist > 0.4 and alive
        swing = math.sin(phase) * (3.5 if moving else 0.0)
        style = "dead" if not alive else _style(weapon, category)
        if style == "nade" and aiming:
            style = "nade_aim"

        surf = pygame.Surface((W, W), pygame.SRCALPHA)
        kit = self._colors(team, alive, flash, armor)
        self._shadow(surf)
        self._legs(surf, swing, kit, alive)
        self._torso(surf, kit)
        self._head(surf, kit, armor and alive)
        self._arms_and_gun(surf, style, weapon, kit, swing)

        turned = pygame.transform.rotozoom(surf, -math.degrees(angle), 1)
        screen.blit(turned, turned.get_rect(center=(int(sx), int(sy))))
        if ring and alive:
            pygame.draw.circle(screen, ring, (int(sx), int(sy)), 16, 2)

    def _colors(self, team, alive, flash, armor):
        if team == "T":
            cloth, trim = (164, 119, 70), (104, 93, 61)
            vest, vest_light, accent = (69, 76, 55), (101, 105, 73), (190, 147, 78)
            helmet, glass = (119, 101, 66), (39, 43, 35)
        else:
            cloth, trim = (56, 93, 137), (35, 53, 73)
            vest, vest_light, accent = (35, 48, 59), (58, 73, 84), (127, 164, 181)
            helmet, glass = (49, 81, 111), (25, 36, 44)
        return {
            "cloth": _tone(cloth, alive, flash),
            "trim": _tone(trim, alive, flash),
            "vest": _tone(vest, alive, flash),
            "vest_light": _tone(vest_light, alive, flash),
            "accent": _tone(accent, alive, flash),
            "helmet": _tone(helmet, alive, flash),
            "glass": _tone(glass, alive, flash),
            "pants": _tone(PANTS, alive, flash),
            "boot": _tone(BOOT, alive, flash),
            "skin": _tone(SKIN, alive, flash),
            "skin2": _tone(SKIN_DARK, alive, flash),
            "line": _tone(OUTLINE, alive, flash),
            "team": team,
            "armor": armor and alive,
        }

    def _shadow(self, surf):
        pygame.draw.ellipse(surf, (0, 0, 0, 70), (C - 18, C - 7, 34, 14))

    def _limb(self, surf, a, b, radius, color, line):
        # Обязательно приводим радиус к целому числу для pygame.draw
        r = int(radius)
        pygame.draw.line(surf, line, a, b, r * 2 + 2)
        pygame.draw.circle(surf, line, a, r + 1)
        pygame.draw.circle(surf, line, b, r + 1)
        pygame.draw.line(surf, color, a, b, r * 2)
        pygame.draw.circle(surf, color, a, r)
        pygame.draw.circle(surf, color, b, r)

    def _legs(self, surf, swing, kit, alive):
        hips = ((-4, -3), (-4, 3))
        if alive:
            feet = ((-18 + swing, -2), (-18 - swing, 2))
        else:
            feet = ((-10, -8), (-10, 8))
            
        for hip, foot in zip(hips, feet):
            hx, hy = hip
            fx, fy = foot
            knee = ((hx + fx) / 2, (hy + fy) / 2)
            self._limb(surf, _p(hx, hy), _p(*knee), 3, kit["pants"], kit["line"])
            self._limb(surf, _p(*knee), _p(fx, fy), 2, kit["pants"], kit["line"])
            pygame.draw.circle(surf, kit["boot"], _p(fx, fy), 3)

    def _torso(self, surf, kit):
        body = [_p(12, -5), _p(10, -7), _p(-8, -6), _p(-9, 0), _p(-8, 6), _p(10, 7), _p(12, 5)]
        pygame.draw.polygon(surf, kit["line"], [(x, y) for x, y in _grow(body, 1.05)])
        pygame.draw.polygon(surf, kit["cloth"], body)

        for side in (-1, 1):
            pygame.draw.ellipse(surf, kit["line"], (C + 2, C + side * 5 - 3, 8, 6))
            pygame.draw.ellipse(surf, kit["trim"], (C + 3, C + side * 5 - 2, 6, 4))

        plate = [_p(9, -4), _p(-5, -4), _p(-6, 0), _p(-5, 4), _p(9, 4)]
        pygame.draw.polygon(surf, kit["line"], [(x, y) for x, y in _grow(plate, 1.08)])
        pygame.draw.polygon(surf, kit["vest"], plate)
        pygame.draw.line(surf, kit["vest_light"], _p(6, -2), _p(-2, -2), 1)
        pygame.draw.rect(surf, kit["line"], (C - 4, C + 2, 5, 3), border_radius=1)
        pygame.draw.rect(surf, kit["accent"], (C - 3, C + 3, 3, 1))

    def _head(self, surf, kit, armor):
        center = _p(13, 0)
        if kit["team"] == "T":
            pygame.draw.ellipse(surf, kit["line"], (center[0] - 6, center[1] - 5, 13, 11))
            pygame.draw.ellipse(surf, kit["trim"], (center[0] - 5, center[1] - 4, 11, 9))
            pygame.draw.ellipse(surf, kit["skin"], (center[0] + 1, center[1] - 3, 4, 6))
            pygame.draw.line(surf, kit["accent"], _p(10, -4), _p(15, -4), 1)
        else:
            pygame.draw.ellipse(surf, kit["line"], (center[0] - 7, center[1] - 6, 15, 13))
            pygame.draw.ellipse(surf, kit["helmet"], (center[0] - 6, center[1] - 5, 13, 11))
            pygame.draw.ellipse(surf, kit["glass"], (center[0] + 2, center[1] - 3, 5, 6))
            pygame.draw.line(surf, kit["vest_light"], _p(9, -4), _p(14, -4), 1)
            for side in (-1, 1):
                pygame.draw.circle(surf, kit["line"], _p(11, side * 5), 2)
        if armor:
            pygame.draw.line(surf, kit["accent"], _p(8, 5), _p(12, 5), 1)

    def _hand(self, surf, pos, kit):
        pygame.draw.circle(surf, kit["line"], pos, 3)
        pygame.draw.circle(surf, kit["skin"], pos, 2)

    def _arms_and_gun(self, surf, style, weapon, kit, swing):
        line = kit["line"]
        sleeve = kit["cloth"]
        if style == "dead":
            self._hang(surf, (2, -5), (8, -12), sleeve, line, kit)
            self._hang(surf, (2, 5), (8, 12), sleeve, line, kit)
            return
        if style == "pistol":
            self._hang(surf, (0, -6), (-2, -13 + swing * .2), sleeve, line, kit)
            self._limb(surf, _p(4, 7), _p(16, 11), 2, sleeve, line)
            self._pistol(surf, 15, 9, 12, 0)
            self._hand(surf, _p(16, 12), kit)
        elif style == "dual":
            for side, reach in ((-1, -12), (1, 12)):
                self._limb(surf, _p(3, 6 * side), _p(15, reach), 2, sleeve, line)
                self._pistol(surf, 14, reach - side, 11, 0)
                self._hand(surf, _p(15, reach), kit)
        elif style == "knife":
            self._hang(surf, (0, -6), (-3, -13), sleeve, line, kit)
            self._limb(surf, _p(4, 7), _p(16, 10), 2, sleeve, line)
            pygame.draw.line(surf, (96, 72, 42), _p(14, 10), _p(18, 9), 3)
            pygame.draw.line(surf, (220, 224, 230), _p(18, 9), _p(30, 7), 2)
            self._hand(surf, _p(16, 11), kit)
        elif style == "zeus":
            self._hang(surf, (0, -6), (-3, -13), sleeve, line, kit)
            self._limb(surf, _p(4, 7), _p(15, 11), 2, sleeve, line)
            pygame.draw.line(surf, (230, 190, 40), _p(15, 9), _p(24, 8), 4)
            pygame.draw.line(surf, METAL_DARK, _p(22, 8), _p(26, 8), 2)
            self._hand(surf, _p(15, 12), kit)
        elif style in ("nade", "nade_aim"):
            self._hang(surf, (0, -6), (-2, -13), sleeve, line, kit)
            hand = (-12, -8) if style == "nade_aim" else (15, 11)
            self._limb(surf, _p(4, 7), _p(*hand), 2, sleeve, line)
            self._nade(surf, hand[0] + 3, hand[1] - 2, weapon)
            self._hand(surf, _p(*hand), kit)
        else:
            length, thick, stock = {
                "shotgun": (20, 5, (40, 40, 40)),
                "sniper": (34, 4, METAL_DARK),
                "mg": (30, 5, METAL_DARK),
            }.get(style, (26, 4, METAL_DARK if weapon != "AK-47" else WOOD))
            
            fore_x = min(length - 3, 14 + length * 0.35)
            self._long_gun(surf, length, thick, stock, style == "sniper", style == "mg")
            
            elbow, grip, fore = (7, -8), (9, 12), (fore_x - 4, 8)
            self._limb(surf, _p(1, -6), _p(*elbow), 2, sleeve, line)
            self._limb(surf, _p(*elbow), _p(*fore), 2, sleeve, line)
            self._limb(surf, _p(3, 6), _p(*grip), 2, sleeve, line)
            self._hand(surf, _p(*fore), kit)
            self._hand(surf, _p(*grip), kit)

    def _hang(self, surf, shoulder, hand, sleeve, line, kit):
        self._limb(surf, _p(*shoulder), _p(*hand), 2, sleeve, line)
        self._hand(surf, _p(*hand), kit)

    def _pistol(self, surf, x, y, length, lift):
        pygame.draw.line(surf, METAL_DARK, _p(x, y + 1), _p(x - 1, y + 6), 3)
        pygame.draw.line(surf, METAL, _p(x, y), _p(x + length, y - lift), 3)
        pygame.draw.line(surf, (190, 194, 200), _p(x + 2, y - 1), _p(x + length - 2, y - lift - 1), 1)

    def _long_gun(self, surf, length, thick, stock, scope, box):
        pygame.draw.line(surf, stock, _p(2, 15), _p(10, 12), 5)
        pygame.draw.line(surf, METAL_DARK, _p(8, 11), _p(length, 10), thick)
        pygame.draw.line(surf, (15, 15, 15), _p(length - 1, 10), _p(length + 8, 10), thick - 1)
        
        if box:
            pygame.draw.rect(surf, METAL_DARK, (*_p(10, 12), 10, 8))
        else:
            pygame.draw.line(surf, METAL_DARK, _p(12, 12), _p(13, 18), 3)
            
        if scope:
            pygame.draw.ellipse(surf, (30, 34, 40), (*_p(length * .42, 4), 14, 5))
            pygame.draw.rect(surf, METAL_DARK, (*_p(length * .42 + 4, 2), 6, 2))

    def _nade(self, surf, x, y, name):
        color = NADE_COLOR.get(name, (140, 140, 140))
        if name == "Молотов":
            pygame.draw.rect(surf, color, (*_p(x - 3, y - 5), 6, 9), border_radius=2)
            pygame.draw.circle(surf, (255, 140, 30), _p(x, y - 7), 2)
        else:
            pygame.draw.circle(surf, color, _p(x, y), 4)
            pygame.draw.line(surf, METAL, _p(x, y - 3), _p(x + 3, y - 6), 2)


def _grow(points, scale):
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    return [(cx + (x - cx) * scale, cy + (y - cy) * scale) for x, y in points]