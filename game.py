import random
from dataclasses import dataclass


@dataclass
class Settings:
    n: int = 2
    size: int = 3
    count: int = 20
    shape: bool = False
    color: bool = False
    sound: bool = True
    offset: int = 0
    timer: bool = True
    click: bool = True
    keys: str = "asdf"

    @property
    def active(self):
        return [
            i for i, on in enumerate((True, self.shape, self.color, self.sound)) if on
        ]

    @property
    def timing(self):
        k = len(self.active)
        ms = 1500 + 300 * (k - 1) + 250 * max(0, k - 2) + self.offset
        return max(800, ms), 500 + 100 * (k - 1)

    @property
    def mode(self):
        return [self.n, self.size, self.count, self.active]


def generate(cfg, rng=random):
    pools = (range(cfg.size**2), range(4), range(6), "ABCDEFGH")
    active = cfg.active
    fixed = (None, 2, rng.choice(pools[2]), rng.choice(pools[3]))
    sequence = []
    for t in range(cfg.n + cfg.count):
        item = []
        for i, pool in enumerate(pools):
            if i not in active:
                value = fixed[i]
            elif t < cfg.n:
                value = rng.choice(pool)
            else:
                prev = sequence[t - cfg.n][i]
                value = (
                    prev
                    if rng.random() < 0.3
                    else rng.choice([x for x in pool if x != prev])
                )
            item.append(value)
        sequence.append(item)
    return sequence


def judge(cfg, sequence, t, answers):
    if t < cfg.n:
        return {}, 0
    feedback = {}
    for i in cfg.active:
        match = sequence[t][i] == sequence[t - cfg.n][i]
        if i in answers:
            feedback[i] = "hit" if match else "false"
        else:
            feedback[i] = "miss" if match else "reject"
    return feedback, list(feedback.values()).count("hit") * 10 * cfg.n * len(feedback)
