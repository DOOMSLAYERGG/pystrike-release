"""Главное меню: живой фон, выбор карты и экран подбора игроков."""
import math
import random

import pygame

from assets.fonts import fit_text, get_font
from gameplay.matchmaking import Matchmaking
from ui.hud import Crosshair, Hud, HudState
from settings.settings import COLORS, RANGES, WINDOW_MODES, color_from_hue, hue_of
from assets.soldier_art import LOOKS, draw_soldier
from assets.weapon_art import sprite

TITLE = "PYSTRIKE"
MAP_NAME = "Пыльный город"
CARDS = [(MAP_NAME, (214, 150, 70), True), ("Порт", (60, 130, 170), False), ("Метель", (120, 150, 190), False),
         ("Завод", (160, 90, 60), False), ("Оазис", (80, 150, 100), False)]
WHITE, GRAY, GOLD, GREEN = (238, 238, 238), (140, 144, 152), (240, 184, 70), (100, 220, 120)
DIM = (112, 124, 140)
PANEL, PANEL_HEAD, EDGE = (24, 32, 46, 226), (40, 54, 74), (8, 10, 16)
BUTTON_GREEN = (84, 150, 44)
TABS = [("video", "ВИДЕО"), ("hud", "ХУД"), ("cross", "ПРИЦЕЛ")]
FOCUS = (560, 272)   # центр точки A на первой карте: здесь снят предпросмотр
BANNER_FOCI = ((.32, .20), (.50, .20), (.68, .38), (.68, .68), (.50, .80), (.32, .58))
BANNER_HOLD_SECONDS = 6.0
BANNER_FADE_SECONDS = 1.6
NAV = [("home", None), ("profile", "ПРОФИЛЬ"), ("play", "ИГРАТЬ"), ("options", "ОПЦИИ"), ("quit", None)]
NAV_WIDTHS = {"home": 90, "profile": 150, "play": 230, "options": 230, "quit": 90}

# Новости и список изменений. ("p", текст) — абзац, ("h", текст) — подзаголовок, ("li", текст) — пункт.
NEWS = [
    {"tag": "ОБНОВЛЕНИЕ", "date": "2026.12.01", "title": "Новое главное меню", "blocks": [
        ("p", "Главное меню полностью переработано. Теперь оно выглядит как в классических тактических "
              "шутерах середины 2010-х: тёмные панели на матовом фоне и верхняя панель навигации."),
        ("h", "Что нового"),
        ("li", "Игра получила название PYSTRIKE."),
        ("li", "Верхняя панель навигации: «Домой», «Профиль», «Играть», «Выход»."),
        ("li", "Профиль игрока: настройка никнейма и аватара, статистика раундов и любимого оружия."),
        ("li", "Новый выбор карты: плитки с картинками, ожидание подбора и отметка выбранной карты."),
        ("li", "Баннер с картой «Пыльный город» и быстрая кнопка «Играть»."),
        ("li", "Новости и список изменений, который вы сейчас читаете. Листайте стрелками, "
               "прокручивайте колесом мыши."),
        ("h", "Улучшения"),
        ("li", "Матовый фон с мягкой виньеткой вместо тёмной заливки."),
        ("li", "Новый худ в бою: счёт и таймер сверху, здоровье и броня слева, патроны и оружие справа, "
               "радар в рамке, убийства в виде аккуратных плашек."),
        ("li", "Раздел «Опции»: режим окна (оконный, полноэкранное окно, полноэкранный)."),
        ("li", "Настройка худа: размер, цвет и прозрачность с предпросмотром на первой карте."),
        ("li", "Настройка прицела: толщина, длина, зазор, точка, контур, Т-образный вид и разброс "
               "при стрельбе — тоже с предпросмотром."),
        ("li", "Во время игры системная мышь скрыта: остаётся только ваш прицел."),
        ("li", "Подсветка кнопок и панелей при наведении."),
        ("li", "Интерфейс масштабируется под размер окна."),
        ("li", "Клавиша Esc по-прежнему возвращает на шаг назад."),
    ]},
    {"tag": "РАНЕЕ", "date": "", "title": "Режим 7 на 7 с ботами", "blocks": [
        ("p", "Соревновательный режим на карте «Пыльный город»: две команды по семь игроков, "
              "где недостающих бойцов заменяют боты."),
        ("h", "Что есть в игре"),
        ("li", "Закладка и обезвреживание бомбы."),
        ("li", "Магазин оружия: клавиша B во время закупки."),
        ("li", "Гранаты и предпросмотр броска."),
        ("li", "Подбор матча: ожидание игроков и экран «Матч найден»."),
    ]},
]


class MainMenu:
    def __init__(self, size, world, settings, profile):
        self.w, self.h = size
        self.world = world
        self.settings = settings
        self.profile_data = profile
        self.tab = "video"
        self.sliders = {}
        self.dragging = None
        self.hud, self.crosshair = Hud(), Crosshair()
        self.state = "main"
        self.editing_name = False
        self.name_input = ""
        self.time = 0.0
        self.search = None
        self.buttons = {}
        k = min(self.h / 720, self.w / 1280)
        self.big = get_font(int(64 * k), bold=True)
        self.mid = get_font(int(28 * k), bold=True)
        self.small = get_font(int(19 * k))
        self.k = k
        self.nav_font = get_font(max(10, int(21 * k)), bold=True)
        self.head = get_font(max(10, int(19 * k)), bold=True)
        self.title = get_font(max(10, int(28 * k)), bold=True)
        self.body = get_font(max(10, int(16 * k)))
        self.note = get_font(max(10, int(13 * k)))
        self.news_index = 0
        self.scroll = 0.0
        self.view_height = 0
        self.veil = pygame.Surface(size).convert()
        self.veil.fill((10, 12, 20))
        self.veil.set_alpha(165)
        width = 420
        self.preview = pygame.transform.smoothscale(
            world, (int(width * k), int(width * k * world.get_height() / world.get_width())))
        self.dust = [[random.uniform(0, self.w), random.uniform(0, self.h), random.uniform(8, 40),
                      random.uniform(-6, 6), 0.0, 0.0] for _ in range(90)]
        self.tracers = []
        self.waves = []
        tiny = pygame.transform.smoothscale(world, (48, 27))
        self.blurred = pygame.transform.smoothscale(tiny, size)
        self.frost = pygame.Surface(size).convert()
        self.frost.fill((92, 122, 160))
        self.frost.set_alpha(165)
        self.shadows = {}
        self.washes = {}
        self.backdrop = self.make_backdrop(size)
        self.nav_bar = self.make_nav(size)
        banner_size = (int(490 * k), int(124 * k))
        self.banner_frames = [self.make_banner(*banner_size, focus=focus) for focus in BANNER_FOCI]
        self.banner_frame_index = 0
        self.banner_frame_time = 0.0
        self.soon_art = self.card_art(1, (int(238 * k), int(124 * k)), world)
        self.avatar = self.make_avatar(int(96 * k))
        self.profile_message = profile.load_error
        if profile.avatar_path:
            self.load_avatar(profile.avatar_path)
        self.tile = (int(197 * k), int(190 * k))
        self.pictures = [self.make_banner(*self.tile, shade=False) if CARDS[i][2] else
                         self.card_art(i, self.tile, world) for i in range(len(CARDS))]
        self.articles = [self.make_article(entry, int(960 * k)) for entry in NEWS]
        self.build_previews()

    def card_art(self, index, size, world):
        """Своя картинка карты: фрагмент нашей карты или нарисованный силуэт."""
        w, h = size
        _, tone, ready = CARDS[index]
        if ready:
            crop = pygame.Rect(world.get_width() // 4, 0, int(world.get_height() * w / h), world.get_height())
            art = pygame.transform.smoothscale(world.subsurface(crop), size)
        else:
            art = pygame.Surface(size)
            for y in range(h):
                t = y / h
                art.fill([int(c * (1.1 - t * .8)) for c in tone], (0, y, w, 1))
            rnd = random.Random(index * 11)
            x = 0
            while x < w:
                width, height = rnd.randint(w // 8, w // 4), rnd.randint(h // 6, h // 2)
                pygame.draw.rect(art, [c // 4 for c in tone], (x, h - height, width, height))
                x += width
        shade = pygame.Surface((w, h // 3), pygame.SRCALPHA)
        for y in range(h // 3):
            shade.fill((0, 0, 0, int(210 * y / (h // 3))), (0, y, w, 1))
        art.blit(shade, (0, h - h // 3))
        return art

    def emblem(self, screen, index, x, y, scale=1.0):
        """Собственный круглый значок карты."""
        k = self.k * scale
        _, tone, _ = CARDS[index]
        pygame.draw.circle(screen, (22, 26, 36), (x, y), int(46 * k))
        pygame.draw.circle(screen, tone, (x, y), int(41 * k), max(2, int(5 * k)))

        def at(*points):
            return [(x + px * k, y + py * k) for px, py in points]

        shapes = [
            [at((-24, 16), (-24, -2), (-12, -2), (-12, -14), (2, -14), (2, 4), (12, -6), (24, 4), (24, 16))],
            [at((-24, 8), (24, 8), (14, 20), (-14, 20)), at((-2, 4), (-2, -24), (18, 4))],
            [at((0, -26), (7, -7), (26, 0), (7, 7), (0, 26), (-7, 7), (-26, 0), (-7, -7))],
            [at((-24, 18), (-24, -4), (-10, 6), (-10, -4), (4, 6), (12, 6), (12, -24), (22, -24), (22, 18))],
            [at((-3, 22), (0, -4), (6, -4), (5, 22)), at((2, -6), (-22, -2), (-8, -18)),
             at((2, -6), (26, -2), (12, -18)), at((2, -6), (-6, -26), (12, -24))],
        ]
        for shape in shapes[index]:
            pygame.draw.polygon(screen, WHITE, shape)

    # ------------------------------------------------------------------ заготовки (рисуются один раз)
    def make_backdrop(self, size):
        """Матовый сине-серый фон с мягким светом сверху, виньеткой и еле заметным знаком."""
        w, h = size
        k = self.k
        back = self.blurred.copy()
        wash = pygame.Surface(size)
        wash.fill((86, 112, 146))
        wash.set_alpha(200)
        back.blit(wash, (0, 0))
        tiny = pygame.Surface((80, 45), pygame.SRCALPHA)
        for y in range(45):
            for x in range(80):
                dx, dy = (x - 39.5) / 40, (y - 22) / 24
                edge = max(0.0, math.hypot(dx, dy) - .55)
                glow = max(0.0, 1 - math.hypot(dx * .8, (y - 4) / 26))
                tiny.set_at((x, y), (0, 0, 0, min(190, int(edge * 230))) if edge > glow * .6 else
                            (255, 255, 255, int(glow * 62)))
        back.blit(pygame.transform.smoothscale(tiny, size), (0, 0))
        mark = pygame.Surface(size, pygame.SRCALPHA)
        cx, cy = int(w * .27), int(h * .62)
        for radius, width in ((340, 4), (306, 2)):
            pygame.draw.circle(mark, (255, 255, 255, 14), (cx, cy), int(radius * k), max(1, int(width * k)))
        star = []
        for i in range(16):
            angle = math.pi * i / 8 - math.pi / 2
            radius = (270 if i % 2 == 0 else 120) * k
            star.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
        pygame.draw.polygon(mark, (255, 255, 255, 12), star)
        back.blit(mark, (0, 0))
        return back

    def make_nav(self, size):
        bar = pygame.Surface((size[0], int(56 * self.k)))
        height = bar.get_height()
        for y in range(height):
            t = y / height
            bar.fill((int(62 - 30 * t), int(80 - 36 * t), int(106 - 46 * t)), (0, y, size[0], 1))
        pygame.draw.line(bar, (120, 142, 172), (0, 0), (size[0], 0))
        pygame.draw.line(bar, EDGE, (0, height - 1), (size[0], height - 1), 2)
        return bar

    def make_banner(self, width, height, shade=True, focus=(.5, .5)):
        """Широкая картинка баннера: кусок нашей карты, затемнённый слева под текст."""
        crop_w = min(self.world.get_width(), int(self.world.get_height() * width / height))
        crop_w = min(crop_w, int(self.world.get_width() * .6))
        crop = pygame.Rect(0, 0, crop_w, int(crop_w * height / width))
        crop.height = min(crop.height, self.world.get_height())
        crop.center = (int(self.world.get_width() * focus[0]), int(self.world.get_height() * focus[1]))
        art = pygame.transform.smoothscale(self.world.subsurface(crop.clamp(self.world.get_rect())), (width, height))
        if shade:
            veil = pygame.Surface((width, height), pygame.SRCALPHA)
            for x in range(width):
                veil.fill((10, 14, 22, max(0, int(235 * (1 - x / (width * .78))))), (x, 0, 1, height))
            art.blit(veil, (0, 0))
        return art

    def make_avatar(self, size):
        """Аватар PYS на том же матовом фоне, что и главное меню."""
        face = pygame.transform.smoothscale(self.backdrop, (size, size))
        shade = pygame.Surface((size, size), pygame.SRCALPHA)
        shade.fill((8, 14, 24, 72))
        face.blit(shade, (0, 0))
        pygame.draw.circle(face, (255, 255, 255, 35), (size // 2, size // 2), int(size * .43), max(1, int(size * .025)))
        mark = get_font(max(12, int(size * .31)), bold=True).render("PYS", True, GOLD)
        face.blit(mark, mark.get_rect(center=(size // 2, size // 2)))
        return face

    def load_avatar(self, path):
        try:
            source = pygame.image.load(path).convert_alpha()
        except (OSError, pygame.error) as exc:
            self.profile_message = f"Не удалось открыть аватар: {exc}"
            return False
        size = self.avatar.get_width()
        scale = max(size / source.get_width(), size / source.get_height())
        fitted = pygame.transform.smoothscale(
            source, (int(source.get_width() * scale), int(source.get_height() * scale)))
        crop = pygame.Rect((fitted.get_width() - size) // 2, (fitted.get_height() - size) // 2, size, size)
        self.avatar = fitted.subsurface(crop).copy()
        self.profile_message = ""
        return True

    def wrap(self, font, value, width):
        lines, line = [], ""
        for word in value.split():
            trial = f"{line} {word}".strip()
            if line and font.size(trial)[0] > width:
                lines.append(line)
                line = word
            else:
                line = trial
        return lines + [line] if line else lines

    def make_article(self, entry, width):
        """Статья новостей одной картинкой: потом её только прокручивают."""
        k = self.k
        gap = int(14 * k)
        line_gap = max(2, int(4 * k))
        rows = []
        if entry["date"]:
            rows.append((self.note, GRAY, f'{entry["date"]}  ·  {entry["tag"]}', 0, 0))
        else:
            rows.append((self.note, GRAY, entry["tag"], 0, 0))
        rows.append((self.title, WHITE, entry["title"], 0, int(4 * k)))
        for kind, value in entry["blocks"]:
            if kind == "p":
                rows += [(self.body, (205, 212, 222), line, 0, gap if i == 0 else 0)
                         for i, line in enumerate(self.wrap(self.body, value, width))]
            elif kind == "h":
                rows.append((self.head, GOLD, value, 0, int(24 * k)))
            else:
                indent = int(22 * k)
                for i, line in enumerate(self.wrap(self.body, value, width - indent)):
                    rows.append((self.body, (205, 212, 222), line, indent, int(10 * k) if i == 0 else 0, i == 0))
        rendered_rows = [(row, row[0].render(row[2], True, row[1])) for row in rows]
        total = (sum(label.get_height() + row[4] for row, label in rendered_rows)
                 + line_gap * max(0, len(rendered_rows) - 1) + int(10 * k))
        page = pygame.Surface((width, total), pygame.SRCALPHA)
        y = 0
        for index, (row, label) in enumerate(rendered_rows):
            font, color, value, x, before = row[:5]
            y += before
            if len(row) > 5 and row[5]:
                pygame.draw.rect(page, GOLD, (int(6 * k), y + label.get_height() // 2 - int(3 * k),
                                              int(6 * k), int(6 * k)))
            page.blit(label, (x, y))
            y += label.get_height()
            if index + 1 < len(rendered_rows):
                y += line_gap
        return page

    # ------------------------------------------------------------------ строительные блоки
    def panel(self, screen, rect):
        """Тёмная полупрозрачная панель с мягкой тенью."""
        size = rect.size
        if size not in self.shadows:
            margin = 10
            layer = pygame.Surface((size[0] + margin * 2, size[1] + margin * 2), pygame.SRCALPHA)
            for i in range(margin, 0, -1):
                pygame.draw.rect(layer, (0, 0, 0, 9 + (margin - i) * 2),
                                 (margin - i, margin - i + 3, size[0] + i * 2, size[1] + i * 2))
            body = pygame.Surface(size, pygame.SRCALPHA)
            body.fill(PANEL)
            pygame.draw.line(body, (255, 255, 255, 26), (0, 0), (size[0], 0))
            pygame.draw.rect(body, EDGE, (0, 0, size[0], size[1]), 1)
            layer.blit(body, (margin, margin))
            self.shadows[size] = layer
        screen.blit(self.shadows[size], (rect.x - 10, rect.y - 10))

    def header(self, screen, rect, label):
        pygame.draw.rect(screen, PANEL_HEAD, rect)
        pygame.draw.line(screen, (88, 110, 140), rect.topleft, rect.topright)
        pygame.draw.line(screen, EDGE, rect.bottomleft, rect.bottomright)
        self.text(screen, self.head, label, rect.x + int(16 * self.k), rect.centery - self.head.get_height() // 2)

    def wash(self, screen, rect, color):
        """Полупрозрачная заливка (подсветка при наведении)."""
        key = (rect.size, color)
        if key not in self.washes:
            layer = pygame.Surface(rect.size, pygame.SRCALPHA)
            layer.fill(color)
            self.washes[key] = layer
        screen.blit(self.washes[key], rect.topleft)

    def flat_button(self, screen, name, label, rect, color, font=None):
        font = font or self.note
        hovered = rect.collidepoint(pygame.mouse.get_pos())
        fill = tuple(min(255, c + 26) for c in color) if hovered else color
        pygame.draw.rect(screen, fill, rect)
        pygame.draw.rect(screen, (255, 255, 255) if hovered else (30, 60, 20), rect, 1)
        self.text(screen, font, label, rect.centerx, rect.centery - font.get_height() // 2, center=True)
        self.buttons[name] = rect

    def tooltip(self, screen, mouse, value):
        k = self.k
        box = pygame.Rect(mouse[0] + 14, mouse[1] + 14, self.note.size(value)[0] + int(20 * k), int(30 * k))
        box.clamp_ip(screen.get_rect())
        pygame.draw.rect(screen, (14, 16, 22), box)
        pygame.draw.rect(screen, (90, 98, 118), box, 1)
        self.text(screen, self.note, value, box.x + int(10 * k), box.centery - self.note.get_height() // 2)

    def particles(self, screen):
        for dx, dy, speed, _, _, _ in self.dust:
            pygame.draw.circle(screen, (235, 240, 250), (dx, dy), 2 if speed > 26 else 1)
        for wx, wy, age in self.waves:
            pygame.draw.circle(screen, GOLD, (wx, wy), 10 + age * 260, 2)

    # ------------------------------------------------------------------ главный экран
    def main_screen(self, screen):
        mouse = pygame.mouse.get_pos()
        screen.blit(self.backdrop, (0, 0))
        self.particles(screen)
        tip = self.navbar(screen, mouse)
        k = self.k
        ox = max(0, (self.w - int(1280 * k)) // 2)
        oy = max(0, (self.h - int(720 * k)) // 2)

        def box(x, y, w, h):
            return pygame.Rect(ox + int(x * k), oy + int(y * k), int(w * k), int(h * k))

        self.profile(screen, box(100, 96, 330, 124))
        self.banner(screen, box(446, 96, 734, 124))
        self.news(screen, box(100, 232, 1080, 432), mouse)
        if tip:
            self.tooltip(screen, mouse, tip)

    def navbar(self, screen, mouse):
        """Верхняя панель. Возвращает подсказку для недоступного раздела под курсором."""
        k = self.k
        screen.blit(self.nav_bar, (0, 0))
        height = self.nav_bar.get_height()
        self.text(screen, self.note, TITLE, int(22 * k), height // 2 - self.note.get_height() // 2, GOLD)
        total = sum(int(NAV_WIDTHS[name] * k) for name, _ in NAV)
        x, tip = (self.w - total) // 2, ""
        for name, label in NAV:
            rect = pygame.Rect(x, 0, int(NAV_WIDTHS[name] * k), height)
            x = rect.right
            ready = True
            hovered = rect.collidepoint(mouse)
            if (name == "home" and self.state == "main" or name == "profile" and self.state == "profile" or
                    name == "play" and self.state == "maps" or name == "options" and self.state == "options"):
                self.wash(screen, rect, (255, 255, 255, 30))
            elif hovered and ready:
                self.wash(screen, rect, (255, 255, 255, 38))
            pygame.draw.line(screen, EDGE, rect.topleft, rect.bottomleft, 2)
            pygame.draw.line(screen, (96, 120, 150), (rect.x + 2, 2), (rect.x + 2, height - 4), 1)
            color = WHITE if ready else DIM
            cx, cy, r = rect.centerx, rect.centery, 13 * k
            if name == "home":
                pygame.draw.polygon(screen, color, [(cx - r, cy - r * .1), (cx, cy - r), (cx + r, cy - r * .1)])
                pygame.draw.rect(screen, color, (cx - r * .68, cy - r * .1, r * 1.36, r * 1.05))
                pygame.draw.rect(screen, (46, 60, 82), (cx - r * .2, cy + r * .3, r * .4, r * .65))
            elif name == "quit":
                pygame.draw.circle(screen, color, (cx, cy + 1), int(r * .82), max(2, int(3 * k)))
                pygame.draw.line(screen, color, (cx, cy - r), (cx, cy), max(2, int(3 * k)))
            else:
                self.text(screen, self.nav_font, label, cx, cy - self.nav_font.get_height() // 2, color, center=True)
            if name == "play" and hovered:
                pygame.draw.rect(screen, GOLD, (rect.x, height - int(4 * k), rect.w, int(4 * k)))
            if ready and (name != "home" or self.state != "main"):
                self.buttons[{"home": "back"}.get(name, name)] = rect
            elif not ready and hovered:
                tip = "Скоро"
        pygame.draw.line(screen, EDGE, (x, 0), (x, height), 2)
        return tip

    def profile(self, screen, rect):
        k = self.k
        self.panel(screen, rect)
        pic = pygame.Rect(rect.x + int(14 * k), rect.y + int(14 * k), self.avatar.get_width(), self.avatar.get_height())
        screen.blit(self.avatar, pic)
        pygame.draw.rect(screen, EDGE, pic, 2)
        medal = (pic.x + int(4 * k), pic.y + int(4 * k))
        pygame.draw.circle(screen, (96, 74, 24), medal, int(17 * k))
        pygame.draw.circle(screen, GOLD, medal, int(14 * k), max(2, int(3 * k)))
        self.text(screen, self.note, "1", medal[0], medal[1] - self.note.get_height() // 2, GOLD, center=True)
        x = pic.right + int(16 * k)
        name = fit_text(self.title, self.profile_data.nickname, rect.right - x - int(16 * k))
        self.text(screen, self.title, name, x, rect.y + int(12 * k))
        mark = (x + int(9 * k), rect.y + int(66 * k))
        pygame.draw.lines(screen, GOLD, False, [(mark[0] - 8 * k, mark[1] + 4 * k), (mark[0], mark[1] - 4 * k),
                                                (mark[0] + 8 * k, mark[1] + 4 * k)], max(2, int(3 * k)))
        self.text(screen, self.body, "Игрок", x + int(26 * k), rect.y + int(55 * k), GOLD)
        self.text(screen, self.note, f"Убийств: {self.profile_data.kills}", x + int(94 * k), rect.y + int(58 * k), GRAY)
        bar = pygame.Rect(x, rect.y + int(92 * k), rect.right - x - int(16 * k), int(8 * k))
        pygame.draw.rect(screen, (14, 18, 26), bar)
        progress = min(1.0, self.profile_data.rounds_won / max(1, self.profile_data.rounds))
        pygame.draw.rect(screen, (80, 150, 220), (bar.x, bar.y, int(bar.w * progress), bar.h))
        pygame.draw.rect(screen, (70, 86, 110), bar, 1)
        progress_text = f"Победы: {self.profile_data.rounds_won}/{self.profile_data.rounds}"
        self.text(screen, self.note, progress_text, bar.right - self.note.size(progress_text)[0],
                  bar.y - int(18 * k), GRAY)

    def banner(self, screen, rect):
        k = self.k
        self.panel(screen, rect)
        frame = self.banner_frames[self.banner_frame_index]
        main = pygame.Rect(rect.x, rect.y, frame.get_width(), rect.h)
        screen.blit(frame, main)
        fade = max(0.0, min(1.0, (self.banner_frame_time - BANNER_HOLD_SECONDS) / BANNER_FADE_SECONDS))
        if fade:
            next_frame = self.banner_frames[(self.banner_frame_index + 1) % len(self.banner_frames)]
            next_frame.set_alpha(int(255 * fade))
            screen.blit(next_frame, main)
            next_frame.set_alpha(None)
        pygame.draw.rect(screen, EDGE, main, 1)
        left = main.x + int(20 * k)
        self.text(screen, self.note, "СЕЙЧАС ДОСТУПНА", left, main.y + int(14 * k), GOLD)
        self.text(screen, self.title, MAP_NAME, left, main.y + int(32 * k))
        self.text(screen, self.note, "Соревновательный  ·  7 на 7  ·  закладка бомбы", left, main.y + int(66 * k),
                  (200, 208, 220))
        self.flat_button(screen, "play_banner", "ИГРАТЬ", pygame.Rect(left, main.bottom - int(36 * k), int(120 * k),
                                                                    int(26 * k)), BUTTON_GREEN)
        side = pygame.Rect(main.right + int(6 * k), rect.y, rect.right - main.right - int(6 * k), rect.h)
        screen.blit(self.soon_art, side)
        self.wash(screen, side, (10, 14, 22, 120))
        pygame.draw.rect(screen, EDGE, side, 1)
        self.text(screen, self.head, "Порт", side.x + int(16 * k), side.y + int(16 * k), (210, 216, 226))
        self.text(screen, self.note, "карта в разработке", side.x + int(16 * k), side.bottom - int(30 * k), GRAY)

    def news(self, screen, rect, mouse):
        k = self.k
        self.panel(screen, rect)
        head = pygame.Rect(rect.x, rect.y, rect.w, int(44 * k))
        self.header(screen, head, "Новости")
        size = int(28 * k)
        for step, name, edge in ((1, "news_next", head.right - int(14 * k) - size),
                                 (-1, "news_prev", head.right - int(14 * k) - size * 3 - int(40 * k))):
            arrow = pygame.Rect(edge, head.centery - size // 2, size, size)
            hovered = arrow.collidepoint(mouse)
            c, m = arrow.centerx, arrow.centery
            pygame.draw.polygon(screen, WHITE if hovered else (150, 170, 196),
                                [(c - step * 5 * k, m - 8 * k), (c + step * 5 * k, m), (c - step * 5 * k, m + 8 * k)])
            self.buttons[name] = arrow
        self.text(screen, self.note, f"{self.news_index + 1} / {len(NEWS)}",
                  head.right - int(14 * k) - size * 2 - int(20 * k), head.centery - self.note.get_height() // 2,
                  GRAY, center=True)
        page = pygame.Rect(rect.x + int(16 * k), head.bottom + int(12 * k), rect.w - int(32 * k),
                           rect.bottom - head.bottom - int(28 * k))
        pygame.draw.rect(screen, (16, 22, 32), page)
        pygame.draw.rect(screen, EDGE, page, 1)
        pygame.draw.line(screen, (46, 60, 82), (page.x + 1, page.y + 1), (page.right - 2, page.y + 1))
        article = self.articles[self.news_index]
        view = pygame.Rect(page.x + int(28 * k), page.y + int(16 * k), article.get_width(), page.h - int(32 * k))
        self.view_height = view.h
        self.scroll = max(0.0, min(self.scroll, article.get_height() - view.h))
        screen.set_clip(view)
        screen.blit(article, (view.x, view.y - int(self.scroll)))
        screen.set_clip(None)
        if article.get_height() > view.h:
            track = pygame.Rect(page.right - int(12 * k), page.y + int(8 * k), int(5 * k), page.h - int(16 * k))
            pygame.draw.rect(screen, (30, 40, 56), track)
            thumb = max(int(30 * k), int(track.h * view.h / article.get_height()))
            top = track.y + int((track.h - thumb) * self.scroll / (article.get_height() - view.h))
            pygame.draw.rect(screen, (120, 142, 172), (track.x, top, track.w, thumb))

    def wheel(self, amount):
        """Колесо мыши листает новости на главном экране."""
        if self.state == "main":
            self.scroll = max(0.0, self.scroll - amount * 44 * self.k)

    # ------------------------------------------------------------------ настройки
    def make_scene(self, crop_w, crop_h, spots):
        """Кусок первой карты (точка A) с солдатами: фон для предпросмотра."""
        rect = pygame.Rect(0, 0, int(crop_w), int(crop_h))
        rect.center = FOCUS
        rect.clamp_ip(self.world.get_rect())
        scene = self.world.subsurface(rect).copy()
        for look, weapon, fx, fy, angle in spots:
            draw_soldier(scene, look, weapon, crop_w * fx, crop_h * fy, angle)
        return scene

    def build_previews(self):
        k = self.k
        pw = int(576 * k)
        ph = int(pw * self.h / self.w)
        if ph > int(330 * k):
            ph = int(330 * k)
            pw = int(ph * self.w / self.h)
        self.pv = (pw, ph)
        zoom = max(1.0, round(self.h / 540 * 2) / 2)
        cw, ch = self.w / zoom, self.h / zoom
        spots = [(LOOKS["T"][0], "AK-47", .5, .5, 0.0), (LOOKS["CT"][0], "M4A4", .75, .4, math.pi),
                 (LOOKS["T"][1], "Glock-18", .38, .72, -.3)]
        self.hud_bg = pygame.transform.smoothscale(self.make_scene(cw, ch, spots), (pw, ph))
        cw, ch = pw / zoom, ph / zoom
        spots = [(LOOKS["T"][0], "AK-47", .3, .58, 0.0), (LOOKS["CT"][0], "M4A4", .76, .42, math.pi)]
        self.cross_bg = pygame.transform.scale(self.make_scene(cw, ch, spots), (pw, ph))
        self.hud_layer = pygame.Surface((pw, ph), pygame.SRCALPHA)
        self.radar_cache = (0, None)
        nicks = [look.nick for look in LOOKS["CT"]]
        mates = [look.nick for look in LOOKS["T"]]
        self.demo = HudState(
            team="T", hp=100, armor=100, money=4750, weapon="AK-47", clip=(24, 90), icon=sprite("AK-47", 1.4),
            slots=[(1, ["AK-47"], 0), (2, ["Glock-18"], -1), (3, ["Нож"], -1), (4, ["Дым"], -1)],
            timer_text="1:24", round_label="РАУНД 12", score=(7, 5), alive=(4, 5), area="Точка A",
            feed=[(mates[0], "T", "AK-47", nicks[1], "CT", True), (nicks[2], "CT", "M4A4", mates[2], "T", False)])
        rainbow = pygame.Surface((int(300 * k), max(4, int(10 * k))))
        for x in range(rainbow.get_width()):
            rainbow.fill(color_from_hue(x / rainbow.get_width()), (x, 0, 1, rainbow.get_height()))
        self.rainbow = rainbow

    def slider(self, screen, x, y, label, key, fmt, width=260):
        k = self.k
        low, high = RANGES[key]
        value = getattr(self.settings, key)
        self.text(screen, self.body, label, x, y, (210, 218, 230))
        track = pygame.Rect(x + int(170 * k), y + int(8 * k), int(width * k), max(4, int(6 * k)))
        part = (value - low) / (high - low)
        pygame.draw.rect(screen, (14, 18, 26), track)
        pygame.draw.rect(screen, (100, 160, 230), (track.x, track.y, int(track.w * part), track.h))
        knob = (track.x + int(track.w * part), track.centery)
        pygame.draw.circle(screen, EDGE, knob, int(10 * k))
        pygame.draw.circle(screen, WHITE, knob, int(8 * k))
        self.text(screen, self.body, fmt(value), track.right + int(16 * k), y, GOLD)
        self.sliders[key] = (track.inflate(int(24 * k), int(26 * k)), track, low, high, "value")

    def color_picker(self, screen, x, y, label, key):
        """Готовые цвета и ползунок оттенка."""
        k = self.k
        current = tuple(getattr(self.settings, key))
        self.text(screen, self.body, label, x, y + int(2 * k), (210, 218, 230))
        left = x + int(170 * k)
        for i, color in enumerate(COLORS):
            cell = pygame.Rect(left + i * int(36 * k), y, int(28 * k), int(28 * k))
            pygame.draw.rect(screen, color, cell)
            chosen = color == current
            pygame.draw.rect(screen, WHITE if chosen else EDGE, cell, 2 if chosen else 1)
            self.buttons[f"color:{key}={i}"] = cell
        track = pygame.Rect(left, y + int(46 * k), self.rainbow.get_width(), self.rainbow.get_height())
        screen.blit(self.rainbow, track)
        pygame.draw.rect(screen, EDGE, track, 1)
        spot = (track.x + int(track.w * hue_of(current)), track.centery)
        pygame.draw.circle(screen, EDGE, spot, int(10 * k))
        pygame.draw.circle(screen, current, spot, int(8 * k))
        self.sliders[key] = (track.inflate(int(24 * k), int(24 * k)), track, 0, 1, "hue")

    def toggle(self, screen, x, y, label, key, width=240):
        k = self.k
        row = pygame.Rect(x, y, int(width * k), int(26 * k))
        on = getattr(self.settings, key)
        box = pygame.Rect(x, y, int(24 * k), int(24 * k))
        hovered = row.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, (46, 62, 86) if hovered else (26, 34, 48), box)
        pygame.draw.rect(screen, WHITE if on else (90, 106, 130), box, 2 if on else 1)
        if on:
            pygame.draw.lines(screen, GREEN, False, [(box.x + 5 * k, box.centery), (box.x + 10 * k, box.bottom - 6 * k),
                                                     (box.right - 4 * k, box.y + 6 * k)], max(2, int(3 * k)))
        self.text(screen, self.body, label, box.right + int(12 * k), y + int(2 * k), (210, 218, 230))
        self.buttons[f"toggle:{key}"] = row

    def tabs(self, screen, head, mouse):
        k = self.k
        x = head.x + int(190 * k)
        for name, label in TABS:
            tab = pygame.Rect(x, head.y, int(130 * k), head.h)
            x = tab.right
            if self.tab == name:
                self.wash(screen, tab, (255, 255, 255, 26))
                pygame.draw.rect(screen, GOLD, (tab.x, tab.bottom - int(3 * k), tab.w, int(3 * k)))
            elif tab.collidepoint(mouse):
                self.wash(screen, tab, (255, 255, 255, 12))
            self.text(screen, self.head, label, tab.centerx, tab.centery - self.head.get_height() // 2,
                      WHITE if self.tab == name else GRAY, center=True)
            self.buttons[f"tab:{name}"] = tab

    def options_screen(self, screen):
        k = self.k
        mouse = pygame.mouse.get_pos()
        screen.blit(self.backdrop, (0, 0))
        self.particles(screen)
        self.navbar(screen, mouse)
        ox = max(0, (self.w - int(1280 * k)) // 2)
        oy = max(0, (self.h - int(720 * k)) // 2)
        rect = pygame.Rect(ox + int(100 * k), oy + int(72 * k), int(1080 * k), int((330 if self.tab == "video" else 624) * k))
        self.panel(screen, rect)
        head = pygame.Rect(rect.x, rect.y, rect.w, int(44 * k))
        self.header(screen, head, "Настройки")
        self.tabs(screen, head, mouse)
        if self.tab == "video":
            self.video_tab(screen, rect, head)
        else:
            self.preview_tab(screen, rect, head, mouse)

    def video_tab(self, screen, rect, head):
        k, cfg = self.k, self.settings
        left, top = rect.x + int(30 * k), head.bottom + int(34 * k)
        self.text(screen, self.body, "Режим окна", left, top + int(8 * k), (210, 218, 230))
        for i, (mode, label) in enumerate(WINDOW_MODES):
            button = pygame.Rect(rect.x + int(230 * k) + i * int(256 * k), top, int(248 * k), int(40 * k))
            chosen = cfg.window_mode == mode
            hovered = button.collidepoint(pygame.mouse.get_pos())
            color = (72, 106, 158) if chosen else (46, 62, 86) if hovered else (30, 40, 56)
            pygame.draw.rect(screen, color, button)
            pygame.draw.rect(screen, WHITE if chosen else (80, 98, 124), button, 2 if chosen else 1)
            self.text(screen, self.body, label, button.centerx, button.centery - self.body.get_height() // 2,
                      WHITE if chosen else (170, 182, 200), center=True)
            self.buttons[f"set:window_mode={mode}"] = button
        notes = {"windowed": "Обычное окно с рамкой. Размер не больше 1280 × 720.",
                 "borderless": "Окно без рамки на весь экран: быстро сворачивается и переключается.",
                 "fullscreen": "Обычный полноэкранный режим."}
        self.text(screen, self.note, notes[cfg.window_mode], rect.x + int(230 * k), top + int(54 * k), GRAY)
        self.text(screen, self.body, "Разрешение", left, top + int(96 * k), (210, 218, 230))
        self.text(screen, self.body, f"{self.w} × {self.h}", rect.x + int(230 * k), top + int(96 * k), GOLD)
        self.text(screen, self.body, "Курсор", left, top + int(136 * k), (210, 218, 230))
        self.text(screen, self.body, "Во время игры мышь скрыта — вместо неё работает ваш прицел.",
                  rect.x + int(230 * k), top + int(136 * k), GRAY)

    def preview_tab(self, screen, rect, head, mouse):
        k, cfg = self.k, self.settings
        pw, ph = self.pv
        view = pygame.Rect(rect.centerx - pw // 2, head.bottom + int(12 * k), pw, ph)
        hovering = view.collidepoint(mouse)
        if self.tab == "hud":
            self.hud_preview(screen, view)
        else:
            screen.blit(self.cross_bg, view.topleft)
            spot = mouse if hovering else view.center
            screen.set_clip(view)
            self.crosshair.draw(screen, spot[0], spot[1], cfg, 11 if hovering and pygame.mouse.get_pressed()[0] else 0)
            screen.set_clip(None)
            pygame.mouse.set_visible(not hovering)
        pygame.draw.rect(screen, EDGE, view.inflate(4, 4), 2)
        tag = "ПРЕДПРОСМОТР" if self.tab == "hud" else "ПРЕДПРОСМОТР  ·  зажмите ЛКМ, чтобы увидеть разброс"
        label = pygame.Rect(view.x + int(8 * k), view.bottom - int(30 * k), self.note.size(tag)[0] + int(20 * k), int(22 * k))
        self.wash(screen, label, (8, 10, 16, 190))
        self.text(screen, self.note, tag, label.x + int(10 * k), label.y + int(3 * k), (200, 210, 224))

        left, right, top = rect.x + int(30 * k), rect.x + int(560 * k), view.bottom + int(24 * k)
        if self.tab == "hud":
            self.slider(screen, left, top, "Размер худа", "hud_scale", lambda v: f"{v * 100:.0f}%")
            self.slider(screen, left, top + int(46 * k), "Прозрачность", "hud_opacity", lambda v: f"{v * 100:.0f}%")
            self.toggle(screen, left, top + int(94 * k), "Показывать FPS", "show_fps")
            self.color_picker(screen, right, top, "Цвет худа", "hud_color")
        else:
            self.slider(screen, left, top, "Толщина линий", "cross_thickness", lambda v: f"{v} px")
            self.slider(screen, left, top + int(42 * k), "Длина линий", "cross_length", lambda v: f"{v} px")
            self.slider(screen, left, top + int(84 * k), "Зазор в центре", "cross_gap", lambda v: f"{v} px")
            self.slider(screen, left, top + int(126 * k), "Прозрачность", "cross_opacity", lambda v: f"{v * 100:.0f}%")
            self.color_picker(screen, right, top, "Цвет прицела", "cross_color")
            self.toggle(screen, right, top + int(96 * k), "Точка в центре", "cross_dot", 220)
            self.toggle(screen, right + int(250 * k), top + int(96 * k), "Контур", "cross_outline", 200)
            self.toggle(screen, right, top + int(134 * k), "Разброс при стрельбе", "cross_dynamic", 240)
            self.toggle(screen, right + int(250 * k), top + int(134 * k), "Т-образный", "cross_tstyle", 200)
        self.flat_button(screen, f"reset:{self.tab}", "СБРОСИТЬ",
                         pygame.Rect(rect.right - int(170 * k), rect.bottom - int(46 * k), int(140 * k), int(30 * k)),
                         (70, 82, 104))
        self.text(screen, self.note, "Изменения применяются сразу и сохраняются автоматически.", left,
                  rect.bottom - int(40 * k), GRAY)

    def hud_preview(self, screen, view):
        """Худ в окошке: тот же код, что рисует его в бою, на кадре с первой картой."""
        cfg, state = self.settings, self.demo
        width = Hud.radar_width(view.h, cfg)
        if self.radar_cache[0] != width:
            height = int(width * self.world.get_height() / self.world.get_width())
            self.radar_cache = (width, pygame.transform.smoothscale(self.world, (width, height)))
        picture = self.radar_cache[1]
        state.radar = picture
        w, h = picture.get_size()
        state.radar_dots = [(int(w * .26), int(h * .52), (90, 230, 120), 3), (int(w * .7), int(h * .4), (255, 70, 70), 3),
                            (int(w * .34), int(h * .62), (255, 255, 255), 4)]
        state.fps = 144 if cfg.show_fps else None
        self.hud.draw(self.hud_layer, state, cfg)
        screen.blit(self.hud_bg, view.topleft)
        screen.blit(self.hud_layer, view.topleft)

    def snapshot(self):
        return self.state, self.tab, self.news_index

    def restore(self, snapshot):
        self.state, self.tab, self.news_index = snapshot

    def drag_to(self, x):
        if self.dragging not in self.sliders:
            return
        _, track, low, high, kind = self.sliders[self.dragging]
        part = max(0.0, min(1.0, (x - track.x) / track.w))
        self.settings.set(self.dragging, color_from_hue(part) if kind == "hue" else low + part * (high - low))

    def maps_screen(self, screen):
        k = self.k
        mouse = pygame.mouse.get_pos()
        screen.blit(self.backdrop, (0, 0))
        self.particles(screen)
        tip = self.navbar(screen, mouse)
        ox = max(0, (self.w - int(1280 * k)) // 2)
        oy = max(0, (self.h - int(720 * k)) // 2)
        rect = pygame.Rect(ox + int(100 * k), oy + int(110 * k), int(1080 * k), int(360 * k))
        self.panel(screen, rect)
        head = pygame.Rect(rect.x, rect.y, rect.w, int(44 * k))
        self.header(screen, head, "Соревновательный  ·  выбор карты")
        chosen = f"Выбрано карт: {sum(c[2] for c in CARDS)}"
        self.text(screen, self.note, chosen, head.right - int(16 * k) - self.note.size(chosen)[0],
                  head.centery - self.note.get_height() // 2, GRAY)
        tw, th = self.tile
        info = int(70 * k)
        gap = (rect.w - int(36 * k) - tw * len(CARDS)) // (len(CARDS) - 1)
        for i, (name, _, ready) in enumerate(CARDS):
            tile = pygame.Rect(rect.x + int(18 * k) + i * (tw + gap), head.bottom + int(22 * k), tw, th + info)
            hovered = tile.collidepoint(mouse)
            if hovered and ready:
                tile = tile.move(0, -int(5 * k))
            screen.blit(self.pictures[i], tile.topleft)
            if not ready:
                self.wash(screen, pygame.Rect(tile.x, tile.y, tw, th), (14, 20, 30, 120))
            strip = pygame.Rect(tile.x, tile.y + th, tw, info)
            pygame.draw.rect(screen, ((72, 106, 158) if hovered else (60, 92, 142)) if ready else (32, 42, 58), strip)
            pygame.draw.line(screen, (120, 156, 210) if ready else (52, 66, 88), strip.topleft, strip.topright)
            self.emblem(screen, i, tile.x + int(30 * k), tile.y + int(30 * k), .5)
            self.text(screen, self.head, name, strip.x + int(12 * k), strip.y + int(10 * k), WHITE if ready else GRAY)
            self.text(screen, self.note, "Ожидание ~0:10" if ready else "Скоро", strip.x + int(12 * k),
                      strip.y + int(38 * k), (200, 214, 236) if ready else DIM)
            box = pygame.Rect(strip.right - int(30 * k), strip.bottom - int(30 * k), int(18 * k), int(18 * k))
            pygame.draw.rect(screen, (22, 30, 44) if ready else (26, 34, 48), box)
            pygame.draw.rect(screen, WHITE if ready else (60, 74, 96), box, 1)
            if ready:
                pygame.draw.lines(screen, WHITE, False, [(box.x + 4 * k, box.centery), (box.x + 8 * k, box.bottom - 4 * k),
                                                         (box.right - 3 * k, box.y + 4 * k)], max(2, int(2.5 * k)))
            pygame.draw.rect(screen, WHITE if hovered and ready else EDGE, pygame.Rect(tile.x, tile.y, tw, th + info),
                             2 if hovered and ready else 1)
            if hovered and not ready:
                tip = "Эта карта ещё не готова"
        self.text(screen, self.body, "7 на 7  ·  закладка бомбы  ·  с ботами", rect.x, rect.bottom + int(32 * k), GRAY)
        if self.search:
            overlay = pygame.Rect(rect.x, rect.y, rect.w, rect.h)
            pygame.draw.rect(screen, (12, 18, 28, 238), overlay)
            pygame.draw.rect(screen, EDGE, overlay, 1)
            dots = "." * (int(self.time * 2) % 4)
            full = self.search.connected >= self.search.PLAYERS
            title = "МАТЧ НАЙДЕН" if full else "ПОИСК ИГРОКОВ" + dots
            self.text(screen, self.title, title, overlay.centerx,
                      overlay.y + int(24 * k), GREEN if full else GOLD, center=True)
            self.text(screen, self.note,
                      f"{self.search.connected} / {self.search.PLAYERS}   |   {self.search.elapsed:.0f} с",
                      overlay.centerx, overlay.y + int(72 * k), WHITE, center=True)
            for i in range(self.search.PLAYERS):
                column, row = i // 7, i % 7
                player_rect = pygame.Rect(
                    overlay.centerx - int(420 * k) + column * int(440 * k),
                    overlay.y + int(112 * k) + row * int(30 * k),
                    int(400 * k), int(24 * k))
                joined = i < self.search.connected
                pygame.draw.rect(screen, (30, 40, 54) if joined else (22, 24, 32), player_rect)
                pygame.draw.rect(screen, GREEN if joined else (60, 64, 76), player_rect, 1)
                y = player_rect.centery - self.note.get_height() // 2
                if joined:
                    self.text(screen, self.note, self.search.names[i], player_rect.x + int(8 * k),
                              y, GOLD if i == 0 else WHITE)
                    self.text(screen, self.note, f"{self.search.pings[i]} мс",
                              player_rect.right - int(58 * k), y, GRAY)
            self.flat_button(screen, "cancel_search", "ОТМЕНА",
                             pygame.Rect(rect.right - int(300 * k), rect.bottom + int(18 * k),
                                         int(300 * k), int(54 * k)),
                             (92, 48, 48), self.nav_font)
        else:
            self.flat_button(screen, "start", "ИСКАТЬ МАТЧ",
                             pygame.Rect(rect.right - int(300 * k), rect.bottom + int(18 * k),
                                         int(300 * k), int(54 * k)),
                             BUTTON_GREEN, self.nav_font)
        if tip:
            self.tooltip(screen, mouse, tip)

    def open(self):
        self.state, self.search = "main", None

    def back(self):
        """Шаг назад. True, если из главного экрана надо выйти из игры."""
        if self.state == "main":
            return True
        if self.search:
            self.search = None
            return False
        self.state = "maps" if self.state == "search" else "main"
        self.search = None
        return False

    def profile_screen(self, screen):
        k = self.k
        mouse = pygame.mouse.get_pos()
        screen.blit(self.backdrop, (0, 0))
        self.particles(screen)
        self.navbar(screen, mouse)
        ox = max(0, (self.w - int(1280 * k)) // 2)
        oy = max(0, (self.h - int(720 * k)) // 2)
        rect = pygame.Rect(ox + int(100 * k), oy + int(84 * k), int(1080 * k), int(548 * k))
        self.panel(screen, rect)
        head = pygame.Rect(rect.x, rect.y, rect.w, int(46 * k))
        self.header(screen, head, "Профиль игрока")

        avatar_size = int(180 * k)
        avatar = pygame.transform.smoothscale(self.avatar, (avatar_size, avatar_size))
        avatar_rect = pygame.Rect(rect.x + int(34 * k), head.bottom + int(34 * k), avatar_size, avatar_size)
        screen.blit(avatar, avatar_rect)
        pygame.draw.rect(screen, EDGE, avatar_rect, 2)
        self.flat_button(screen, "choose_avatar", "ВЫБРАТЬ АВАТАР",
                         pygame.Rect(avatar_rect.x, avatar_rect.bottom + int(16 * k), avatar_size, int(42 * k)),
                         (48, 68, 96), self.note)

        left = avatar_rect.right + int(38 * k)
        self.text(screen, self.note, "НИКНЕЙМ", left, head.bottom + int(30 * k), GRAY)
        name_rect = pygame.Rect(left, head.bottom + int(54 * k), int(380 * k), int(46 * k))
        pygame.draw.rect(screen, (18, 24, 34), name_rect)
        pygame.draw.rect(screen, (90, 110, 140), name_rect, 1)
        shown_name = self.name_input if self.editing_name else self.profile_data.nickname
        if self.editing_name:
            shown_name += "|"
        self.text(screen, self.body, shown_name, name_rect.x + int(12 * k),
                  name_rect.centery - self.body.get_height() // 2)
        self.buttons["edit_nickname"] = name_rect
        self.text(screen, self.note, "Нажмите, чтобы изменить; Enter — сохранить", left,
                  name_rect.bottom + int(8 * k), GRAY)

        stats_x = rect.x + int(650 * k)
        self.text(screen, self.head, "СТАТИСТИКА", stats_x, head.bottom + int(28 * k), GOLD)
        stats = [
            ("Ранг", f"{self.profile_data.rank} · {self.profile_data.rank_points} очков"),
            ("Победы", f"{self.profile_data.rounds_won} ({self.profile_data.win_percentage:.1f}%)"),
            ("Поражения", f"{self.profile_data.rounds_lost} ({self.profile_data.loss_percentage:.1f}%)"),
            ("Убийства / смерти", f"{self.profile_data.kills} / {self.profile_data.deaths}"),
            ("K/D · доля убийств", f"{self.profile_data.kd_ratio:.2f} · {self.profile_data.kill_percentage:.1f}%"),
            ("Доля смертей", f"{self.profile_data.death_percentage:.1f}%"),
            ("Точность", f"{self.profile_data.accuracy:.1f}%"),
            ("Средний урон за раунд", f"{self.profile_data.average_damage:.1f}"),
            ("Нанесено урона", str(self.profile_data.damage_dealt)),
            ("Чаще использует", self.profile_data.most_used_weapon),
            ("Больше всего убийств", self.profile_data.favorite_weapon),
        ]
        for index, (label, value) in enumerate(stats):
            y = head.bottom + int((62 + index * 40) * k)
            row = pygame.Rect(stats_x, y, int(390 * k), int(36 * k))
            pygame.draw.rect(screen, (20, 27, 38), row)
            self.text(screen, self.note, label, row.x + int(10 * k),
                      row.centery - self.note.get_height() // 2, (200, 208, 220))
            value_width = self.note.size(value)[0]
            value_x = row.right - int(10 * k) - value_width
            self.text(screen, self.note, value, value_x,
                      row.centery - self.note.get_height() // 2, WHITE, center=False)

        message = self.profile_message or self.profile_data.save_error
        if message:
            self.text(screen, self.note, message, rect.x + int(34 * k),
                      rect.bottom - int(34 * k), (255, 130, 110))

    def click(self, pos):
        self.waves.append([pos[0], pos[1], 0.0])
        for dot in self.dust:
            dx, dy = dot[0] - pos[0], dot[1] - pos[1]
            d = math.hypot(dx, dy) or 1
            if d < 220:
                dot[4] += dx / d * (220 - d) * 2
                dot[5] += dy / d * (220 - d) * 2
        for key, (hit, *_) in self.sliders.items():
            if hit.collidepoint(pos):
                self.dragging = key
                self.drag_to(pos[0])
                return ""
        result = ""
        for name, rect in self.buttons.items():
            if rect.collidepoint(pos):
                if self.editing_name and name != "edit_nickname":
                    self.editing_name = False
                    pygame.key.stop_text_input()
                if name.startswith(("tab:", "set:", "toggle:", "color:", "reset:")):
                    kind, _, value = name.partition(":")
                    key, _, option = value.partition("=")
                    if kind == "tab":
                        self.tab = value
                    elif kind == "reset":
                        self.settings.reset(value)
                    elif kind == "toggle":
                        self.settings.set(key, not getattr(self.settings, key))
                    elif kind == "color":
                        self.settings.set(key, COLORS[int(option)])
                    elif kind == "set":
                        if getattr(self.settings, key) != option:
                            self.settings.set(key, option)
                            result = "display"
                    self.settings.save()
                    break
                if name == "options":
                    self.state = "options"
                elif name == "profile":
                    self.state = "profile"
                elif name == "edit_nickname":
                    self.editing_name = True
                    self.name_input = self.profile_data.nickname
                    pygame.key.start_text_input()
                elif name == "choose_avatar":
                    self.choose_avatar()
                elif name in ("play", "play_banner"):
                    self.state = "maps"
                elif name in ("news_prev", "news_next"):
                    self.news_index = (self.news_index + (1 if name == "news_next" else -1)) % len(NEWS)
                    self.scroll = 0.0
                    break
                elif name == "start":
                    self.search = Matchmaking()
                elif name == "cancel_search":
                    self.search = None
                elif name == "back":
                    self.back()
                elif name == "quit":
                    return "quit"
                self.buttons = {}
                break
        return result

    def choose_avatar(self):
        try:
            import tkinter
            from tkinter import filedialog
        except ImportError as exc:
            self.profile_message = f"Выбор файла недоступен: {exc}"
            return
        root = None
        try:
            root = tkinter.Tk()
            root.withdraw()
            path = filedialog.askopenfilename(
                title="Выберите аватар",
                filetypes=[("Изображения", "*.png *.jpg *.jpeg *.bmp"), ("Все файлы", "*.*")])
        except tkinter.TclError as exc:
            self.profile_message = f"Не удалось открыть выбор файла: {exc}"
            return
        finally:
            if root:
                root.destroy()
        if path and self.load_avatar(path):
            if self.profile_data.save_avatar(path):
                self.save_profile()
            else:
                self.profile_message = self.profile_data.save_error

    def save_profile(self):
        saved = self.profile_data.save()
        if not saved:
            self.profile_message = self.profile_data.save_error
        return saved

    def handle_keydown(self, event):
        if not self.editing_name:
            return False
        if event.key == pygame.K_ESCAPE:
            self.editing_name = False
            pygame.key.stop_text_input()
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.profile_data.set_nickname(self.name_input):
                if self.save_profile():
                    self.profile_message = ""
                    self.editing_name = False
                    pygame.key.stop_text_input()
            else:
                self.profile_message = "Никнейм не может быть пустым."
        elif event.key == pygame.K_BACKSPACE:
            self.name_input = self.name_input[:-1]
        return True

    def handle_text_input(self, value):
        if self.editing_name:
            self.name_input = (self.name_input + value)[:20]

    def update(self, dt):
        """Возвращает "start", когда все игроки подключились."""
        self.time += dt
        self.banner_frame_time += dt
        banner_cycle = BANNER_HOLD_SECONDS + BANNER_FADE_SECONDS
        while self.banner_frame_time >= banner_cycle:
            self.banner_frame_time -= banner_cycle
            self.banner_frame_index = (self.banner_frame_index + 1) % len(self.banner_frames)
        if self.dragging:
            if pygame.mouse.get_pressed()[0]:
                self.drag_to(pygame.mouse.get_pos()[0])
            else:
                self.dragging = None
                self.settings.save()
        for dot in self.dust:
            dot[0] = (dot[0] + (dot[3] + dot[4]) * dt) % self.w
            dot[1] = (dot[1] - (dot[2] - dot[5]) * dt) % self.h
            dot[4] *= max(0.0, 1 - 3 * dt)
            dot[5] *= max(0.0, 1 - 3 * dt)
        if random.random() < dt * 1.6:
            side = random.choice((-1, 1))
            self.tracers.append([-200 if side > 0 else self.w + 200, random.uniform(0, self.h),
                                 side * random.uniform(1200, 2000), random.uniform(-150, 150)])
        for t in self.tracers:
            t[0] += t[2] * dt
            t[1] += t[3] * dt
        self.tracers = [t for t in self.tracers if -400 < t[0] < self.w + 400]
        for wave in self.waves:
            wave[2] += dt
        self.waves = [wave for wave in self.waves if wave[2] < .5]
        if self.search:
            self.search.update(dt)
            if self.search.ready:
                return "start"
        return ""

    def text(self, screen, font, value, x, y, color=WHITE, center=False):
        label = font.render(value, True, color)
        screen.blit(label, (x - label.get_width() // 2 if center else x, y))

    def button(self, screen, name, label, rect, accent=False):
        hovered = rect.collidepoint(pygame.mouse.get_pos())
        base = (220, 150, 40) if accent else (36, 42, 56)
        if hovered:
            base = tuple(min(255, c + 30) for c in base)
            rect_draw = rect.inflate(10, 4)
        else:
            rect_draw = rect
        pygame.draw.rect(screen, base, rect_draw)
        pygame.draw.rect(screen, GOLD if hovered else (90, 98, 118), rect_draw, 2)
        self.text(screen, self.mid, label, rect.centerx, rect.centery - self.mid.get_height() // 2, center=True)
        self.buttons[name] = rect

    def background(self, screen):
        mx, my = pygame.mouse.get_pos()
        spare_x = max(0, self.world.get_width() - self.w)
        spare_y = max(0, self.world.get_height() - self.h)
        x = spare_x * (.5 + .4 * math.sin(self.time * .07)) + (mx - self.w / 2) * .04
        y = spare_y * (.5 + .4 * math.sin(self.time * .05 + 2)) + (my - self.h / 2) * .04
        screen.fill((10, 12, 20))
        screen.blit(self.world, (-int(max(0, min(spare_x, x))), -int(max(0, min(spare_y, y)))))
        screen.blit(self.veil, (0, 0))
        for tx, ty, vx, vy in self.tracers:
            tail = (tx - vx * .08, ty - vy * .08)
            pygame.draw.line(screen, (180, 110, 40), tail, (tx, ty), 4)
            pygame.draw.line(screen, (255, 235, 170), ((tail[0] + tx) / 2, (tail[1] + ty) / 2), (tx, ty), 2)
        for dx, dy, speed, _, _, _ in self.dust:
            pygame.draw.circle(screen, (255, 190, 90) if speed > 26 else (190, 170, 140), (dx, dy),
                               2 if speed > 26 else 1)
        for wx, wy, age in self.waves:
            pygame.draw.circle(screen, GOLD, (wx, wy), 10 + age * 260, 2)

    # ---------- плавные переходы между разделами ----------
    ORDER = {"main": 0, "profile": 1, "maps": 2, "search": 3, "options": 4}
    SLIDE_TIME, FADE_TIME = .32, .18

    @staticmethod
    def _smooth(t):
        t = max(0.0, min(1.0, t))
        return 1 - (1 - t) ** 4 if t < .5 else 1 - (1 - t) ** 4      # быстрый старт и долгое мягкое торможение

    def _edge_shadow(self):
        if getattr(self, "_shadow", None) is None or self._shadow.get_height() != self.h:
            width = 70
            surf = pygame.Surface((width, self.h), pygame.SRCALPHA)
            for x in range(width):
                pygame.draw.line(surf, (0, 0, 0, int(120 * (1 - x / width) ** 2)), (x, 0), (x, self.h))
            self._shadow = surf
        return self._shadow

    def draw(self, screen):
        """Рисует текущий раздел; при смене раздела — слайд-шоу с плавным сдвигом кадров."""
        self._draw_state(screen)
        size = screen.get_size()
        snap = getattr(self, "_snap", None)
        if snap is None or snap.get_size() != size:
            self._snap = snap = pygame.Surface(size).convert()
            self._cur = (self.state, self.tab)
            self._tr = None
            snap.blit(screen, (0, 0))
            return
        key = (self.state, self.tab)
        now = pygame.time.get_ticks() / 1000
        if key != self._cur:
            old_state, new_state = self._cur[0], key[0]
            if old_state != new_state:
                forward = self.ORDER.get(new_state, 0) >= self.ORDER.get(old_state, 0)
                self._tr = {"old": snap.copy(), "t0": now, "mode": "slide", "dir": 1 if forward else -1,
                            "nav": old_state != "search" and new_state != "search"}
            else:
                self._tr = {"old": snap.copy(), "t0": now, "mode": "fade", "dir": 1, "nav": False}
            self._cur = key
        snap.blit(screen, (0, 0))                       # чистый новый кадр — основа для следующего перехода
        tr = self._tr
        if not tr:
            return
        w, h = size
        if tr["mode"] == "slide":
            e = self._smooth((now - tr["t0"]) / self.SLIDE_TIME)
            if e >= 1:
                self._tr = None
                return
            d = tr["dir"]
            old = tr["old"]
            old_x, new_x = int(-d * e * w), int(d * (1 - e) * w)
            screen.fill((8, 10, 16))
            screen.blit(old, (old_x, 0))
            dim = pygame.Surface((w, h), pygame.SRCALPHA)
            dim.fill((0, 0, 0, int(110 * e)))
            screen.blit(dim, (old_x, 0))
            screen.blit(snap, (new_x, 0))
            shadow = self._edge_shadow()
            if d > 0:
                screen.blit(pygame.transform.flip(shadow, True, False), (new_x - shadow.get_width(), 0))
            else:
                screen.blit(shadow, (new_x + w, 0))
            if tr["nav"]:
                bar = self.nav_bar.get_height()
                screen.blit(snap, (0, 0), (0, 0, w, bar))   # верхняя панель остаётся на месте
        else:
            e = self._smooth((now - tr["t0"]) / self.FADE_TIME)
            if e >= 1:
                self._tr = None
                return
            old = tr["old"]
            old.set_alpha(int(255 * (1 - e)))
            screen.blit(old, (0, int(10 * e)))
            old.set_alpha(None)

    def _draw_state(self, screen):
        self.buttons, self.sliders = {}, {}
        pygame.mouse.set_visible(True)
        if self.state == "options":
            self.options_screen(screen)
            return
        if self.state == "maps":
            self.maps_screen(screen)
            return
        if self.state == "profile":
            self.profile_screen(screen)
            return
        if self.state == "main":
            self.main_screen(screen)
            return
        self.background(screen)
        self.lobby(screen)

    def lobby(self, screen):
        k, cx, search = self.k, self.w // 2, self.search
        full = search.connected >= search.PLAYERS
        dots = "." * (int(self.time * 2) % 4)
        self.text(screen, self.big, "МАТЧ НАЙДЕН" if full else "ПОИСК ИГРОКОВ" + dots, cx, int(50 * k),
                  GREEN if full else GOLD, center=True)
        self.text(screen, self.mid, f"{search.connected} / {search.PLAYERS}   |   {search.elapsed:.0f} с",
                  cx, int(132 * k), center=True)
        for i in range(search.PLAYERS):
            column, row = i // 7, i % 7
            rect = pygame.Rect(cx - int(420 * k) + column * int(440 * k), int((190 + row * 58) * k),
                               int(400 * k), int(48 * k))
            joined = i < search.connected
            pygame.draw.rect(screen, (30, 40, 54) if joined else (22, 24, 32), rect)
            pygame.draw.rect(screen, GREEN if joined else (60, 64, 76), rect, 2)
            y = rect.centery - self.small.get_height() // 2
            if joined:
                self.text(screen, self.small, search.names[i], rect.x + 16, y, GOLD if i == 0 else WHITE)
                self.text(screen, self.small, f"{search.pings[i]} мс", rect.right - int(70 * k), y, GRAY)
            else:
                angle = self.time * 5 + i
                spot = (rect.x + 28 + math.cos(angle) * 9, rect.centery + math.sin(angle) * 9)
                pygame.draw.circle(screen, GRAY, spot, 4)
                self.text(screen, self.small, "ожидание", rect.x + 52, y, GRAY)
        self.button(screen, "back", "ОТМЕНА", pygame.Rect(cx - int(120 * k), int(630 * k), int(240 * k), int(56 * k)))
