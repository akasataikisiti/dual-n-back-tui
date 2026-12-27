import random
import unittest
from dual_n_back_tui.game import Settings, generate, judge


class GameTests(unittest.TestCase):
    def test_timing(self):
        cfg = Settings(sound=False)
        self.assertEqual(cfg.timing, (1500, 500))
        cfg.sound = True
        self.assertEqual(cfg.timing, (1800, 600))
        cfg.color = True
        self.assertEqual(cfg.timing, (2350, 700))
        cfg.shape = True
        self.assertEqual(cfg.timing, (2900, 800))
        cfg.offset = -300
        self.assertEqual(cfg.timing, (2600, 800))

    def test_score(self):
        cfg = Settings(shape=True, color=True)
        seq = [[1, 1, 2, "A"], [0, 1, 3, "B"], [1, 1, 3, "C"]]
        self.assertEqual(judge(cfg, seq, 1, {0}), ({}, 0))
        self.assertEqual(
            judge(cfg, seq, 2, {0, 2}),
            ({0: "hit", 1: "miss", 2: "false", 3: "reject"}, 80),
        )
        self.assertEqual(
            judge(cfg, seq, 2, {0, 1}),
            ({0: "hit", 1: "hit", 2: "reject", 3: "reject"}, 160),
        )

    def test_disabled(self):
        cfg = Settings(n=9, size=5, count=100, sound=False)
        seq = generate(cfg, random.Random(1))
        self.assertEqual(len(seq), 109)
        for t, item in enumerate(seq):
            self.assertIn(item[0], range(25))
            self.assertEqual(item[1:], seq[0][1:])
            self.assertEqual(item[1], 2)
            if t >= 9:
                self.assertEqual(set(judge(cfg, seq, t, {1, 2, 3})[0]), {0})

    def test_match_rates(self):
        cfg = Settings(shape=True, color=True, count=10000)
        seq = generate(cfg, random.Random(2))
        for i in cfg.active:
            hits = sum(a[i] == b[i] for a, b in zip(seq, seq[cfg.n :]))
            self.assertTrue(0.28 < hits / cfg.count < 0.32)
