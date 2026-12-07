"""Тактический шутер, вид сверху. Этап 1: карта и движение.

Установка: pip install pygame
Запуск:    python gameplay/game.py
"""
import math
import random
import sys

from gameplay.bots import Bot, Squad
from gameplay.combat import Gunner
from gameplay.match import LOSS_BONUS, PLANT_BONUS, WIN_BONUS, Round, kill_reward, pay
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
    WIDTH, HEIGHT = pygame.display.get_desktop_sizes()[0]
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    pygame.display.set_caption("Тактический шутер - этап 1")
    ZOOM = max(1.0, round(HEIGHT / 540 * 2) / 2)
    VW, VH = round(WIDTH / ZOOM), round(HEIGHT / ZOOM)
    scene = pygame.Surface((VW, VH)).convert()
    clock = pygame.time.Clock()
    from assets.fonts import get_font
    font = get_font(20)
    big = get_font(72)

    grid = build_grid()
    open_view = sight_grid(grid)
    feed = []
    player = Player("T")
    inv = Inventory(player.team)
    menu = BuyMenu()
    gunner = Gunner()
    fx = Effects((VW, VH))
    vision = Vision((VW, VH))
    nades = GrenadeWorld()
    art = GrenadeArt((VW, VH))
    white = pygame.Surface((VW, VH))
    white.fill((255, 255, 255))
    aiming = 0
    tags = {}
    feed_labels = {}
    tag_font = get_font(13)
    icons = {}
    bots = []
    squad = None
    score = {"T": 0, "CT": 0}
    round_number = 0
    watched = None

    world = pygame.Surface((COLS * TILE, ROWS * TILE)).convert()
    draw_map(PygamePaint(world), grid, AREAS, BOXES, SITES)
    for letter, site in SITES.items():
        rect = pygame.Rect(*(v * TILE for v in site))
        label = big.render(letter, True, (214, 66, 48))
        world.blit(label, label.get_rect(center=rect.center))

    radar = pygame.transform.smoothscale(world, (COLS * 3, ROWS * 3))
    show_big_map = False
    last_slot = 3
    running = True
    choosing = True
    game_round = Round(SITES)
    side_buttons = {"T": pygame.Rect(WIDTH // 2 - 320, HEIGHT // 2 - 80, 300, 160),
                    "CT": pygame.Rect(WIDTH // 2 + 20, HEIGHT // 2 - 80, 300, 160)}
    notice, notice_for, beep = "", 0.0, 0.0

    def new_round():
        nonlocal game_round, aiming, squad, round_number, watched
        round_number += 1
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
        player.name = "Вы"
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

    lobby = MainMenu((WIDTH, HEIGHT), world)
    in_lobby = True
    choosing = False

    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        clicked = False
        released = 0
        for event in pygame.event.get():
            slot_before = inv.slot
            if event.type == pygame.QUIT:
                running = False
            elif in_lobby:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = not lobby.back()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    running = lobby.click(event.pos) != "quit"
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
                lobby.draw(screen)
                pygame.display.flip()
                continue

        if choosing:
            screen.fill((24, 26, 32))
            title = big.render("ВЫБЕРИТЕ СТОРОНУ", True, (240, 240, 240))
            screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 220))
            for key, (team, rect) in enumerate(side_buttons.items(), 1):
                hovered = rect.collidepoint(pygame.mouse.get_pos())
                base = (200, 140, 45) if team == "T" else (55, 115, 190)
                pygame.draw.rect(screen, base, rect)
                pygame.draw.rect(screen, (255, 255, 255), rect, 4 if hovered else 1)
                name = big.render(team, True, (255, 255, 255))
                screen.blit(name, (rect.x + 150 - name.get_width() // 2, rect.y + 25))
                task = "заложить бомбу" if team == "T" else "обезвредить бомбу"
                sub = font.render(f"{key} - {task}", True, (255, 255, 255))
                screen.blit(sub, (rect.x + 150 - sub.get_width() // 2, rect.y + 120))
            pygame.display.flip()
            continue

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
            shots = gunner.fire(grid, player.x, player.y, player.angle, weapon,
                                enemies, bool(dx or dy))
            fx.add_shots(shots, player.angle, weapon)
            for shot in shots:
                if shot.target:
                    shot.target.last_source, shot.target.last_weapon = player, weapon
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
        player.armor = bool({"Бронежилет", "Броня + шлем"} & inv.gear)
        player.blind = max(0.0, player.blind - dt)
        player.pain = max(0.0, player.pain - dt)
        nades.update(grid, dt, player, bots)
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
        if inv.slot == 4:
            screen.blit(pygame.transform.scale(art.models[inv.active], (48, 64)), (WIDTH - 60, HEIGHT - 155))
        else:
            if inv.active not in icons:
                icons[inv.active] = sprite(inv.active, 1.4)
            if icons[inv.active]:
                screen.blit(icons[inv.active], (WIDTH - 206, HEIGHT - 160))

        gap = 5 + gunner.recoil * 120
        for ox_, oy_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            pygame.draw.line(screen, (80, 255, 120), (mx + ox_ * gap, my + oy_ * gap),
                             (mx + ox_ * (gap + 7), my + oy_ * (gap + 7)), 2)

        clip = gunner.clip(inv.active)
        if clip:
            status = "ПЕРЕЗАРЯДКА..." if gunner.reloading else f"{clip[0]} / {clip[1]}"
            label = font.render(f"{inv.active}   {status}", True, (255, 255, 255), (0, 0, 0))
            screen.blit(label, (WIDTH - label.get_width() - 10, HEIGHT - 85))

        if show_big_map:
            fit = min((WIDTH - 20) / COLS, (HEIGHT - 20) / ROWS)
            view = pygame.transform.smoothscale(world, (int(COLS * fit), int(ROWS * fit)))
            ox, oy = (WIDTH - view.get_width()) // 2, (HEIGHT - view.get_height()) // 2
            scale = fit / TILE
        else:
            view, ox, oy, scale = radar, 10, 10, 3 / TILE
        screen.blit(view, (ox, oy))
        for bot in visible:
            dot = (80, 230, 110) if bot.team == player.team else (255, 60, 60)
            pygame.draw.circle(screen, dot, (ox + bot.x * scale, oy + bot.y * scale), 3)
        pygame.draw.circle(screen, (255, 255, 255), (ox + player.x * scale, oy + player.y * scale), 4)

        info = f"{player.team} | {area_name(player.x, player.y)} | B - закупка, E - бомба, R - перезарядка, M - карта, T - сторона, Esc - меню"
        text = font.render(info, True, (255, 255, 255), (0, 0, 0))
        screen.blit(text, (10, HEIGHT - 30))
        parts = []
        for slot in range(1, 5):
            names = inv.slot_items(slot)
            shown = [f"[{n}]" if slot == inv.slot and i == inv.index else n for i, n in enumerate(names)]
            parts.append(f"{slot}: {', '.join(shown) or '-'}")
        hud = f"FPS {clock.get_fps():.0f} | HP {player.hp} | ${inv.money} | " + "  ".join(parts)
        screen.blit(font.render(hud, True, (235, 185, 70), (0, 0, 0)), (10, HEIGHT - 55))
        if game_round.bomb:
            pygame.draw.circle(screen, (255, 40, 40),
                               (ox + game_round.bomb[0] * scale, oy + game_round.bomb[1] * scale), 5)

        def centered(value, y, col=(255, 255, 255)):
            label = font.render(value, True, col, (0, 0, 0))
            screen.blit(label, (WIDTH // 2 - label.get_width() // 2, y))

        alive = {t: sum(u.alive and u.team == t for u in [player, *bots]) for t in ("T", "CT")}
        clock_text = f"{int(game_round.timer) // 60}:{int(game_round.timer) % 60:02d}"
        if game_round.bomb and not game_round.result:
            clock_text = f"БОМБА {math.ceil(game_round.timer)}"
        centered(f"T {score['T']} ({alive['T']} жив.)   {clock_text}   CT {score['CT']} ({alive['CT']} жив.)", 12)
        if game_round.freeze:
            centered(f"Закупка (B): {math.ceil(game_round.freeze)} с", 76, (235, 185, 70))
        if not player.alive:
            centered(f"Вы погибли. Наблюдаете: {eye.name if eye is not player else '-'}", 108, (255, 120, 120))
        action = game_round.action(player)
        if action:
            word = "заложить бомбу" if action == "plant" else "разминировать"
            centered(f"Удерживайте E - {word}", HEIGHT - 130)
            if game_round.progress.get(player):
                part = game_round.progress[player] / game_round.need(action, "Набор сапёра" in inv.gear)
                pygame.draw.rect(screen, (40, 40, 40), (WIDTH // 2 - 150, HEIGHT - 100, 300, 14))
                pygame.draw.rect(screen, (235, 185, 70), (WIDTH // 2 - 150, HEIGHT - 100, 300 * part, 14))
        if notice_for > 0:
            centered(notice, 44, (120, 230, 120))
        if game_round.result:
            centered(game_round.result, HEIGHT // 2 - 80, (235, 185, 70))
        for row, (killer, used, victim, _) in enumerate(feed):
            parts = [(killer.name if killer else "", killer), (f"  [{used}]  ", None), (victim.name, victim)]
            labels = []
            for value, who in parts:
                key = (value, who.team if who else "")
                if key not in feed_labels:
                    tone = (235, 235, 235) if not who else (240, 185, 70) if who.team == "T" else (110, 175, 255)
                    feed_labels[key] = tag_font.render(value, True, tone)
                labels.append(feed_labels[key])
            width = sum(label.get_width() for label in labels) + 16
            x, y = WIDTH - width - 12, 12 + row * 24
            screen.fill((20, 20, 24), (x, y, width, 21))
            if killer is player or victim is player:
                pygame.draw.rect(screen, (220, 60, 50), (x, y, width, 21), 2)
            x += 8
            for label in labels:
                screen.blit(label, (x, y + 3))
                x += label.get_width()
        if game_round.carrier is player:
            centered("Бомба у вас: донесите на точку A или B и удерживайте E", HEIGHT - 160, (255, 200, 40))
        if menu.open:
            menu.draw(screen, inv)
            if game_round.freeze:
                centered(f"До начала раунда: {math.ceil(game_round.freeze)} с   (Enter - начать сразу)",
                         10, (255, 220, 90))
        pygame.display.flip()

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
