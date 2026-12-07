"""Настройки игры: режим окна, худ и прицел. Хранятся в settings.json рядом с игрой."""
import colorsys
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")

WINDOW_MODES = [("windowed", "Оконный"), ("borderless", "Полноэкранное окно"), ("fullscreen", "Полноэкранный")]

# Готовые цвета для худа и прицела.
COLORS = [(90, 255, 130), (80, 200, 255), (255, 170, 60), (240, 240, 240), (255, 90, 160), (255, 230, 80),
          (230, 70, 70)]

DEFAULTS = {
    "window_mode": "fullscreen",
    "show_fps": False,
    "hud_scale": 1.0,
    "hud_opacity": 1.0,
    "hud_color": (90, 255, 130),
    "cross_color": (80, 255, 120),
    "cross_opacity": 1.0,
    "cross_thickness": 2,
    "cross_length": 8,
    "cross_gap": 4,
    "cross_dot": False,
    "cross_outline": True,
    "cross_dynamic": True,
    "cross_tstyle": False,
}

RANGES = {
    "hud_scale": (0.6, 1.6),
    "hud_opacity": (0.3, 1.0),
    "cross_opacity": (0.2, 1.0),
    "cross_thickness": (1, 8),
    "cross_length": (1, 24),
    "cross_gap": (0, 24),
}

GROUPS = {
    "hud": ("hud_scale", "hud_opacity", "hud_color", "show_fps"),
    "cross": ("cross_color", "cross_opacity", "cross_thickness", "cross_length", "cross_gap", "cross_dot",
              "cross_outline", "cross_dynamic", "cross_tstyle"),
}


def color_from_hue(hue):
    """Яркий цвет по оттенку 0..1."""
    return tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hue % 1.0, .78, 1.0))


def hue_of(color):
    return colorsys.rgb_to_hsv(*(c / 255 for c in color))[0]


class Settings:
    def __init__(self, path=PATH):
        self.path = path
        self.data = dict(DEFAULTS)
        self.load()

    def __getattr__(self, name):
        data = self.__dict__.get("data", {})
        if name in data:
            return data[name]
        raise AttributeError(name)

    def set(self, key, value):
        if key in RANGES:
            low, high = RANGES[key]
            value = max(low, min(high, value))
            if isinstance(DEFAULTS[key], int):
                value = int(round(value))
            else:
                value = round(value, 2)
        elif isinstance(DEFAULTS[key], tuple):
            value = tuple(int(c) for c in value)
        self.data[key] = value

    def reset(self, group):
        for key in GROUPS[group]:
            self.data[key] = DEFAULTS[key]

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as file:
                saved = json.load(file)
        except (OSError, ValueError):
            return
        if not isinstance(saved, dict):
            return
        for key, value in saved.items():
            try:
                if key in DEFAULTS and isinstance(value, (list, tuple, str, bool, int, float)):
                    self.set(key, value)
            except (TypeError, ValueError):
                pass
        if self.data["window_mode"] not in dict(WINDOW_MODES):
            self.data["window_mode"] = DEFAULTS["window_mode"]

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump(self.data, file, ensure_ascii=False, indent=2)
        except OSError:
            pass
