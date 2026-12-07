import math
import os
import random
import sys

from gameplay.bots import Bot, Squad
from gameplay.combat import Gunner
from ui.hud import Crosshair, Hud, HudState
from gameplay.match import LOSS_BONUS, PLANT_BONUS, WIN_BONUS, Round, kill_reward, pay
from user_profile.player_profile import Profile
from settings.settings import Settings
from gameplay.shop import BY_NAME, MAX_MONEY, Inventory

TILE = 32
COLS, ROWS = 60, 44
WIDTH, HEIGHT = 1000, 700

AREAS = [
    ("База T", 50, 17, 8, 11),
    ("База CT", 3, 16, 8, 10),
    ("Выход к A", 52, 5, 4, 12),
    ("Галерея", 34, 5, 18, 4),
    ("Арка", 24, 6, 10, 3),
    ("Точка A", 11, 3, 13, 11),
    ("Проход CT-A", 6, 7, 5, 3),
    ("Спуск CT-A", 6, 10, 3, 6),
    ("Двор T", 43, 20, 7, 4),
    ("Мид", 20, 19, 23, 5),
    ("Окно CT", 11, 20, 9, 3),
    ("Связка A", 27, 11, 3, 8),
    ("Коридор A", 24, 11, 3, 3),
    ("Связка B", 24, 24, 3, 9),
    ("Выход к B", 51, 28, 4, 10),
    ("Тоннель", 38, 34, 13, 4),
    ("Склад", 31, 30, 7, 9),
    ("Подход B", 23, 33, 8, 4),
    ("Точка B", 10, 30, 13, 11),
    ("Проход CT-B", 5, 33, 5, 3),
    ("Спуск CT-B", 5, 26, 3, 7),
    ("Дворец", 45, 9, 3, 11),
    ("Короткая A", 37, 9, 3, 10),
    ("Подвал", 45, 24, 3, 10),
    ("Короткая B", 34, 24, 3, 6),
    ("CT-мид A", 14, 14, 3, 6),
    ("CT-мид B", 14, 23, 3, 7),
    ("Окна", 48, 12, 4, 3),
    ("Комната", 40, 12, 5, 4),
    ("Джунгли", 30, 13, 7, 3),
    ("Киоск", 31, 16, 4, 3),
    ("Кухня", 39, 26, 5, 6),
    ("Кухня", 37, 27, 2, 3),
    ("Кухня", 44, 27, 1, 3),
    ("Лавка", 19, 25, 4, 5),
    ("Лавка", 17, 26, 2, 3),
    ("Лавка", 23, 26, 1, 3),
    ("Балкон", 24, 1, 14, 3),
    ("Балкон", 26, 4, 2, 2),
    ("Балкон", 35, 4, 3, 1),
    ("Сток", 26, 41, 16, 2),
    ("Сток", 26, 37, 2, 4),
    ("Сток", 40, 38, 2, 3),
]

BOXES = [
    (15, 6, 2, 2), (20, 10, 2, 1), (13, 11, 1, 2),
    (14, 33, 2, 2), (18, 37, 3, 1), (19, 31, 1, 2),
    (31, 20, 1, 2), (36, 22, 2, 1), (34, 33, 2, 2),
    (42, 5, 1, 2), (26, 15, 1, 2), (25, 28, 1, 2), (46, 36, 2, 1), (53, 11, 1, 2), (8, 17, 1, 2),
    (11, 3, 2, 1), (22, 3, 2, 2), (18, 8, 1, 1), (23, 12, 1, 2), (11, 9, 1, 1),
    (10, 39, 2, 2), (21, 30, 2, 1), (12, 36, 1, 1), (22, 38, 1, 2), (17, 34, 1, 1),
    (23, 19, 1, 1), (40, 23, 2, 1), (27, 23, 2, 1), (38, 19, 1, 2),
    (52, 17, 2, 1), (50, 26, 1, 2), (57, 22, 1, 2), (3, 16, 2, 1), (10, 25, 1, 1),
    (49, 5, 2, 1), (36, 8, 1, 1), (41, 14, 2, 1), (40, 30, 1, 1), (43, 26, 1, 2),
    (30, 2, 1, 1), (31, 38, 2, 1), (37, 30, 1, 2), (20, 27, 1, 1), (33, 13, 1, 1),
    (53, 32, 1, 1), (41, 37, 1, 1),
]

SITES = {"A": (14, 5, 7, 6), "B": (13, 32, 7, 7)}
SPAWN = {"T": (54, 22), "CT": (6, 21)}
SPAWNS = {"T": [(54, 22), (52, 19), (52, 25), (55, 19), (55, 25), (56, 22), (51, 22)],
          "CT": [(6, 21), (4, 18), (4, 24), (7, 18), (7, 24), (4, 21), (9, 21)]}


SCALE = 1


def scaled(x, y, w, h):
    x1, y1 = int(x * SCALE), int(y * SCALE)
    return x1, y1, int((x + w) * SCALE) - x1, int((y + h) * SCALE) - y1


COLS, ROWS = int(COLS * SCALE), int(ROWS * SCALE)
AREAS = [(name, *scaled(*rect)) for name, *rect in AREAS]
BOXES = [scaled(*box) for box in BOXES]
SITES = {k: scaled(*v) for k, v in SITES.items()}
SPAWN = {k: (int(x * SCALE), int(y * SCALE)) for k, (x, y) in SPAWN.items()}
SPAWNS = {k: [(int(x * SCALE), int(y * SCALE)) for x, y in v] for k, v in SPAWNS.items()}


def build_grid():
    """True = стена."""
    grid = [[True] * COLS for _ in range(ROWS)]
    for _, x, y, w, h in AREAS:
        for row in range(y, y + h):
            for col in range(x, x + w):
                grid[row][col] = False
    for x, y, w, h in BOXES:
        for row in range(y, y + h):
            for col in range(x, x + w):
                grid[row][col] = True
    return grid


def collides(grid, x, y, r):
    """Пересекает ли круг (в пикселях) хотя бы одну стену."""
    for row in range(int((y - r) // TILE), int((y + r) // TILE) + 1):
        for col in range(int((x - r) // TILE), int((x + r) // TILE) + 1):
            if not (0 <= row < ROWS and 0 <= col < COLS) or grid[row][col]:
                nx = max(col * TILE, min(x, (col + 1) * TILE))
                ny = max(row * TILE, min(y, (row + 1) * TILE))
                if (x - nx) ** 2 + (y - ny) ** 2 < r * r:
                    return True
    return False


def area_name(x, y):
    col, row = x / TILE, y / TILE
    for name, ax, ay, w, h in AREAS:
        if ax <= col < ax + w and ay <= row < ay + h:
            return name
    return ""


class Player:
    RADIUS = 11
    RUN, WALK = 150, 75

    def __init__(self, team):
        self.name = ""
        self.kills = 0
        self.deaths = 0
        self.spawn(team)

    def spawn(self, team):
        self.team = team
        col, row = SPAWN[team]
        self.x, self.y = col * TILE, row * TILE
        self.angle = 0.0
        self.last_source = self.last_weapon = None
        self.hp, self.armor, self.blind, self.pain = 100, False, 0.0, 0.0

    @property
    def alive(self):
        return self.hp > 0

    def hurt(self, damage):
        self.hp = max(0, self.hp - damage)
        self.pain = .3

    def move(self, grid, dx, dy, walk, dt):
        length = math.hypot(dx, dy)
        if not length:
            return
        step = (self.WALK if walk else self.RUN) * dt / length
        if not collides(grid, self.x + dx * step, self.y, self.RADIUS):
            self.x += dx * step
        if not collides(grid, self.x, self.y + dy * step, self.RADIUS):
            self.y += dy * step


def main():
    global WIDTH, HEIGHT
    import pygame

    from ui.buymenu import BuyMenu
    from assets.effects import Effects
    from assets.fonts import get_font, install_font
    from ui.mainmenu import MainMenu
    from assets.map_art import PygamePaint, draw_map, sight_grid
    from assets.grenade_art import GrenadeArt
    from gameplay.grenades import FAR, SHORT, GrenadeWorld, preview
    from gameplay.vision import Vision, can_see
    from assets.soldier_art import LOOKS, draw_soldier
    from assets.weapon_art import sprite

    if sys.platform == "win32":
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    pygame.init()
    install_font()  # ставит cs_regular.ttf в C:\pystrike\fonts и подключает его
    pygame.display.set_caption("PYSTRIKE")
    settings = Settings()
    profile = Profile()
    screen = scene = fx = vision = art = white = hud_layer = None
    ZOOM, VW, VH = 1.0, 1, 1
    side_buttons = {}

    def open_window():
        """Создаёт окно по настройкам и всё, что зависит от его размера."""
        global WIDTH, HEIGHT
        nonlocal screen, ZOOM, VW, VH, scene, fx, vision, art, white, hud_layer
        desktop = pygame.display.get_desktop_sizes()[0]
        os.environ.pop("SDL_VIDEO_CENTERED", None)
        os.environ.pop("SDL_VIDEO_WINDOW_POS", None)
        if settings.window_mode == "windowed":
            WIDTH, HEIGHT = min(1280, desktop[0] - 80), min(720, desktop[1] - 120)
            os.environ["SDL_VIDEO_CENTERED"] = "1"
            screen = pygame.display.set_mode((WIDTH, HEIGHT))
        elif settings.window_mode == "borderless":
            WIDTH, HEIGHT = desktop
            os.environ["SDL_VIDEO_WINDOW_POS"] = "0,0"
            screen = pygame.display.set_mode(desktop, pygame.NOFRAME)
        else:
            WIDTH, HEIGHT = desktop
            screen = pygame.display.set_mode(desktop, pygame.FULLSCREEN)
        ZOOM = max(1.0, round(HEIGHT / 540 * 2) / 2)
        VW, VH = round(WIDTH / ZOOM), round(HEIGHT / ZOOM)
        scene = pygame.Surface((VW, VH)).convert()
        fx = Effects((VW, VH))
        vision = Vision((VW, VH))
        art = GrenadeArt((VW, VH))
        white = pygame.Surface((VW, VH))
        white.fill((255, 255, 255))
        hud_layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        gap = int(WIDTH * .018)
        panel_w = int((WIDTH - gap * 3) // 2)
        panel_y = int(HEIGHT * .16)
        panel_h = int(HEIGHT * .68)
        side_buttons.update({"T": pygame.Rect(gap, panel_y, panel_w, panel_h),
                             "CT": pygame.Rect(WIDTH - gap - panel_w, panel_y, panel_w, panel_h)})

    open_window()
    clock = pygame.time.Clock()
    font = get_font(20)
    big = get_font(72, bold=True)
    hud, crosshair = Hud(), Crosshair()
    radar, radar_width = None, 0
    grabbed = None

    def play_intro():
        scale = max(.75, min(1.5, min(WIDTH / 1280, HEIGHT / 720)))
        intro_font = get_font(int(84 * scale), bold=True)
        word_font = get_font(int(58 * scale), bold=True)
        grace_font = get_font(int(23 * scale), bold=True)

        endless = word_font.render("ENDLESS", True, (0, 0, 0))
        grace = grace_font.render("grace", True, (0, 0, 0))
        raise_by = int(14 * scale)
        word_y = max(endless.get_height(), grace.get_height() + raise_by) - endless.get_height()
        grace_y = max(0, word_y - raise_by)
        lettering = pygame.Surface(
            (endless.get_width() + grace.get_width() + int(4 * scale),
             max(word_y + endless.get_height(), grace_y + grace.get_height())),
            pygame.SRCALPHA,
        )
        lettering.blit(endless, (0, word_y))
        lettering.blit(grace, (endless.get_width() + int(4 * scale), grace_y))
        badge = pygame.Surface(
            (lettering.get_width() + int(56 * scale), lettering.get_height() + int(32 * scale)),
            pygame.SRCALPHA,
        )
        pygame.draw.rect(badge, (154, 112, 200), badge.get_rect())
        glitch_layer = pygame.Surface(lettering.get_size(), pygame.SRCALPHA)

        pys = intro_font.render("PYS", True, (184, 142, 255))
        title = intro_font.render("PY-Strike", True, (238, 238, 244))
        center = (WIDTH // 2, HEIGHT // 2)
        elapsed = 0.0
        glitch_duration = .9
        badge_show_duration, badge_fade_duration = 3.0, 1.0
        badge_end = badge_show_duration + badge_fade_duration
        brand_start = badge_end + .7
        brand_fade_duration, brand_hold_duration = .55, 1.0
        transition_start = brand_start + brand_fade_duration + brand_hold_duration
        transition_duration = 1.1
        title_fade_duration, title_hold_duration = 1.2, 3.0
        title_fade_start = transition_start + transition_duration + title_hold_duration
        duration = title_fade_start + title_fade_duration

        def smooth(value):
            value = max(0.0, min(1.0, value))
            return value * value * (3 - 2 * value)

        while elapsed < duration:
            elapsed += min(clock.tick(60) / 1000, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type == pygame.KEYDOWN:
                    return True

            screen.fill((0, 0, 0))
            if elapsed < badge_end:
                alpha = 255 if elapsed < badge_show_duration else int(
                    255 * (1 - smooth((elapsed - badge_show_duration) / badge_fade_duration))
                )
                badge.set_alpha(alpha)
                screen.blit(badge, badge.get_rect(center=center))
                lettering_rect = lettering.get_rect(center=center)
                if elapsed < glitch_duration:
                    glitch_layer.fill((0, 0, 0, 0))
                    phase = int(elapsed * 32)
                    band_height = max(2, int(5 * scale))
                    strength = int(16 * scale * (1 - elapsed / glitch_duration))
                    for y in range(0, lettering.get_height(), band_height):
                        height = min(band_height, lettering.get_height() - y)
                        offset = int(math.sin(phase * 1.7 + y * .23) * strength)
                        if (phase + y // band_height) % 5 == 0:
                            offset += int(strength * .7)
                        glitch_layer.blit(lettering, (offset, y), (0, y, lettering.get_width(), height))
                    flicker = .35 if phase % 7 == 0 else 1.0
                    glitch_layer.set_alpha(int(alpha * flicker))
                    screen.blit(glitch_layer, lettering_rect)
                else:
                    lettering.set_alpha(alpha)
                    screen.blit(lettering, lettering_rect)
                    lettering.set_alpha(None)

            if brand_start <= elapsed < transition_start:
                alpha = 255 if elapsed >= brand_start + brand_fade_duration else int(
                    255 * smooth((elapsed - brand_start) / brand_fade_duration)
                )
                pys.set_alpha(alpha)
                screen.blit(pys, pys.get_rect(center=center))
            elif transition_start <= elapsed < transition_start + transition_duration:
                progress = smooth((elapsed - transition_start) / transition_duration)
                pys.set_alpha(int(255 * (1 - progress)))
                screen.blit(pys, pys.get_rect(center=center))
                title.set_alpha(int(255 * progress))
                title_rect = title.get_rect(center=center)
                visible_width = int(title.get_width() * progress)
                screen.set_clip(pygame.Rect(center[0] - visible_width // 2, title_rect.y,
                                            visible_width, title.get_height()))
                screen.blit(title, title_rect)
                screen.set_clip(None)
            elif elapsed >= transition_start + transition_duration:
                alpha = 255 if elapsed < title_fade_start else int(
                    255 * (1 - smooth((elapsed - title_fade_start) / (duration - title_fade_start)))
                )
                title.set_alpha(alpha)
                screen.blit(title, title.get_rect(center=center))

            pygame.display.flip()
        return True

    def capture(on):
        """Мышь заперта в окне, пока идёт бой (иначе в оконном режиме прицел можно потерять)."""
        nonlocal grabbed
        if on != grabbed:
            grabbed = on
            pygame.event.set_grab(on)

    grid = build_grid()
    open_view = sight_grid(grid)
    feed = []
    player = Player("T")
    inv = Inventory(player.team)
    menu = BuyMenu()
    gunner = Gunner()
    nades = GrenadeWorld()
    aiming = 0
    tags = {}
    feed_labels = {}
    tag_font = get_font(13, bold=True)
    icons = {}
    bots = []
    squad = None
    score = {"T": 0, "CT": 0}
    round_number = 0
    round_kills = round_deaths = 0
    watched = None
    show_scoreboard = False

    world = pygame.Surface((COLS * TILE, ROWS * TILE)).convert()
    draw_map(PygamePaint(world), grid, AREAS, BOXES, SITES)
    for letter, site in SITES.items():
        rect = pygame.Rect(*(v * TILE for v in site))
        label = big.render(letter, True, (214, 66, 48))
        world.blit(label, label.get_rect(center=rect.center))

    show_big_map = False
    last_slot = 3
    running = True
    choosing = True
    game_round = Round(SITES)
    notice, notice_for, beep = "", 0.0, 0.0

    def new_round():
        nonlocal game_round, aiming, squad, round_number, watched, round_kills, round_deaths
        round_number += 1
        round_kills = round_deaths = 0
        if not player.alive:
            inv.reset(player.team)
        player.spawn(player.team)
        gunner.reset()
        nades.clear()
        fx.tracers.clear()
        fx.holes.clear()
        aiming, watched = 0, None
        places = {team: list(cells) for team, cells in SPAWNS.items()}
        places[player.team].remove(SPAWN[player.team])
        for bot in bots:
            if round_number == 1:
                weapon, armor = ("Glock-18" if bot.team == "T" else "USP-S"), False
            else:
                options = ("AK-47", "Galil AR", "MAC-10") if bot.team == "T" else ("M4A4", "FAMAS", "MP9")
                weapon, armor = random.choice(options), True
            bot.spawn(places[bot.team].pop(), weapon, armor)
        squad = Squad(grid, SITES, bots, SPAWN)
        game_round = Round(SITES)
        game_round.carrier = random.choice([u for u in [player, *bots] if u.team == "T"])
        feed.clear()
        menu.open = True

    def choose_side(team):
        nonlocal choosing, round_number
        player.team = team
        player.name = profile.nickname
        player.kills = 0
        player.deaths = 0
        feed_labels.clear()
        player.hp = 100
        inv.money = 800
        inv.reset(team)
        enemy_team = "CT" if team == "T" else "T"
        bot_looks = [*LOOKS[team][1:], *LOOKS[enemy_team]]
        bots[:] = [Bot(team if i < 6 else enemy_team, f"bot{i + 1}") for i, _ in enumerate(bot_looks)]
        for bot, look in zip(bots, bot_looks):
            bot.look = look
        tags.clear()
        score["T"] = score["CT"] = round_number = 0
        choosing = False
        new_round()

    lobby = MainMenu((WIDTH, HEIGHT), world, settings, profile)
    in_lobby = True
    choosing = False
    if not play_intro():
        running = False

    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        clicked = False
        released = 0
        for event in pygame.event.get():
            slot_before = inv.slot
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
                show_scoreboard = True
            elif event.type == pygame.KEYUP and event.key == pygame.K_TAB:
                show_scoreboard = False
            elif in_lobby:
                if event.type == pygame.KEYDOWN and lobby.handle_keydown(event):
                    pass
                elif event.type == pygame.TEXTINPUT:
                    lobby.handle_text_input(event.text)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = not lobby.back()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    outcome = lobby.click(event.pos)
                    running = outcome != "quit"
                    if outcome == "display":
                        snapshot = lobby.snapshot()
                        open_window()
                        lobby = MainMenu((WIDTH, HEIGHT), world, settings, profile)
                        lobby.restore(snapshot)
                        break
                elif event.type == pygame.MOUSEWHEEL:
                    lobby.wheel(event.y)
            elif choosing:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        choose_side("T")
                    elif event.key == pygame.K_2:
                        choose_side("CT")
                    elif event.key == pygame.K_ESCAPE:
                        choosing, in_lobby = False, True
                        lobby.open()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for team, rect in side_buttons.items():
                        if rect.collidepoint(event.pos):
                            choose_side(team)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if menu.open:
                        menu.open = False
                    else:
                        in_lobby = True
                        lobby.open()
                        profile.save()
                elif event.key == pygame.K_b:
                    menu.open = not menu.open and player.alive and (game_round.freeze > 0 or
                                game_round.timer > 95 and not game_round.bomb)
                    show_big_map = False
                elif event.key == pygame.K_RETURN and game_round.freeze:
                    game_round.freeze = 0.01
                    menu.open = False
                elif event.key == pygame.K_F1:
                    inv.money = MAX_MONEY
                elif menu.open:
                    menu.handle(event, inv)
                elif pygame.K_1 <= event.key <= pygame.K_4:
                    inv.select(event.key - pygame.K_0)
                elif event.key == pygame.K_r:
                    gunner.reload(inv.active)
                elif event.key == pygame.K_q:
                    inv.select(last_slot)
                elif event.key == pygame.K_m:
                    show_big_map = not show_big_map
                elif event.key == pygame.K_t:
                    choosing = True
                    menu.open = False
            elif menu.open:
                menu.handle(event, inv)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicked = True
                if inv.slot == 4:
                    aiming = 1
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                if inv.slot == 4:
                    aiming = 3
            elif event.type == pygame.MOUSEBUTTONUP and event.button == aiming:
                released = aiming

            if inv.slot != slot_before:
                last_slot = slot_before

        if in_lobby:
            if lobby.update(dt) == "start":
                in_lobby, choosing = False, True
            else:
                capture(False)
                lobby.draw(screen)
                pygame.display.flip()
                continue

        if choosing:
            capture(False)
            pygame.mouse.set_visible(True)
            screen.fill((24, 26, 32))

            vignette = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            vignette.fill((8, 12, 18, 170))
            screen.blit(vignette, (0, 0))

            title = get_font(max(24, int(48 * min(WIDTH / 1280, HEIGHT / 720))), bold=True).render(
                "ВЫБЕРИТЕ СТОРОНУ", True, (242, 244, 248))
            screen.blit(title, title.get_rect(center=(WIDTH // 2, int(HEIGHT * .08))))

            for key, (team, rect) in enumerate(side_buttons.items(), 1):
                hovered = rect.collidepoint(pygame.mouse.get_pos())
                team_color = (210, 138, 58) if team == "T" else (80, 145, 215)
                team_dark = (82, 48, 24) if team == "T" else (28, 58, 92)

                panel = pygame.Surface(rect.size, pygame.SRCALPHA)
                panel.fill((18, 22, 30, 235))

                if team == "T":
                    crop = pygame.Rect(int(COLS * TILE * .62), int(ROWS * TILE * .18),
                                       int(COLS * TILE * .38), int(ROWS * TILE * .64))
                else:
                    crop = pygame.Rect(0, int(ROWS * TILE * .18),
                                       int(COLS * TILE * .38), int(ROWS * TILE * .64))
                crop.clamp_ip(world.get_rect())
                map_part = pygame.transform.smoothscale(world.subsurface(crop), rect.size)
                map_part.set_alpha(75)
                panel.blit(map_part, (0, 0))

                shade = pygame.Surface(rect.size, pygame.SRCALPHA)
                shade.fill((*team_dark, 112))
                for y in range(rect.h):
                    alpha = int(190 * (1 - y / rect.h))
                    pygame.draw.line(shade, (*team_dark, alpha), (0, y), (rect.w, y))
                panel.blit(shade, (0, 0))

                pygame.draw.rect(panel, (*team_color, 220 if hovered else 155),
                                 panel.get_rect(), max(2, int(min(rect.w, rect.h) * .009)))
                accent_y = rect.h - int(rect.h * (.26 if hovered else .22))
                pygame.draw.rect(panel, (*team_color, 210),
                                 (0, accent_y, rect.w, rect.h - accent_y))

                screen.blit(panel, rect)

                name_font = get_font(max(38, int(rect.h * .11)), bold=True)
                name = name_font.render(team, True, (255, 255, 255))
                screen.blit(name, name.get_rect(center=(rect.centerx, rect.y + int(rect.h * .17))))

                task = "ЗАЛОЖИТЬ БОМБУ" if team == "T" else "ОБЕЗВРЕДИТЬ БОМБУ"
                sub_font = get_font(max(16, int(rect.h * .035)))
                sub = sub_font.render(task, True, (255, 255, 255))
                screen.blit(sub, sub.get_rect(center=(rect.centerx, rect.y + int(rect.h * .27))))

                hint_font = get_font(max(14, int(rect.h * .028)))
                hint = hint_font.render(f"{key}  —  выбрать", True, (235, 238, 242))
                hint_bg = pygame.Rect(0, 0, hint.get_width() + int(rect.w * .08),
                                      hint.get_height() + int(rect.h * .025))
                hint_bg.center = (rect.centerx, rect.bottom - int(rect.h * .10))
                pygame.draw.rect(screen, (*team_dark, 225), hint_bg,
                                 border_radius=max(4, int(rect.h * .008)))
                pygame.draw.rect(screen, (*team_color, 255), hint_bg,
                                 max(1, int(rect.h * .004)), border_radius=max(4, int(rect.h * .008)))
                screen.blit(hint, hint.get_rect(center=hint_bg.center))
            pygame.display.flip()
            continue

        player.name = profile.nickname
        capture(not menu.open)
        pygame.mouse.set_visible(menu.open)
        keys = pygame.key.get_pressed()
        planting = keys[pygame.K_e] and not menu.open and game_round.action(player) != ""
        frozen = game_round.freeze > 0
        dx = keys[pygame.K_d] - keys[pygame.K_a]
        dy = keys[pygame.K_s] - keys[pygame.K_w]
        if not menu.open and not planting and not frozen and player.alive:
            player.move(grid, dx, dy, keys[pygame.K_LSHIFT], dt)

        if player.alive:
            eye = player
        else:
            if not (watched and watched.alive):
                watched = next((b for b in bots if b.team == player.team and b.alive), None)
            eye = watched or player
        cam_x = max(0, min(eye.x - VW / 2, COLS * TILE - VW))
        cam_y = max(0, min(eye.y - VH / 2, ROWS * TILE - VH))
        px, py = player.x - cam_x, player.y - cam_y
        mx, my = pygame.mouse.get_pos()
        if player.alive:
            player.angle = math.atan2(my / ZOOM - py, mx / ZOOM - px)

        was_alive = [u for u in [player, *bots] if u.alive]
        weapon = inv.active
        gunner.update(dt, weapon)
        enemies = [b for b in bots if b.team != player.team]
        alive_before = [b for b in enemies if b.alive]
        can_act = player.alive and not frozen and not menu.open and not show_big_map
        holding = pygame.mouse.get_pressed()[0] and gunner.is_auto(weapon)
        if can_act and not planting and (clicked or holding):
            target_health = {target: target.hp for target in alive_before}
            shots = gunner.fire(grid, player.x, player.y, player.angle, weapon,
                                enemies, bool(dx or dy))
            fx.add_shots(shots, player.angle, weapon)
            for shot in shots:
                if shot.target:
                    shot.target.last_source, shot.target.last_weapon = player, weapon
                profile.record_shot(weapon, bool(shot.target))
            for target, health in target_health.items():
                if target.last_source is player and target.hp < health:
                    profile.record_damage(health - target.hp)
            for t in alive_before[:]:
                if not t.alive:
                    alive_before.remove(t)
                    pay(inv, kill_reward(weapon))
                    notice, notice_for = f"Убийство: +${kill_reward(weapon)}", 2.0
            if shots and weapon == "Zeus x27":
                inv.gear.discard("Zeus x27")
                inv.index = 0
        if not can_act or inv.slot != 4:
            aiming = 0
        elif released and aiming:
            nades.throw(inv.active, player.x, player.y, player.angle, FAR if released == 1 else SHORT, owner=player)
            inv.use_grenade()
            aiming = 0
        if can_act:
            profile.record_weapon_use(weapon, dt)
        player.armor = bool({"Бронежилет", "Броня + шлем"} & inv.gear)
        player.blind = max(0.0, player.blind - dt)
        player.pain = max(0.0, player.pain - dt)
        grenade_health = {bot: bot.hp for bot in enemies if bot.alive}
        nades.update(grid, dt, player, bots)
        for bot, health in grenade_health.items():
            if bot.last_source is player and bot.hp < health:
                profile.record_damage(health - bot.hp)
        art.handle(nades.events, fx)
        for bot in alive_before:
            if not bot.alive and bot.last_source is player:
                pay(inv, 300)
                notice, notice_for = "Убийство гранатой: +$300", 2.0

        smokes = nades.smokes()
        units = [player, *bots]
        working = [player] if planting else []
        if not frozen:
            squad.update(grid, dt, bots)
        for bot in bots:
            if not bot.alive or frozen:
                continue
            foes = [u for u in units if u.team != bot.team]
            engaged, shots = bot.fight(grid, dt, foes, smokes)
            fx.add_shots(shots, bot.angle, bot.weapon, own=False)
            for shot in shots:
                if shot.target:
                    shot.target.last_source, shot.target.last_weapon = bot, bot.weapon
            if not engaged and not game_round.result:
                friends = [u for u in units if u.team == bot.team and u is not bot]
                if squad.act(grid, dt, bot, game_round, friends, nades):
                    working.append(bot)

        kits = [player] if "Набор сапёра" in inv.gear else []
        events = game_round.update(dt, units, working, kits)
        if frozen and not game_round.freeze:
            menu.open = False
        if "planted" in events:
            if player.team == "T":
                pay(inv, PLANT_BONUS)
            notice, notice_for = "Бомба заложена!", 3.0
        if "exploded" in events:
            bx, by = game_round.bomb
            art.handle([("boom", bx, by), ("flash", bx, by)], fx)
            for who in units:
                if who.alive and math.dist((who.x, who.y), (bx, by)) < 450:
                    who.last_source, who.last_weapon = None, "Бомба"
                    who.hurt(500)
        if "finished" in events:
            score[game_round.winner] += 1
            reward = WIN_BONUS if game_round.winner == player.team else LOSS_BONUS
            pay(inv, reward)
            notice, notice_for = f"За раунд: +${reward}", 4.0
        for victim in was_alive:
            if not victim.alive:
                feed.append([victim.last_source, victim.last_weapon or "?", victim, 6.0])
                victim.deaths += 1
                if victim.last_source in units:
                    victim.last_source.kills += 1
                if victim is player:
                    profile.record_death()
                    round_deaths += 1
                if victim.last_source is player:
                    profile.record_kill(victim.last_weapon or weapon)
                    round_kills += 1
        if "finished" in events:
            profile.record_round(
                game_round.winner == player.team,
                (score["T"], score["CT"]),
                round_kills,
                round_deaths,
            )
            profile.save()
        elif any(not victim.alive and (victim is player or victim.last_source is player) for victim in was_alive):
            profile.save()
        del feed[:-6]
        for entry in feed:
            entry[3] -= dt
        feed[:] = [entry for entry in feed if entry[3] > 0]
        if "new_round" in events:
            new_round()
        notice_for -= dt
        fx.update(dt)

        cam_x = round(cam_x + random.uniform(-fx.shake, fx.shake))
        cam_y = round(cam_y + random.uniform(-fx.shake, fx.shake))
        px, py = player.x - cam_x, player.y - cam_y

        scene.fill((22, 22, 26))
        scene.blit(world, (-cam_x, -cam_y))
        smokes = nades.smokes()
        darkness = max(0.0, min(1.0, (5.0 - game_round.freeze) / 5.0))
        vision.draw(scene, open_view, eye.x, eye.y, eye.angle, cam_x, cam_y, smokes, darkness)
        art.draw_ground(scene, nades, cam_x, cam_y)
        visible = []
        for bot in bots:
            ally = bot.team == player.team
            if not bot.alive or not (ally or abs(bot.x - eye.x) < VW and abs(bot.y - eye.y) < VH and
                                     can_see(grid, eye.x, eye.y, eye.angle, bot.x, bot.y, bot.RADIUS, smokes)):
                continue
            visible.append(bot)
            pos = (bot.x - cam_x, bot.y - cam_y)
            draw_soldier(scene, bot.look, bot.weapon, pos[0], pos[1], bot.angle, bot.flash > 0)
            mark = (90, 235, 120) if ally else (255, 80, 70)
            if bot.name not in tags:
                tags[bot.name] = tag_font.render(bot.name, True, mark)
            tag = tags[bot.name]
            scene.blit(tag, (pos[0] - tag.get_width() // 2, pos[1] - 41))
            pygame.draw.rect(scene, (40, 40, 40), (pos[0] - 15, pos[1] - 24, 30, 4))
            pygame.draw.rect(scene, mark, (pos[0] - 15, pos[1] - 24, 30 * bot.hp / 100, 4))
        if game_round.dropped and (player.team == "T" or
                                   can_see(grid, eye.x, eye.y, eye.angle, *game_round.dropped, 8, smokes)):
            bx, by = game_round.dropped[0] - cam_x, game_round.dropped[1] - cam_y
            pygame.draw.rect(scene, (190, 160, 90), (bx - 8, by - 6, 16, 12))
            pygame.draw.rect(scene, (255, 220, 60), (bx - 11, by - 9, 22, 18), 1)
        carrier = game_round.carrier
        if carrier and carrier.alive and player.team == "T" and carrier is not player:
            pygame.draw.rect(scene, (255, 200, 40), (carrier.x - cam_x + 18, carrier.y - cam_y - 26, 8, 7))
        if game_round.bomb and not game_round.result:
            bx, by = game_round.bomb[0] - cam_x, game_round.bomb[1] - cam_y
            pygame.draw.rect(scene, (30, 30, 30), (bx - 11, by - 8, 22, 16))
            pygame.draw.rect(scene, (190, 160, 90), (bx - 8, by - 5, 10, 10))
            beep = (beep + dt * (1 + (40 - game_round.timer) / 8)) % 1
            pygame.draw.circle(scene, (255, 40, 40) if beep < .3 else (90, 20, 20), (bx + 6, by), 4)

        color = (230, 170, 60) if player.team == "T" else (80, 150, 230)
        if player.alive:
            pygame.draw.circle(scene, (255, 255, 255), (px, py), 20, 1)
            draw_soldier(scene, LOOKS[player.team][0], inv.active, px, py, player.angle, player.pain > .2)
        else:
            pygame.draw.circle(scene, (70, 70, 70), (px, py), player.RADIUS)
        if inv.slot == 4:
            hand = art.models[inv.active]
            if player.alive:
                held = pygame.transform.rotozoom(hand, 0, .6)
                scene.blit(held, held.get_rect(center=(px + math.cos(player.angle) * 17,
                                                        py + math.sin(player.angle) * 17)))
        art.draw_air(scene, nades, cam_x, cam_y, dt)
        fx.draw(scene, cam_x, cam_y)
        if aiming:
            speed = FAR if aiming == 1 else SHORT
            path = preview(grid, inv.active, player.x, player.y, player.angle, speed)
            for gx, gy in path:
                pygame.draw.circle(scene, (255, 255, 255), (gx - cam_x, gy - cam_y), 2)
            pygame.draw.circle(scene, (255, 255, 255), (path[-1][0] - cam_x, path[-1][1] - cam_y), 8, 1)
        if player.pain and player.alive:
            pygame.draw.rect(scene, (200, 30, 30), (0, 0, VW, VH), 5)
        if player.blind and player.alive:
            white.set_alpha(min(255, int(player.blind * 200)))
            scene.blit(white, (0, 0))

        pygame.transform.scale(scene, (WIDTH, HEIGHT), screen)

        width = Hud.radar_width(HEIGHT, settings)
        if width != radar_width:
            radar_width, radar = width, pygame.transform.smoothscale(world, (width, int(width * ROWS / COLS)))
        if show_big_map:
            fit = min((WIDTH - 20) / COLS, (HEIGHT - 20) / ROWS)
            view = pygame.transform.smoothscale(world, (int(COLS * fit), int(ROWS * fit)))
            ox, oy = (WIDTH - view.get_width()) // 2, (HEIGHT - view.get_height()) // 2
            scale = fit / TILE
            screen.blit(view, (ox, oy))
            for bot in visible:
                dot = (80, 230, 110) if bot.team == player.team else (255, 60, 60)
                pygame.draw.circle(screen, dot, (ox + bot.x * scale, oy + bot.y * scale), 3)
            pygame.draw.circle(screen, (255, 255, 255), (ox + player.x * scale, oy + player.y * scale), 4)
            if game_round.bomb:
                pygame.draw.circle(screen, (255, 40, 40),
                                   (ox + game_round.bomb[0] * scale, oy + game_round.bomb[1] * scale), 5)

        if inv.slot == 4:
            icon = art.models[inv.active]
        else:
            if inv.active not in icons:
                icons[inv.active] = sprite(inv.active, 1.4)
            icon = icons[inv.active]
        ratio = radar_width / (COLS * TILE)
        dots = [(int(b.x * ratio), int(b.y * ratio), (80, 230, 110) if b.team == player.team else (255, 60, 60), 3)
                for b in visible]
        if game_round.bomb:
            dots.append((int(game_round.bomb[0] * ratio), int(game_round.bomb[1] * ratio), (255, 40, 40), 5))
        dots.append((int(player.x * ratio), int(player.y * ratio), (255, 255, 255), 4))

        alive = {t: sum(u.alive and u.team == t for u in [player, *bots]) for t in ("T", "CT")}
        clock_text = f"{int(game_round.timer) // 60}:{int(game_round.timer) % 60:02d}"
        bomb_ticking = bool(game_round.bomb and not game_round.result)
        if bomb_ticking:
            clock_text = f"БОМБА {math.ceil(game_round.timer)}"
        action = game_round.action(player)
        word = "заложить бомбу" if action == "plant" else "разминировать"
        part = 0.0
        if action and game_round.progress.get(player):
            part = game_round.progress[player] / game_round.need(action, "Набор сапёра" in inv.gear)
        freeze_text = ""
        if game_round.freeze:
            freeze_text = (f"До начала раунда: {math.ceil(game_round.freeze)} с   (Enter - начать сразу)" if menu.open
                           else f"Закупка (B): {math.ceil(game_round.freeze)} с")
        carrier_text = ""
        if game_round.carrier is player:
            carrier_text = "Бомба у вас: донесите на точку A или B и удерживайте E"
        feed_rows = [(killer.name if killer else "", killer.team if killer else "", used, victim.name, victim.team,
                      killer is player or victim is player) for killer, used, victim, _ in feed]
        scoreboard_rows = [
            (unit.name, unit.team, unit.kills, unit.deaths, unit.alive)
            for unit in sorted([player, *bots], key=lambda unit: (-unit.kills, unit.deaths, unit.name))
        ]
        state = HudState(
            team=player.team, hp=player.hp, armor=100 if player.armor else 0, money=inv.money, weapon=inv.active,
            clip=gunner.clip(inv.active), reloading=bool(gunner.reloading), icon=icon,
            slots=[(n, inv.slot_items(n), inv.index if n == inv.slot else -1) for n in range(1, 5)],
            timer_text=clock_text, timer_red=bomb_ticking, round_label=f"РАУНД {round_number}",
            score=(score["T"], score["CT"]), alive=(alive["T"], alive["CT"]), freeze_text=freeze_text,
            show_scoreboard=show_scoreboard, scoreboard=scoreboard_rows, player_name=player.name,
            notice=notice if notice_for > 0 else "",
            dead_text="" if player.alive else f"Вы погибли. Наблюдаете: {eye.name if eye is not player else '-'}",
            action_text=f"Удерживайте E - {word}" if action else "", progress=part, result=game_round.result or "",
            carrier_text=carrier_text, feed=feed_rows, radar=None if show_big_map else radar, radar_dots=dots,
            area=area_name(player.x, player.y), fps=clock.get_fps() if settings.show_fps else None,
            hint="B - закупка   ·   E - бомба   ·   R - перезарядка   ·   M - карта   ·   T - сторона   ·   Esc - меню")
        hud.draw(hud_layer, state, settings)
        screen.blit(hud_layer, (0, 0))
        if player.alive and not menu.open:
            crosshair.draw(screen, mx, my, settings, gunner.recoil * 120)
        if menu.open:
            menu.draw(screen, inv)
        pygame.display.flip()

    profile.save()
    pygame.quit()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import os
        import traceback
        report = traceback.format_exc()
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "error.txt")
        with open(path, "w", encoding="utf-8") as file:
            file.write(report)
        print(report)
        print("Ошибка сохранена в файл:", path)
        input("Нажмите Enter, чтобы закрыть...")
