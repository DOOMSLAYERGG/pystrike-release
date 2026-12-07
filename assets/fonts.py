"""Шрифт игры: cs_regular.ttf.

При запуске game.py вызывает install_font(): файл шрифта копируется (или
скачивается с GitHub, если рядом с игрой его нет) в папку C:\\pystrike\\fonts,
после чего вся игра рисует текст этим шрифтом через get_font().
Если что-то пошло не так, игра не падает, а берёт системный Arial.
"""
import os
import shutil
import sys
import urllib.request

import pygame

FONT_NAME = "cs_regular.ttf"
FONT_URL = "https://raw.githubusercontent.com/DOOMSLAYERGG/pystrike/main/cs_regular.ttf"
INSTALL_DIR = r"C:\pystrike\fonts"

HERE = os.path.dirname(os.path.abspath(__file__))
_path = None          # путь к установленному шрифту (None - используем Arial)
_checked = False


def _valid(path):
    return os.path.isfile(path) and os.path.getsize(path) > 1000


def _download(target):
    with urllib.request.urlopen(FONT_URL, timeout=10) as answer:
        data = answer.read()
    with open(target, "wb") as out:
        out.write(data)


def install_font():
    """Устанавливает шрифт в C:\\pystrike\\fonts. Возвращает путь или None."""
    global _path, _checked
    _checked = True
    target = os.path.join(INSTALL_DIR, FONT_NAME)
    local = os.path.join(HERE, FONT_NAME)

    try:
        if not _valid(target):
            os.makedirs(INSTALL_DIR, exist_ok=True)
            if _valid(local):
                shutil.copyfile(local, target)
            else:
                _download(target)
        if _valid(target):
            _path = target
    except Exception as error:  # нет прав на C:\, нет интернета и т.д.
        print(f"[шрифт] не удалось установить в {INSTALL_DIR}: {error}", file=sys.stderr)
        if _valid(local):       # запасной вариант: шрифт рядом с игрой
            _path = local

    if _path:
        try:  # в шрифте должна быть кириллица, иначе интерфейс превратится в квадраты
            probe = pygame.font.Font(_path, 20)
            if None in probe.metrics("Жф"):
                print("[шрифт] в cs_regular.ttf нет кириллицы, берём Arial", file=sys.stderr)
                _path = None
        except Exception as error:
            print(f"[шрифт] не удалось открыть {_path}: {error}", file=sys.stderr)
            _path = None
    return _path


def get_font(size, bold=False):
    """Шрифт нужного размера без искусственного утолщения."""
    if not _checked:
        install_font()
    if _path:
        font = pygame.font.Font(_path, int(size))
        font.set_bold(False)
        return font
    return pygame.font.SysFont("arial", int(size), bold=False)


def fit_text(font, value, max_width):
    """Возвращает однострочный текст, помещающийся в заданную ширину."""
    value = " ".join(value.split())
    if max_width <= 0:
        return ""
    if font.size(value)[0] <= max_width:
        return value

    suffix = "..."
    if font.size(suffix)[0] > max_width:
        return ""
    end = len(value)
    while end and font.size(value[:end].rstrip() + suffix)[0] > max_width:
        end -= 1
    return value[:end].rstrip() + suffix
