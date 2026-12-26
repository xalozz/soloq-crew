"""Rachas: máximos de la temporada con sus fechas (el historial va de más reciente a más antiguo)."""

import unittest

from soloq.stats import streaks


def hist(res):
    """'WWL' de más antigua a más reciente, con t = 1, 2, 3…"""
    return [{"t": i + 1, "win": c == "W"} for i, c in enumerate(res)][::-1]


class Rachas(unittest.TestCase):
    def test_fechas(self):
        s = streaks(hist("LWWWLLWL"))
        self.assertEqual((s["bestWin"], s["bestWinAt"]), (3, [2, 4]))
        self.assertEqual((s["worstLoss"], s["worstLossAt"]), (2, [5, 6]))

    def test_repetida_vale_la_mas_reciente(self):
        s = streaks(hist("WWLWW"))
        self.assertEqual((s["bestWin"], s["bestWinAt"], s["current"]), (2, [4, 5], {"type": "W", "count": 2}))
        self.assertEqual((s["worstLoss"], s["worstLossAt"]), (1, [3, 3]))

    def test_sin_derrotas_y_vacio(self):
        self.assertEqual((streaks(hist("W"))["worstLoss"], streaks(hist("W"))["worstLossAt"]), (0, None))
        self.assertEqual(streaks([]), {"current": {"type": None, "count": 0}, "bestWin": 0, "worstLoss": 0, "bestWinAt": None, "worstLossAt": None})


if __name__ == "__main__":
    unittest.main()
