"""Раунд 7 на 7: время на закупку, бомба, победа. Без графики."""
import math

from gameplay.shop import BY_NAME, MAX_MONEY

TILE = 32
FREEZE_TIME, ROUND_TIME, BOMB_TIME = 25.0, 115.0, 40.0
PLANT_TIME, DEFUSE_TIME, DEFUSE_KIT_TIME = 3.2, 10.0, 5.0
DEFUSE_DIST = 45
PLANT_BONUS, WIN_BONUS, LOSS_BONUS = 300, 3250, 1900


def pay(inv, amount):
    inv.money = min(MAX_MONEY, inv.money + amount)


def kill_reward(weapon):
    if weapon == "Нож":
        return 1500
    if weapon == "Zeus x27":
        return 100
    item = BY_NAME.get(weapon)
    return item.reward if item and item.reward else 300


class Round:
    def __init__(self, sites):
        self.sites = sites
        self.bomb = None
        self.carrier = self.dropped = None
        self.freeze, self.timer = FREEZE_TIME, ROUND_TIME
        self.result = self.winner = ""
        self.over_for = 0.0
        self.progress = {}

    def site_at(self, x, y):
        for letter, (sx, sy, w, h) in self.sites.items():
            if sx <= x / TILE < sx + w and sy <= y / TILE < sy + h:
                return letter
        return ""

    def action(self, who):
        """Что этот боец может делать клавишей E: "plant", "defuse" или ""."""
        if self.result or self.freeze or not who.alive:
            return ""
        if who is self.carrier and not self.bomb and self.site_at(who.x, who.y):
            return "plant"
        if who.team == "CT" and self.bomb and math.dist((who.x, who.y), self.bomb) < DEFUSE_DIST:
            return "defuse"
        return ""

    def need(self, action, kit=False):
        if action == "plant":
            return PLANT_TIME
        return DEFUSE_KIT_TIME if kit else DEFUSE_TIME

    def finish(self, winner, reason):
        self.winner, self.result = winner, f"{reason} - победа {winner}"
        self.over_for = 5.0
        self.progress = {}

    def update(self, dt, units, working, kits=()):
        """units - все бойцы, working - кто держит E, kits - у кого набор сапёра.
        События: "planted", "exploded", "defused", "finished", "new_round"."""
        if self.result:
            self.over_for -= dt
            return ["new_round"] if self.over_for <= 0 else []
        if self.freeze:
            self.freeze = max(0.0, self.freeze - dt)
            return []
        events = []
        if self.carrier and not self.carrier.alive and not self.bomb:
            self.dropped, self.carrier = (self.carrier.x, self.carrier.y), None
        if self.dropped:
            for u in units:
                if u.alive and u.team == "T" and math.dist((u.x, u.y), self.dropped) < 24:
                    self.carrier, self.dropped = u, None
                    break
        progress = {}
        for who in working:
            action = self.action(who)
            if not action:
                continue
            progress[who] = self.progress.get(who, 0.0) + dt
            if progress[who] >= self.need(action, who in kits):
                if action == "plant":
                    self.bomb, self.timer = (who.x, who.y), BOMB_TIME
                    self.carrier = None
                    events.append("planted")
                    progress = {}
                else:
                    self.finish("CT", "Бомба обезврежена")
                    return ["defused", "finished"]
                break
        self.progress = progress
        self.timer -= dt
        alive = {team: any(u.alive and u.team == team for u in units) for team in ("T", "CT")}
        if self.bomb:
            if self.timer <= 0:
                self.finish("T", "Бомба взорвалась")
                events.append("exploded")
            elif not alive["CT"]:
                self.finish("T", "Все CT уничтожены")
        elif not alive["T"]:
            self.finish("CT", "Все T уничтожены")
        elif not alive["CT"]:
            self.finish("T", "Все CT уничтожены")
        elif self.timer <= 0:
            self.finish("CT", "Время вышло")
        self.timer = max(0.0, self.timer)
        if self.result:
            events.append("finished")
        return events
