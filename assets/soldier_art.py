"""Собственные модельки бойцов (вид сверху) и их позывные."""
import math
from collections import namedtuple

from gameplay.shop import BY_NAME
from assets.weapon_art import SPECS

Look = namedtuple("Look", "nick head cloth vest accent pack skin")

OUTLINE = (22, 20, 20)
GUN, GUN_LIGHT, LENS = (48, 50, 56), (105, 110, 118), (110, 200, 240)
LIGHT_SKIN, TAN_SKIN, DARK_SKIN = (222, 175, 138), (185, 132, 92), (120, 82, 58)

LOOKS = {
    "T": [
        Look("Барс", "balaclava", (150, 118, 70), (82, 64, 42), (215, 140, 40), "bag", LIGHT_SKIN),
        Look("Шакал", "bandana", (120, 100, 62), (60, 52, 40), (190, 45, 40), "roll", TAN_SKIN),
        Look("Кобра", "cap", (96, 104, 62), (140, 112, 70), (230, 190, 60), "none", DARK_SKIN),
        Look("Ворон", "hood", (62, 58, 56), (126, 84, 46), (230, 120, 40), "bag", LIGHT_SKIN),
        Look("Беркут", "beret", (160, 134, 92), (72, 70, 46), (170, 40, 40), "radio", TAN_SKIN),
        Look("Скорпион", "wrap", (176, 140, 88), (104, 66, 40), (225, 205, 160), "roll", TAN_SKIN),
        Look("Гюрза", "headset", (104, 80, 52), (46, 44, 38), (240, 150, 30), "tube", LIGHT_SKIN),
    ],
    "CT": [
        Look("Сокол", "helmet", (52, 82, 128), (36, 44, 62), (110, 190, 245), "bag", LIGHT_SKIN),
        Look("Гранит", "visor", (44, 58, 86), (60, 70, 82), (80, 150, 235), "radio", TAN_SKIN),
        Look("Север", "cap", (66, 96, 120), (40, 52, 70), (200, 230, 245), "none", LIGHT_SKIN),
        Look("Бастион", "gasmask", (40, 52, 78), (30, 34, 44), (70, 170, 200), "tube", LIGHT_SKIN),
        Look("Вихрь", "beret", (62, 80, 112), (86, 94, 104), (50, 110, 220), "roll", DARK_SKIN),
        Look("Кедр", "headset", (74, 104, 140), (48, 60, 52), (130, 210, 255), "bag", TAN_SKIN),
        Look("Щит", "helmet_nvg", (34, 66, 108), (54, 60, 72), (90, 230, 200), "radio", DARK_SKIN),
    ],
}

SIZE = 64
DETAIL = 6


def shade(color, k):
    return tuple(max(0, min(255, int(c * k))) for c in color)


def circle(color, x, y, r):
    return ("circle", color, (x, y), r)


def poly(color, *points):
    return ("poly", color, list(points))


def oval(color, x, y, rx, ry):
    return poly(color, *[(x + rx * math.cos(i * math.pi / 10), y + ry * math.sin(i * math.pi / 10))
                         for i in range(20)])


def box(color, x, y, w, h):
    return poly(color, (x, y), (x + w, y), (x + w, y + h), (x, y + h))


def limb(color, a, b, width):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1
    ox, oy = -dy / d * width / 2, dx / d * width / 2
    return [poly(color, (a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy),
                 (b[0] - ox, b[1] - oy), (a[0] - ox, a[1] - oy)),
            circle(color, a[0], a[1], width / 2), circle(color, b[0], b[1], width / 2)]


def outlined(shapes, width=1.1):
    """Тёмный контур: те же фигуры, увеличенные от своего центра."""
    result = []
    for kind, color, data, *radius in shapes:
        if kind == "circle":
            result.append(circle(OUTLINE, data[0], data[1], radius[0] + width))
        else:
            cx = sum(p[0] for p in data) / len(data)
            cy = sum(p[1] for p in data) / len(data)
            big = []
            for x, y in data:
                d = math.hypot(x - cx, y - cy) or 1
                big.append((x + (x - cx) / d * width * 1.3, y + (y - cy) / d * width * 1.3))
            result.append(poly(OUTLINE, *big))
    return result + shapes


def weapon_kind(name):
    if name == "Нож":
        return "knife"
    if name == "Zeus x27":
        return "pistol"
    item = BY_NAME.get(name)
    if item is None or item.kind == "grenade":
        return "empty"
    if item.cat == "Пистолеты":
        return "dual" if name == "Dual Berettas" else "pistol"
    if name in ("AWP", "SSG 08", "G3SG1", "SCAR-20"):
        return "sniper"
    if name in ("M249", "Negev"):
        return "lmg"
    return {"ПП": "smg", "Тяжёлое": "shotgun"}.get(item.cat, "rifle")


def weapon_color(name):
    colors = [s[1] for s in SPECS.get(name, []) if s[0] == "poly"]
    for color in colors:
        if max(color) - min(color) > 30:
            return color
    return GUN


def gun_shapes(name):
    kind = weapon_kind(name)
    tint = weapon_color(name)
    if kind == "empty":
        return []
    if kind == "knife":
        return [box(GUN, 10, 7, 7, 3.4), poly((205, 210, 218), (17, 6.8), (27, 8.2), (17, 10.4))]
    if kind == "pistol":
        return [box(tint, 16, -2, 11, 4), box(GUN_LIGHT, 18, -1, 8, 2)]
    if kind == "dual":
        return [box(tint, 15, -8, 11, 3.6), box(GUN_LIGHT, 15, 5, 11, 3.6)]
    length = {"smg": 20, "shotgun": 27, "rifle": 28, "sniper": 36, "lmg": 31}[kind]
    start = 4
    s = [box(shade(tint, .8), start, 1.5, 8, 4.5),
         box(tint, start + 7, 1, length * .5, 4.6),
         box(GUN, start + 7 + length * .5, 2, length * .5 - 5, 2.6)]
    if kind == "sniper":
        s += [box(GUN, 13, -.5, 14, 2.6), circle(LENS, 27, .8, 1.3), box(GUN, start + length, 1.4, 3, 3.8)]
    elif kind == "lmg":
        s += [box((100, 112, 70), 15, 5, 9, 6), box((225, 190, 50), 17, 5, 1.5, 6)]
    elif kind == "shotgun":
        s += [box(GUN_LIGHT, 19, .5, 7, 5.6)]
    else:
        s += [poly(GUN, (16, 5), (20, 5), (22, 11), (18, 11))]
    return s


def head_shapes(look):
    head, skin, accent, cloth = look.head, look.skin, look.accent, look.cloth
    base = [circle(skin, 1, 0, 7)]
    if head in ("helmet", "helmet_nvg", "visor", "gasmask"):
        base = [circle(shade(cloth, 1.15), 0, 0, 8.2), circle(shade(cloth, 1.45), -1.5, -2, 4)]
        base += [box(accent, -7, -1.2, 11, 2.4)]
        if head == "visor":
            base += [poly(LENS, (4, -6), (8.5, -3), (8.5, 3), (4, 6), (6, 0))]
        if head == "helmet_nvg":
            base += [box(GUN, 5, -5, 6, 3.6), box(GUN, 5, 1.4, 6, 3.6),
                     circle(accent, 11, -3.2, 1.4), circle(accent, 11, 3.2, 1.4)]
        if head == "gasmask":
            base += [circle(GUN, 7, 0, 3.8), circle(LENS, 6, -3.4, 1.6), circle(LENS, 6, 3.4, 1.6)]
    elif head == "balaclava":
        base = [circle((38, 36, 36), 0, 0, 7.6), box(skin, 4, -3.5, 2.8, 7), box(accent, -6, -1, 8, 2)]
    elif head == "bandana":
        base += [circle(accent, -.5, 0, 6.8), poly(accent, (-6, -2), (-13, -5), (-10, 0)),
                 poly(accent, (-6, 2), (-12, 6), (-9, 1))]
    elif head == "cap":
        base += [circle(look.vest, -.5, 0, 6.8), poly(look.vest, (4, -5), (11, -3.5), (11, 3.5), (4, 5)),
                 circle(accent, -.5, 0, 2)]
    elif head == "hood":
        base = [circle(shade(cloth, 1.25), -1, 0, 8.6), circle((30, 28, 28), 2.5, 0, 5),
                box(skin, 4.5, -2.5, 2.2, 5)]
    elif head == "beret":
        base += [oval(accent, -1.5, -1.2, 8, 7), circle(shade(accent, .7), -2, -2, 1.5),
                 circle((225, 205, 90), 3, -4, 1.7)]
    elif head == "wrap":
        base = [circle(accent, 0, 0, 8), box(skin, 3.5, -3.2, 3.2, 6.4), box((45, 40, 38), 4.5, -3, 1.4, 6),
                poly(shade(accent, .8), (-6, -4), (-14, -1), (-8, 4))]
    elif head == "headset":
        base += [circle((70, 48, 32), -1, 0, 6.3), box(GUN, -1.5, -8.5, 3, 17),
                 circle(accent, 0, -8, 2.8), circle(accent, 0, 8, 2.8), box(GUN, 2, 6.5, 7, 1.4)]
    return base


def pack_shapes(look):
    c = shade(look.vest, .85)
    if look.pack == "bag":
        return [box(c, -17, -9, 9, 18), box(look.accent, -17, -2, 3, 4)]
    if look.pack == "roll":
        return [box(c, -15, -8, 7, 16), oval(shade(look.cloth, 1.2), -15, 0, 3.6, 12)]
    if look.pack == "radio":
        return [box(c, -16, -7, 8, 11), box(GUN, -22, -6, 8, 1.6), circle(look.accent, -12, -3, 1.8)]
    if look.pack == "tube":
        return [box(c, -14, -8, 6, 16), poly(GUN_LIGHT, (-19, -11), (-15, -13), (-6, 11), (-10, 13))]
    return []


def build(look, weapon):
    """Список фигур: боец смотрит вправо, центр в точке (0, 0)."""
    kind = weapon_kind(weapon)
    if kind in ("pistol", "dual"):
        hands = ((17, 1), (17, -2)) if kind == "pistol" else ((16, 6), (16, -6))
    elif kind == "knife":
        hands = ((12, 8.5), (10, -7))
    elif kind == "empty":
        hands = ((12, 8), (12, -8))
    else:
        hands = ((11, 6), (20, 2))
    shoulders = ((-1, 11), (-1, -11))

    parts = outlined(pack_shapes(look)) if look.pack != "none" else []
    parts += outlined([oval(look.cloth, -2, 0, 8.5, 15)])
    parts += outlined([box(look.vest, -8, -9, 13, 18)], .8)
    parts += [box(shade(look.vest, 1.35), 1, -7.5, 3.5, 4), box(shade(look.vest, 1.35), 1, 3.5, 3.5, 4),
              box(shade(look.vest, .7), -6, -9, 2, 18)]
    gun = gun_shapes(weapon)
    if gun:
        parts += outlined(gun, .8)
    for shoulder, hand in zip(shoulders, hands):
        elbow = ((shoulder[0] + hand[0]) / 2 - 1, (shoulder[1] + hand[1]) / 2 + (3 if shoulder[1] > 0 else -3))
        parts += outlined(limb(look.cloth, shoulder, elbow, 6.5) + limb(shade(look.cloth, .85), elbow, hand, 5.5), .9)
        parts += outlined([circle((52, 48, 44), hand[0], hand[1], 3)], .8)
    parts += outlined([circle(shade(look.vest, 1.15), -1, 11.5, 4.2), circle(shade(look.vest, 1.15), -1, -11.5, 4.2)], .8)
    parts += [box(look.accent, -3, 10.4, 5, 2.4), box(look.accent, -3, -12.8, 5, 2.4)]
    parts += outlined(head_shapes(look))
    return parts


_cache = {}


def _surface(look, weapon):
    import pygame

    big = pygame.Surface((SIZE * DETAIL, SIZE * DETAIL), pygame.SRCALPHA)

    def at(point):
        return (point[0] + SIZE / 2) * DETAIL, (point[1] + SIZE / 2) * DETAIL

    for kind, color, data, *radius in build(look, weapon):
        if kind == "circle":
            pygame.draw.circle(big, color, at(data), radius[0] * DETAIL)
        else:
            pygame.draw.polygon(big, color, [at(p) for p in data])
    return pygame.transform.smoothscale(big, (SIZE * 2, SIZE * 2))


def draw_soldier(screen, look, weapon, x, y, angle, hit=False):
    """Рисует бойца с тенью; угол кэшируется с шагом 5 градусов."""
    import pygame

    step = round(math.degrees(angle) / 5) % 72
    key = (look.nick, weapon, step)
    image = _cache.get(key)
    if image is None:
        base = _cache.get((look.nick, weapon))
        if base is None:
            base = _cache[(look.nick, weapon)] = _surface(look, weapon)
        rotated = pygame.transform.rotate(base, -step * 5)
        size = tuple(max(1, round(dimension * .5)) for dimension in rotated.get_size())
        image = _cache[key] = pygame.transform.scale(rotated, size).convert_alpha()
    shadow = _cache.get("shadow")
    if shadow is None:
        shadow = _cache["shadow"] = pygame.Surface((34, 34), pygame.SRCALPHA)
        pygame.draw.circle(shadow, (0, 0, 0, 80), (17, 17), 15)
    screen.blit(shadow, (x - 14, y - 13))
    if hit:
        image = image.copy()
        image.fill((140, 140, 140), special_flags=pygame.BLEND_RGB_ADD)
    screen.blit(image, image.get_rect(center=(x, y)))
