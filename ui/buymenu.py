"""Отрисовка меню закупки и обработка ввода."""
import pygame

from assets.fonts import get_font

from gameplay.shop import CATEGORIES
from assets.weapon_art import sprite

WHITE, GRAY, GOLD, GREEN = (240, 240, 240), (120, 120, 125), (235, 185, 70), (120, 210, 120)


class BuyMenu:
    def __init__(self):
        self.open = False
        self.cat = 0
        self.message = ""
        self.hover = None
        self.tabs, self.rows = [], []
        self.pictures = {}
        self.font = get_font(15)

    def handle(self, event, inv):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                step = 1 if event.key == pygame.K_RIGHT else -1
                self.cat = (self.cat + step) % len(CATEGORIES)
                self.hover = None
            elif pygame.K_1 <= event.key <= pygame.K_9:
                index = event.key - pygame.K_1
                items = inv.items(CATEGORIES[self.cat])
                if index < len(items):
                    self.hover = items[index]
                    self.message = inv.buy(items[index])
        elif event.type == pygame.MOUSEMOTION:
            for rect, item in self.rows:
                if rect.collidepoint(event.pos):
                    self.hover = item
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.tabs):
                if rect.collidepoint(event.pos):
                    self.cat, self.hover = i, None
                    return
            for rect, item in self.rows:
                if rect.collidepoint(event.pos):
                    self.message = inv.buy(item)
                    return

    def text(self, screen, value, pos, color=WHITE):
        screen.blit(self.font.render(value, True, color), pos)

    def draw(self, screen, inv):
        panel = pygame.Rect(screen.get_width() // 2 - 320, screen.get_height() // 2 - 210, 640, 420)
        left, top = panel.x + 14, panel.y
        pygame.draw.rect(screen, (24, 26, 32), panel)
        pygame.draw.rect(screen, GOLD, panel, 2)
        self.text(screen, f"МЕНЮ ЗАКУПКИ   ${inv.money}", (left, top + 10), GOLD)

        self.tabs = []
        for i, name in enumerate(CATEGORIES):
            rect = pygame.Rect(left + i * 102, top + 38, 98, 26)
            pygame.draw.rect(screen, (90, 70, 30) if i == self.cat else (50, 52, 60), rect)
            self.text(screen, name, (rect.x + 6, rect.y + 4))
            self.tabs.append(rect)

        self.rows = []
        for n, item in enumerate(inv.items(CATEGORIES[self.cat])):
            rect = pygame.Rect(left, top + 76 + n * 26, 290, 23)
            pygame.draw.rect(screen, (55, 60, 72) if item == self.hover else (36, 38, 46), rect)
            color = GRAY if inv.refusal(item) else WHITE
            key = f"{n + 1}. " if n < 9 else "    "
            self.text(screen, key + item.name, (rect.x + 8, rect.y + 3), color)
            self.text(screen, f"${inv.cost(item)}", (rect.right - 52, rect.y + 3), color)
            self.rows.append((rect, item))

        item = self.hover
        if item:
            lines = [item.name, f"Цена: ${item.price}"]
            if item.mag:
                damage = f"{item.damage} x {item.pellets} дробин" if item.pellets > 1 else str(item.damage)
                lines += [f"Урон: {damage}", f"Пробитие брони: {item.pen}%",
                          f"Скорострельность: {item.rpm} в минуту", f"Магазин: {item.mag}",
                          f"Перезарядка: {item.reload} с", f"Награда за убийство: ${item.reward}"]
            else:
                lines.append(item.info)
            for n, line in enumerate(lines):
                self.text(screen, line, (left + 312, top + 80 + n * 22), GOLD if n == 0 else WHITE)
            if item.name not in self.pictures:
                self.pictures[item.name] = sprite(item.name, 1.5)
            picture = self.pictures[item.name]
            if picture:
                characteristics_bottom = top + 80 + len(lines) * 22
                picture_y = min(top + 270, max(top + 140, characteristics_bottom))
                screen.blit(picture, picture.get_rect(midtop=(left + 440, picture_y)))

        self.text(screen, self.message, (left, panel.bottom - 48), GREEN)
        self.text(screen, "Мышь или 1-9 - купить, стрелки - разделы, F1 - деньги, B - закрыть",
                  (left, panel.bottom - 24), GRAY)
