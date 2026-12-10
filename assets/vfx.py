"""Мягкие спрайты для дыма, огня и взрывов (кэшируются, рисуются один раз)."""
import pygame

_cache = {}

# Огонь: от белого жара до тёмно-красных угольков (цвет заодно играет роль «затухания»)
FIRE_RAMP = [(255, 250, 210), (255, 228, 140), (255, 196, 80), (255, 160, 40),
             (240, 122, 24), (214, 88, 14), (180, 60, 10), (140, 42, 8),
             (98, 28, 6), (62, 18, 4), (34, 10, 3), (14, 5, 2)]
SIZES = (4, 6, 8, 11, 14, 18, 23, 29, 36, 45, 56, 70, 88, 110, 140, 180, 230)


def bucket(radius):
    """Ближайший заранее заданный размер спрайта."""
    best = SIZES[0]
    for s in SIZES:
        best = s
        if s >= radius:
            break
    return best


def glow(radius, color, power=1.6):
    """Аддитивный светящийся шар (рисуется с BLEND_RGB_ADD)."""
    key = ("glow", radius, color, power)
    s = _cache.get(key)
    if s is None:
        s = pygame.Surface((radius * 2, radius * 2))
        for i in range(radius, 0, -1):
            k = (1 - i / radius) ** power
            pygame.draw.circle(s, tuple(int(c * k) for c in color), (radius, radius), i)
        s = _cache[key] = s.convert()
    return s


def puff(radius, shade, power=.9):
    """Мягкий полупрозрачный клуб дыма (обычное смешивание, alpha через set_alpha)."""
    key = ("puff", radius, shade, power)
    s = _cache.get(key)
    if s is None:
        s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for i in range(radius, 0, -1):
            k = (1 - i / radius) ** power
            # к краю клуб чуть темнее — получается объём
            tone = shade * (.82 + .18 * (1 - i / radius))
            c = int(max(0, min(255, tone)))
            pygame.draw.circle(s, (c, c, min(255, c + 5), int(255 * k)), (radius, radius), i)
        s = _cache[key] = s.convert_alpha()
    return s


def blob(radius, color, power=.8):
    """Цветной мягкий шарик с альфой (тело пламени и огненного шара)."""
    key = ("blob", radius, color, power)
    s = _cache.get(key)
    if s is None:
        s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for i in range(radius, 0, -1):
            pygame.draw.circle(s, (*color, int(255 * (1 - i / radius) ** power)), (radius, radius), i)
        s = _cache[key] = s.convert_alpha()
    return s


def blit_center(screen, sprite, x, y, alpha=None):
    if alpha is not None:
        if alpha <= 0:
            return
        sprite.set_alpha(min(255, int(alpha)))
    screen.blit(sprite, (x - sprite.get_width() // 2, y - sprite.get_height() // 2))


def add_glow(screen, x, y, radius, color, power=1.6):
    r = bucket(radius)
    s = glow(r, color, power)
    screen.blit(s, (x - r, y - r), special_flags=pygame.BLEND_RGB_ADD)
