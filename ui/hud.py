"""Худ и прицел. Рисуются на прозрачном слое, поэтому одни и те же функции
работают и в бою, и в окне предпросмотра в настройках."""
import pygame

from assets.fonts import get_font

TEAM_COLORS = {"T": (240, 185, 70), "CT": (110, 175, 255)}
PANEL = (12, 16, 24, 190)
PANEL_FAINT = (12, 16, 24, 110)
WHITE, DIM, RED, MONEY = (245, 247, 250), (150, 160, 176), (255, 84, 72), (240, 204, 90)
PIP_OFF = (58, 64, 78)


class HudState:
    """Всё, что худу нужно знать о происходящем."""

    def __init__(self, **values):
        self.team = "T"
        self.hp, self.armor, self.money = 100, 0, 0
        self.weapon, self.clip, self.reloading, self.icon = "", None, False, None
        self.slots = []            # [(номер слота, [названия], индекс выбранного или -1)]
        self.timer_text, self.timer_red, self.round_label = "0:00", False, ""
        self.score, self.alive = (0, 0), (0, 0)      # (T, CT)
        self.show_scoreboard = False
        self.scoreboard = []       # [(имя, команда, убийства, смерти, жив)]
        self.player_name = ""
        self.freeze_text = self.notice = self.dead_text = self.action_text = ""
        self.result = self.carrier_text = self.hint = ""
        self.progress = 0.0
        self.feed = []             # [(киллер, команда, оружие, жертва, команда, про_вас)]
        self.radar, self.radar_dots, self.area, self.fps = None, [], "", None
        self.__dict__.update(values)


class Hud:
    def __init__(self):
        self.fonts, self.texts, self.icons = {}, {}, {}
        self.u = 1.0

    # ---------- мелочи
    def font(self, size, bold=True):
        px = max(8, int(size * self.u))
        if (px, bold) not in self.fonts:
            self.fonts[(px, bold)] = get_font(px, bold=bold)
        return self.fonts[(px, bold)]

    def label(self, value, font, color):
        key = (value, id(font), color)
        if key not in self.texts:
            if len(self.texts) > 700:
                self.texts.clear()
            self.texts[key] = font.render(value, True, color)
        return self.texts[key]

    def text(self, layer, value, size, color, x, y, anchor="l", bold=True):
        font = self.font(size, bold)
        image = self.label(value, font, color)
        left = x - image.get_width() // 2 if anchor == "c" else x - image.get_width() if anchor == "r" else x
        shadow = self.label(value, font, (0, 0, 0))
        layer.blit(shadow, (left + max(1, int(self.u)), y + max(1, int(self.u))))
        layer.blit(image, (left, y))
        return pygame.Rect(left, y, image.get_width(), image.get_height())

    def box(self, layer, rect, accent=None, fill=PANEL, edge=(255, 255, 255, 30)):
        layer.fill(fill, rect)
        pygame.draw.rect(layer, edge, rect, 1)
        if accent:
            pygame.draw.rect(layer, (*accent, 255), (rect.x, rect.y, max(2, int(3 * self.u)), rect.h))

    def pill(self, layer, value, size, color, cy, cx):
        font = self.font(size)
        image = self.label(value, font, color)
        pad = int(14 * self.u)
        rect = pygame.Rect(0, 0, image.get_width() + pad * 2, image.get_height() + int(10 * self.u))
        rect.center = (cx, cy)
        self.box(layer, rect, fill=PANEL)
        layer.blit(image, (rect.x + pad, rect.y + int(5 * self.u)))
        return rect

    def scaled_icon(self, icon, max_w, max_h):
        ratio = min(max_w / icon.get_width(), max_h / icon.get_height())
        size = (max(1, int(icon.get_width() * ratio)), max(1, int(icon.get_height() * ratio)))
        key = (id(icon), size)
        if key not in self.icons:
            if len(self.icons) > 40:
                self.icons.clear()
            self.icons[key] = pygame.transform.smoothscale(icon, size)
        return self.icons[key]

    @staticmethod
    def radar_width(height, cfg):
        return int(250 * max(.35, height / 1080 * cfg.hud_scale))

    # ---------- главный вызов
    def draw(self, layer, st, cfg):
        layer.fill((0, 0, 0, 0))
        w, h = layer.get_size()
        self.u = u = max(.35, h / 1080 * cfg.hud_scale)
        accent = tuple(cfg.hud_color)
        self.scores(layer, st, w, u)
        self.vitals(layer, st, w, h, u, accent)
        self.ammo(layer, st, w, h, u, accent)
        self.radar(layer, st, u, accent)
        self.kill_feed(layer, st, w, u)
        self.prompts(layer, st, w, h, u, accent)
        if st.show_scoreboard:
            self.scoreboard_draw(layer, st, w, h, u)
        if st.hint:
            self.text(layer, st.hint, 13, DIM, w // 2, h - int(26 * u), "c", bold=False)
        layer.set_alpha(int(255 * cfg.hud_opacity))

    # ---------- блоки
    def scores(self, layer, st, w, u):
        total, height = int(520 * u), int(64 * u)
        left = (w - total) // 2
        top = int(14 * u)
        side, middle = int(190 * u), total - int(380 * u)
        parts = (("CT", pygame.Rect(left, top, side, height)),
                 ("T", pygame.Rect(left + total - side, top, side, height)))
        for team, rect in parts:
            tone = TEAM_COLORS[team]
            self.box(layer, rect, accent=tone)
            score = st.score[1 if team == "CT" else 0]
            alive = st.alive[1 if team == "CT" else 0]
            self.text(layer, team, 15, tone, rect.x + int(16 * u), rect.y + int(8 * u))
            self.text(layer, str(score), 34, WHITE, rect.centerx + int(20 * u), rect.y + int(3 * u), "c")
            pip_w, pip_gap = int(13 * u), int(4 * u)
            row = 7 * pip_w + 6 * pip_gap
            x = rect.centerx + int(20 * u) - row // 2
            for i in range(7):
                color = tone if i < alive else PIP_OFF
                layer.fill((*color, 255), (x + i * (pip_w + pip_gap), rect.bottom - int(17 * u), pip_w, int(6 * u)))
            if st.team == team:
                layer.fill((*tone, 255), (rect.x, rect.bottom - int(3 * u), rect.w, int(3 * u)))
        mid = pygame.Rect(left + side, top, middle, height)
        self.box(layer, mid, fill=(8, 11, 18, 215))
        self.text(layer, st.timer_text, 30, RED if st.timer_red else WHITE, mid.centerx, mid.y + int(6 * u), "c")
        if st.round_label:
            self.text(layer, st.round_label, 12, DIM, mid.centerx, mid.bottom - int(21 * u), "c", bold=False)

    def vitals(self, layer, st, w, h, u, accent):
        rect = pygame.Rect(int(24 * u), h - int(24 * u) - int(86 * u), int(330 * u), int(86 * u))
        self.box(layer, rect, accent=accent)
        columns = ((rect.x + int(18 * u), "ЗДОРОВЬЕ", st.hp, False), (rect.x + int(176 * u), "БРОНЯ", st.armor, True))
        for x, name, value, shield in columns:
            color = RED if not shield and value <= 30 else WHITE
            self.text(layer, name, 11, DIM, x, rect.y + int(8 * u), bold=False)
            icon = pygame.Rect(x, rect.y + int(32 * u), int(24 * u), int(26 * u))
            tone = RED if color == RED else accent
            if shield:
                pygame.draw.polygon(layer, (*tone, 255), [(icon.x, icon.y), (icon.right, icon.y), (icon.right, icon.y + 14 * u),
                                                          (icon.centerx, icon.bottom), (icon.x, icon.y + 14 * u)])
            else:
                pygame.draw.rect(layer, (*tone, 255), (icon.centerx - 4 * u, icon.y, 8 * u, icon.h))
                pygame.draw.rect(layer, (*tone, 255), (icon.x, icon.centery - 4 * u, icon.w, 8 * u))
            self.text(layer, str(value), 44, color, x + int(34 * u), rect.y + int(18 * u))
            bar = pygame.Rect(x, rect.bottom - int(14 * u), int(136 * u), max(3, int(5 * u)))
            layer.fill((40, 46, 58, 255), bar)
            layer.fill((*tone, 255), (bar.x, bar.y, int(bar.w * max(0, min(100, value)) / 100), bar.h))
        money = pygame.Rect(0, 0, int(176 * u), int(44 * u))
        money.midbottom = (w // 2, h - int(46 * u))
        self.box(layer, money, accent=MONEY)
        self.text(layer, f"$ {st.money}", 26, MONEY, money.centerx, money.y + int(7 * u), "c")

    def ammo(self, layer, st, w, h, u, accent):
        rect = pygame.Rect(w - int(24 * u) - int(340 * u), h - int(24 * u) - int(100 * u), int(340 * u), int(100 * u))
        self.box(layer, rect, accent=accent)
        if st.icon:
            picture = self.scaled_icon(st.icon, int(118 * u), int(60 * u))
            layer.blit(picture, picture.get_rect(center=(rect.x + int(76 * u), rect.centery + int(6 * u))))
        self.text(layer, st.weapon, 14, DIM, rect.right - int(16 * u), rect.y + int(10 * u), "r")
        right = rect.right - int(16 * u)
        if st.reloading:
            self.text(layer, "ПЕРЕЗАРЯДКА", 22, accent, right, rect.y + int(44 * u), "r")
        elif st.clip:
            reserve = self.text(layer, f"/ {st.clip[1]}", 24, DIM, right, rect.y + int(52 * u), "r")
            self.text(layer, str(st.clip[0]), 52, WHITE if st.clip[0] else RED, reserve.x - int(8 * u),
                      rect.y + int(32 * u), "r")
        rows = [(slot, name, i == chosen) for slot, names, chosen in st.slots for i, name in enumerate(names)]
        row_h, gap = int(30 * u), int(4 * u)
        y = rect.y - int(14 * u) - len(rows) * (row_h + gap) + gap
        for slot, name, selected in rows:
            row = pygame.Rect(w - int(24 * u) - int(210 * u), y, int(210 * u), row_h)
            self.box(layer, row, accent=accent if selected else None, fill=PANEL if selected else PANEL_FAINT)
            self.text(layer, str(slot), 13, accent if selected else DIM, row.x + int(14 * u), row.y + int(6 * u))
            self.text(layer, name, 15, WHITE if selected else DIM, row.x + int(38 * u), row.y + int(5 * u),
                      bold=selected)
            y += row_h + gap

    def radar(self, layer, st, u, accent):
        if st.radar is None:
            return
        x, y = int(24 * u), int(24 * u)
        picture = st.radar
        frame = pygame.Rect(x, y, picture.get_width(), picture.get_height())
        layer.blit(picture, frame)
        for dx, dy, color, radius in st.radar_dots:
            pygame.draw.circle(layer, (*color, 255), (x + dx, y + dy), max(2, int(radius * u)))
        pygame.draw.rect(layer, (*accent, 255), frame.inflate(2, 2), 2)
        tag = pygame.Rect(x, frame.bottom + int(8 * u), frame.w, int(28 * u))
        self.box(layer, tag, accent=accent)
        self.text(layer, f"{st.team}  ·  {st.area}" if st.area else st.team, 14, WHITE,
                  tag.x + int(14 * u), tag.y + int(5 * u))
        if st.fps is not None:
            self.text(layer, f"FPS {st.fps:.0f}", 12, DIM, x + 2, tag.bottom + int(6 * u), bold=False)

    def kill_feed(self, layer, st, w, u):
        for row, (killer, killer_team, weapon, victim, victim_team, mine) in enumerate(st.feed):
            pieces = []
            if killer:
                pieces.append((killer, TEAM_COLORS.get(killer_team, WHITE)))
            pieces += [(f"  [{weapon}]  ", DIM), (victim, TEAM_COLORS.get(victim_team, WHITE))]
            font = self.font(15)
            width = sum(font.size(value)[0] for value, _ in pieces) + int(24 * u)
            rect = pygame.Rect(w - int(24 * u) - width, int(24 * u) + row * int(34 * u), width, int(30 * u))
            self.box(layer, rect, fill=PANEL, edge=(*RED, 255) if mine else (255, 255, 255, 30))
            x = rect.x + int(12 * u)
            for value, color in pieces:
                x += self.text(layer, value, 15, color, x, rect.y + int(5 * u)).w
            if mine:
                layer.fill((*RED, 255), (rect.x, rect.y, max(2, int(3 * u)), rect.h))

    def scoreboard_draw(self, layer, st, w, h, u):
        width = min(int(760 * u), w - int(40 * u))
        row_h = int(34 * u)
        header_h = int(58 * u)
        team_h = int(38 * u)
        teams = {
            "T": [row for row in st.scoreboard if row[1] == "T"],
            "CT": [row for row in st.scoreboard if row[1] == "CT"],
        }
        content_h = sum(team_h + len(teams[t]) * row_h for t in ("T", "CT"))
        height = header_h + content_h + int(20 * u)
        rect = pygame.Rect(0, 0, width, min(height, h - int(40 * u)))
        rect.center = (w // 2, h // 2)
        self.box(layer, rect, fill=(8, 11, 18, 238), edge=(255, 255, 255, 55))

        self.text(layer, "ТАБЛО", 24, WHITE, rect.centerx, rect.y + int(10 * u), "c")
        score_text = f"{st.score[0]}  :  {st.score[1]}"
        self.text(layer, score_text, 18, DIM, rect.centerx, rect.bottom - int(24 * u), "c")

        left = rect.x + int(16 * u)
        right = rect.right - int(16 * u)
        y = rect.y + header_h
        headers = ((left + int(36 * u), "ИГРОК"), (right - int(150 * u), "K"), (right - int(96 * u), "D"),
                   (right - int(46 * u), "СТАТУС"))
        for x, value in headers:
            self.text(layer, value, 11, DIM, x, y - int(24 * u), "c" if value != "ИГРОК" else "l", bold=False)

        for team in ("T", "CT"):
            tone = TEAM_COLORS[team]
            team_score = st.score[0 if team == "T" else 1]
            team_alive = st.alive[0 if team == "T" else 1]
            team_rect = pygame.Rect(rect.x + int(8 * u), y, rect.w - int(16 * u), team_h)
            self.box(layer, team_rect, accent=tone, fill=(tone[0] // 5, tone[1] // 5, tone[2] // 5, 210))
            self.text(layer, f"{team}  ·  {team_score}", 16, tone, team_rect.x + int(14 * u), team_rect.y + int(8 * u))
            self.text(layer, f"в живых: {team_alive}", 12, DIM,
                      team_rect.right - int(12 * u), team_rect.y + int(10 * u), "r", bold=False)
            y += team_h

            for name, _, kills, deaths, alive in teams[team]:
                row = pygame.Rect(rect.x + int(8 * u), y, rect.w - int(16 * u), row_h)
                fill = (38, 44, 58, 220) if not alive else (18, 22, 32, 220)
                pygame.draw.rect(layer, fill, row)
                pygame.draw.rect(layer, (255, 255, 255, 18), row, 1)
                state_color = (120, 230, 140) if alive else (180, 70, 70)
                pygame.draw.circle(layer, state_color, (row.x + int(20 * u), row.centery), max(3, int(5 * u)))
                name_color = tone if name == st.player_name else WHITE
                self.text(layer, str(name), 15, name_color, row.x + int(36 * u), row.y + int(7 * u))
                self.text(layer, str(kills), 16, WHITE, right - int(150 * u), row.y + int(7 * u), "c")
                self.text(layer, str(deaths), 16, WHITE, right - int(96 * u), row.y + int(7 * u), "c")
                self.text(layer, "LIVE" if alive else "DEAD", 11, state_color,
                          right - int(46 * u), row.y + int(9 * u), "c", bold=False)
                y += row_h

    def prompts(self, layer, st, w, h, u, accent):
        cx, y = w // 2, int(14 * u) + int(64 * u) + int(30 * u)
        for value, color in ((st.freeze_text, (255, 220, 90)), (st.notice, (120, 230, 120)), (st.dead_text, (255, 120, 120))):
            if value:
                y = self.pill(layer, value, 18, color, y, cx).bottom + int(18 * u)
        if st.result:
            self.text(layer, st.result, 46, accent, cx, h // 2 - int(150 * u), "c")
        base = int(h * .64)
        if st.carrier_text:
            self.pill(layer, st.carrier_text, 17, (255, 200, 40), base - int(48 * u), cx)
        if st.action_text:
            self.pill(layer, st.action_text, 20, WHITE, base, cx)
            if st.progress:
                bar = pygame.Rect(0, 0, int(320 * u), max(4, int(12 * u)))
                bar.midtop = (cx, base + int(28 * u))
                layer.fill((30, 36, 48, 230), bar)
                layer.fill((*accent, 255), (bar.x, bar.y, int(bar.w * min(1.0, st.progress)), bar.h))
                pygame.draw.rect(layer, (255, 255, 255, 60), bar, 1)


class Crosshair:
    SIZE = 220

    def __init__(self):
        self.layer = pygame.Surface((self.SIZE, self.SIZE), pygame.SRCALPHA)

    def draw(self, target, x, y, cfg, spread=0.0):
        """spread — расширение в пикселях при отдаче (учитывается, если включён динамический прицел)."""
        layer, c = self.layer, self.SIZE // 2
        layer.fill((0, 0, 0, 0))
        thick, length = cfg.cross_thickness, cfg.cross_length
        gap = cfg.cross_gap + (min(30, spread) if cfg.cross_dynamic else 0)
        half = thick // 2
        pieces = [(c + gap, c - half, length, thick), (c - gap - length, c - half, length, thick),
                  (c - half, c + gap, thick, length)]
        if not cfg.cross_tstyle:
            pieces.append((c - half, c - gap - length, thick, length))
        if cfg.cross_dot:
            dot = max(2, thick)
            pieces.append((c - dot // 2, c - dot // 2, dot, dot))
        if cfg.cross_outline:
            for piece in pieces:
                pygame.draw.rect(layer, (0, 0, 0, 255), pygame.Rect(piece).inflate(2, 2))
        for piece in pieces:
            pygame.draw.rect(layer, (*cfg.cross_color, 255), piece)
        layer.set_alpha(int(255 * cfg.cross_opacity))
        target.blit(layer, (int(x) - c, int(y) - c))
