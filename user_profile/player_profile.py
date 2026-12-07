"""Локальный профиль игрока и статистика."""
import json
import math
import os
import shutil

USER_DATA_DIR = os.environ.get("LOCALAPPDATA")
if not USER_DATA_DIR:
    USER_DATA_DIR = os.path.join(os.path.expanduser("~"), ".pystrike")
PROFILE_PATH = os.path.join(USER_DATA_DIR, "PYSTRIKE", "profile.json")
PROFILE_DIR = os.path.join(USER_DATA_DIR, "PYSTRIKE", "profile")
LEGACY_PROFILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profile.json")


class Profile:
    def __init__(self, path=None):
        self.path = path or PROFILE_PATH
        self.statistics_path = os.path.join(os.path.dirname(os.path.abspath(self.path)), "stats.txt")
        self.profile_dir = os.path.join(os.path.dirname(os.path.abspath(self.path)), "profile")
        self.nickname_path = os.path.join(self.profile_dir, "nickname.txt")
        self.nickname = "Игрок"
        self.avatar_path = ""
        self.rounds = 0
        self.rounds_won = 0
        self.kills = 0
        self.deaths = 0
        self.damage_dealt = 0
        self.shots_fired = 0
        self.shots_hit = 0
        self.weapon_kills = {}
        self.weapon_shots = {}
        self.weapon_seconds = {}
        self.round_history = []
        self.load_error = ""
        self.save_error = ""
        self.load()

    def load(self):
        paths = [self.path]
        if os.path.abspath(self.path) == os.path.abspath(PROFILE_PATH):
            paths.append(LEGACY_PROFILE_PATH)
        for path in paths:
            try:
                with open(path, encoding="utf-8") as file:
                    saved = json.load(file)
                break
            except FileNotFoundError:
                continue
            except (OSError, ValueError) as exc:
                self.load_error = f"Не удалось загрузить профиль: {exc}"
                return
        else:
            return
        if not isinstance(saved, dict):
            self.load_error = "Файл профиля имеет неверный формат."
            return

        nickname = saved.get("nickname")
        if isinstance(nickname, str) and nickname.strip():
            self.nickname = nickname.strip()[:20]
        avatar_path = saved.get("avatar_path")
        if isinstance(avatar_path, str):
            self.avatar_path = avatar_path
        for key in ("rounds", "rounds_won", "kills", "deaths", "damage_dealt", "shots_fired", "shots_hit"):
            value = saved.get(key)
            if type(value) is int and value >= 0:
                setattr(self, key, value)
        for key in ("weapon_kills", "weapon_shots"):
            values = saved.get(key)
            if isinstance(values, dict):
                setattr(self, key, {
                    name: count for name, count in values.items()
                    if isinstance(name, str) and type(count) is int and count > 0
                })
        weapon_seconds = saved.get("weapon_seconds")
        if isinstance(weapon_seconds, dict):
            self.weapon_seconds = {
                name: float(seconds) for name, seconds in weapon_seconds.items()
                if isinstance(name, str) and type(seconds) in (int, float)
                and math.isfinite(seconds) and seconds > 0
            }
        history = saved.get("round_history")
        if isinstance(history, list):
            self.round_history = [entry for entry in history if isinstance(entry, dict)]

    @property
    def favorite_weapon(self):
        if not self.weapon_kills:
            return "Нет данных"
        return max(self.weapon_kills, key=self.weapon_kills.get)

    @property
    def most_used_weapon(self):
        usage = self.weapon_seconds or self.weapon_shots
        if not usage:
            return "Нет данных"
        return max(usage, key=usage.get)

    @property
    def rounds_lost(self):
        return max(0, self.rounds - self.rounds_won)

    @property
    def win_percentage(self):
        return self.rounds_won * 100 / self.rounds if self.rounds else 0.0

    @property
    def loss_percentage(self):
        return self.rounds_lost * 100 / self.rounds if self.rounds else 0.0

    @property
    def kd_ratio(self):
        return self.kills / max(1, self.deaths)

    @property
    def kill_percentage(self):
        total = self.kills + self.deaths
        return self.kills * 100 / total if total else 0.0

    @property
    def death_percentage(self):
        total = self.kills + self.deaths
        return self.deaths * 100 / total if total else 0.0

    @property
    def accuracy(self):
        return self.shots_hit * 100 / self.shots_fired if self.shots_fired else 0.0

    @property
    def average_damage(self):
        return self.damage_dealt / self.rounds if self.rounds else 0.0

    @property
    def rank_points(self):
        return self.rounds_won * 100 + self.kills * 20 + self.damage_dealt // 10

    @property
    def rank(self):
        points = self.rank_points
        if points >= 5000:
            return "Легенда"
        if points >= 2500:
            return "Элита"
        if points >= 1000:
            return "Ветеран"
        if points >= 300:
            return "Боец"
        return "Новичок"

    def set_nickname(self, nickname):
        nickname = nickname.strip()[:20]
        if not nickname:
            return False
        self.nickname = nickname
        return True

    def save_avatar(self, source_path):
        extension = os.path.splitext(source_path)[1].lower() or ".img"
        destination = os.path.join(self.profile_dir, f"avatar{extension}")
        temporary = destination + ".tmp"
        previous = self.avatar_path

        try:
            os.makedirs(self.profile_dir, exist_ok=True)
            destination_key = os.path.normcase(os.path.abspath(destination))
            if os.path.normcase(os.path.abspath(source_path)) != destination_key:
                try:
                    shutil.copy2(source_path, temporary)
                    os.replace(temporary, destination)
                finally:
                    if os.path.exists(temporary):
                        os.remove(temporary)

            previous_key = os.path.normcase(os.path.abspath(previous)) if previous else ""
            profile_dir_key = os.path.normcase(os.path.abspath(self.profile_dir))
            if (previous and previous_key != destination_key
                    and os.path.dirname(previous_key) == profile_dir_key
                    and os.path.basename(previous).startswith("avatar.")):
                os.remove(previous)
            self.avatar_path = destination
        except OSError as exc:
            self.save_error = f"Не удалось сохранить аватар: {exc}"
            return False

        self.save_error = ""
        return True

    def record_kill(self, weapon):
        self.kills += 1
        if weapon:
            self.weapon_kills[weapon] = self.weapon_kills.get(weapon, 0) + 1

    def record_weapon_use(self, weapon, seconds):
        if weapon and seconds > 0:
            self.weapon_seconds[weapon] = self.weapon_seconds.get(weapon, 0.0) + seconds

    def record_shot(self, weapon, hit=False, damage=0):
        self.shots_fired += 1
        if weapon:
            self.weapon_shots[weapon] = self.weapon_shots.get(weapon, 0) + 1
        if hit:
            self.shots_hit += 1
            self.record_damage(damage)

    def record_damage(self, amount):
        self.damage_dealt += max(0, int(amount))

    def record_death(self):
        self.deaths += 1

    def record_round(self, won, score=None, kills=0, deaths=0):
        self.rounds += 1
        if won:
            self.rounds_won += 1
        self.round_history.append({
            "round": self.rounds,
            "won": bool(won),
            "score": list(score) if score is not None else None,
            "kills": max(0, int(kills)),
            "deaths": max(0, int(deaths)),
        })

    def statistics_text(self):
        lines = [
            f"Статистика игрока: {self.nickname}",
            f"Ранг: {self.rank} ({self.rank_points} очков)",
            f"Раундов: {self.rounds}",
            f"Побед: {self.rounds_won} ({self.win_percentage:.1f}%)",
            f"Поражений: {self.rounds_lost} ({self.loss_percentage:.1f}%)",
            f"Убийств: {self.kills}",
            f"Смертей: {self.deaths}",
            f"K/D: {self.kd_ratio:.2f}",
            f"Доля убийств: {self.kill_percentage:.1f}%",
            f"Доля смертей: {self.death_percentage:.1f}%",
            f"Нанесено урона: {self.damage_dealt}",
            f"Средний урон за раунд: {self.average_damage:.1f}",
            f"Точность: {self.accuracy:.1f}% ({self.shots_hit}/{self.shots_fired})",
            f"Чаще всего убивает оружием: {self.favorite_weapon}",
            f"Чаще всего использует: {self.most_used_weapon}",
            "",
            "Оружие (время использования, выстрелы, убийства):",
        ]
        weapons = set(self.weapon_seconds) | set(self.weapon_shots) | set(self.weapon_kills)
        for weapon in sorted(weapons):
            seconds = self.weapon_seconds.get(weapon, 0.0)
            shots = self.weapon_shots.get(weapon, 0)
            kills = self.weapon_kills.get(weapon, 0)
            lines.append(f"- {weapon}: {seconds:.1f} с, {shots} выстр., {kills} убийств")
        lines.extend(("", "Последние раунды (счёт команд T-CT):"))
        for entry in self.round_history:
            score = entry.get("score")
            score_text = f"{score[0]}-{score[1]}" if isinstance(score, list) and len(score) == 2 else "-"
            result = "победа" if entry.get("won") else "поражение"
            lines.append(
                f"- Раунд {entry.get('round', '?')}: {result}, счёт {score_text}, "
                f"убийства {entry.get('kills', 0)}, смерти {entry.get('deaths', 0)}"
            )
        return "\n".join(lines) + "\n"

    def save(self):
        data = {
            "nickname": self.nickname,
            "avatar_path": self.avatar_path,
            "rounds": self.rounds,
            "rounds_won": self.rounds_won,
            "kills": self.kills,
            "deaths": self.deaths,
            "damage_dealt": self.damage_dealt,
            "shots_fired": self.shots_fired,
            "shots_hit": self.shots_hit,
            "weapon_kills": self.weapon_kills,
            "weapon_shots": self.weapon_shots,
            "weapon_seconds": self.weapon_seconds,
            "round_history": self.round_history,
        }
        try:
            directory = os.path.dirname(self.path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            os.makedirs(self.profile_dir, exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            with open(self.statistics_path, "w", encoding="utf-8") as file:
                file.write(self.statistics_text())
            with open(self.nickname_path, "w", encoding="utf-8") as file:
                file.write(self.nickname)
        except OSError as exc:
            self.save_error = f"Не удалось сохранить профиль: {exc}"
            return False
        self.save_error = ""
        return True
