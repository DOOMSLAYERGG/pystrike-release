"""Имитация подбора игроков: случайные моменты подключения, около 10 секунд всего."""
import random

class Matchmaking:
    PLAYERS = 14

    def __init__(self, rnd=random):
        total = rnd.uniform(8.0, 12.0)
        self.times = sorted(rnd.uniform(.6, total) for _ in range(self.PLAYERS - 2)) + [total]
        self.names = ["Вы"] + [f"bot{i}" for i in range(1, self.PLAYERS)]
        self.pings = [rnd.randint(12, 95) for _ in range(self.PLAYERS)]
        self.elapsed = 0.0
        self.total = total

    def update(self, dt):
        self.elapsed += dt

    @property
    def connected(self):
        return 1 + sum(t <= self.elapsed for t in self.times)

    @property
    def ready(self):
        return self.elapsed >= self.total + 1.5
