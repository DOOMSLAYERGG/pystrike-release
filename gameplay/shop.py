"""Оружие, гранаты, снаряжение и логика закупки (без графики)."""
from collections import namedtuple

Item = namedtuple("Item", "name cat kind price team damage pen rpm mag reload reward pellets limit info",
                  defaults=("", 0, 0, 0, 0, 0, 0, 1, 1, ""))

ITEMS = []


def guns(cat, kind, rows):
    for name, price, team, dmg, pen, rpm, mag, reload, reward, *pellets in rows:
        ITEMS.append(Item(name, cat, kind, price, team, dmg, pen, rpm, mag, reload, reward,
                          pellets[0] if pellets else 1))


guns("Пистолеты", "pistol", [
    ("Glock-18", 200, "T", 30, 47, 400, 20, 2.3, 300),
    ("USP-S", 200, "CT", 35, 50.5, 353, 12, 2.2, 300),
    ("P2000", 200, "CT", 35, 50.5, 353, 13, 2.2, 300),
    ("Dual Berettas", 300, "", 38, 57.5, 500, 30, 3.8, 300),
    ("P250", 300, "", 38, 64, 400, 13, 2.2, 300),
    ("Five-SeveN", 500, "CT", 32, 91.2, 400, 20, 2.2, 300),
    ("Tec-9", 500, "T", 33, 90.6, 500, 18, 2.5, 300),
    ("R8 Revolver", 600, "", 86, 93.2, 150, 8, 2.3, 300),
    ("Desert Eagle", 700, "", 53, 93.2, 267, 7, 2.2, 300),
])
guns("ПП", "primary", [
    ("MAC-10", 1050, "T", 29, 57.5, 800, 30, 2.6, 600),
    ("MP9", 1250, "CT", 26, 60, 857, 30, 2.1, 600),
    ("PP-Bizon", 1300, "", 27, 63, 750, 64, 2.4, 600),
    ("MP7", 1400, "", 30, 62.5, 750, 30, 3.1, 600),
    ("MP5-SD", 1400, "", 28, 62.5, 750, 30, 3.0, 600),
    ("UMP-45", 1200, "", 35, 65, 667, 25, 3.5, 600),
    ("P90", 2350, "", 26, 69, 857, 50, 3.3, 300),
])
guns("Тяжёлое", "primary", [
    ("Nova", 1050, "", 26, 50, 68, 8, 4.0, 900, 9),
    ("XM1014", 2000, "", 20, 80, 171, 7, 3.0, 900, 6),
    ("MAG-7", 1300, "CT", 30, 75, 71, 5, 2.5, 900, 8),
    ("Sawed-Off", 1100, "T", 32, 75, 71, 7, 3.2, 900, 8),
    ("M249", 5200, "", 32, 80, 750, 100, 5.7, 300),
    ("Negev", 1700, "", 35, 71, 800, 150, 5.7, 300),
])
guns("Винтовки", "primary", [
    ("Galil AR", 1800, "T", 30, 77.5, 667, 35, 3.0, 300),
    ("FAMAS", 1950, "CT", 30, 70, 667, 25, 3.3, 300),
    ("AK-47", 2700, "T", 36, 77.5, 600, 30, 2.4, 300),
    ("M4A4", 2900, "CT", 33, 70, 667, 30, 3.1, 300),
    ("M4A1-S", 2900, "CT", 38, 70, 600, 20, 3.1, 300),
    ("SG 553", 3000, "T", 30, 100, 545, 30, 2.8, 300),
    ("AUG", 3300, "CT", 28, 90, 600, 30, 3.8, 300),
    ("SSG 08", 1700, "", 88, 85, 48, 10, 3.7, 300),
    ("AWP", 4750, "", 115, 97.5, 41, 5, 3.7, 100),
    ("G3SG1", 5000, "T", 80, 82.5, 240, 20, 4.7, 300),
    ("SCAR-20", 5000, "CT", 80, 82.5, 240, 20, 3.1, 300),
])

ITEMS += [
    Item("HE-граната", "Гранаты", "grenade", 300, info="До ~98 урона без брони, ~57 в броне"),
    Item("Флешка", "Гранаты", "grenade", 200, limit=2, info="Ослепляет до 5 с"),
    Item("Дым", "Гранаты", "grenade", 300, info="Дымовая завеса ~20 с"),
    Item("Молотов", "Гранаты", "grenade", 400, "T", info="~40 урона/с, горит ~7 с"),
    Item("Зажигательная", "Гранаты", "grenade", 500, "CT", info="~40 урона/с, горит ~5.5 с"),
    Item("Приманка", "Гранаты", "grenade", 50, info="Имитирует стрельбу ~15 с"),
    Item("Бронежилет", "Снаряжение", "gear", 650, info="Защита тела"),
    Item("Броня + шлем", "Снаряжение", "gear", 1000, info="Защита тела и головы"),
    Item("Набор сапёра", "Снаряжение", "gear", 400, "CT", info="Разминирование за 5 с вместо 10"),
    Item("Zeus x27", "Снаряжение", "gear", 200, info="Электрошокер ближнего боя"),
]

CATEGORIES = list(dict.fromkeys(i.cat for i in ITEMS))
BY_NAME = {i.name: i for i in ITEMS}
MAX_MONEY, MAX_GRENADES = 16000, 4


class Inventory:
    def __init__(self, team):
        self.money = 800
        self.reset(team)

    def reset(self, team):
        self.team = team
        self.primary = None
        self.pistol = "Glock-18" if team == "T" else "USP-S"
        self.grenades = []
        self.gear = set()
        self.slot = 2
        self.index = 0

    def slot_items(self, slot):
        if slot == 1:
            return [self.primary] if self.primary else []
        if slot == 2:
            return [self.pistol]
        if slot == 3:
            return ["Нож"] + (["Zeus x27"] if "Zeus x27" in self.gear else [])
        return list(self.grenades)

    def select(self, slot):
        """Повторное нажатие листает предметы внутри слота; пустой слот не выбирается."""
        count = len(self.slot_items(slot))
        if count:
            self.index = (self.index + 1) % count if slot == self.slot else 0
            self.slot = slot

    def use_grenade(self):
        """Убирает брошенную гранату из инвентаря."""
        self.grenades.remove(self.active)
        self.index = 0
        if not self.grenades:
            self.slot = 1 if self.primary else 2

    @property
    def active(self):
        return self.slot_items(self.slot)[self.index]

    def items(self, cat):
        return [i for i in ITEMS if i.cat == cat and i.team in ("", self.team)]

    def refusal(self, item):
        """Почему нельзя купить; пустая строка - можно."""
        if item.team not in ("", self.team):
            return "Недоступно вашей стороне"
        if item.kind == "grenade":
            if len(self.grenades) >= MAX_GRENADES:
                return "Максимум 4 гранаты"
            if self.grenades.count(item.name) >= item.limit:
                return "Лимит этой гранаты"
        elif item.name in (self.primary, self.pistol) or item.name in self.gear:
            return "Уже куплено"
        elif item.name == "Бронежилет" and "Броня + шлем" in self.gear:
            return "Уже куплено"
        if self.money < self.cost(item):
            return "Не хватает денег"
        return ""

    def cost(self, item):
        if item.name == "Броня + шлем" and "Бронежилет" in self.gear:
            return 350
        return item.price

    def buy(self, item):
        reason = self.refusal(item)
        if reason:
            return reason
        self.money -= self.cost(item)
        if item.kind in ("primary", "pistol"):
            setattr(self, item.kind, item.name)
            self.slot, self.index = (1 if item.kind == "primary" else 2), 0
        elif item.kind == "grenade":
            self.grenades.append(item.name)
        else:
            if item.name == "Броня + шлем":
                self.gear.discard("Бронежилет")
            self.gear.add(item.name)
        return f"Куплено: {item.name}"
