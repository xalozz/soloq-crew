"""Reto de bingo: cartones, casillas, orden y avisos."""

import tempfile
import unittest
from pathlib import Path

from soloq import bingo
from soloq.challenges import compute_challenges
from soloq.store import Store
from soloq.tiempo import madrid_midnight

H = 3600_000
FROM = madrid_midnight(2026, 12, 5)
TO = madrid_midnight(2026, 12, 32)
DEF = {"id": "bingo-navideno", "title": "Bingo navideño", "type": "bingo", "from": "2026-12-05", "to": "2026-12-31",
       "players": "all"}


def g(gid, t, win, **kw):
    base = {"id": gid, "t": t, "win": win, "champ": "Jinx", "role": "BOTTOM", "k": 5, "d": 5, "a": 5, "dur": 1800,
            "cs": 150, "vis": 10, "dmg": 10000, "teamDmg": 50000, "kp": 40}
    return {**base, **kw}


class TestBingo(unittest.TestCase):
    def test_carton(self):
        c = bingo.carton("x", "Ana", FROM, TO)
        self.assertEqual(len(c), 25)
        self.assertIsNone(c[bingo.CENTRO])
        self.assertEqual(len(set(c) - {None}), 24)
        lv = [bingo.CASILLAS[k][0] for k in c if k]
        self.assertEqual({x: lv.count(x) for x in "fvmd"}, bingo.REPARTO)
        self.assertEqual(c, bingo.carton("x", "Ana", FROM, TO))  # siempre el mismo
        self.assertNotEqual(c, bingo.carton("x", "Bea", FROM, TO))
        # La de Nochebuena/Nochevieja solo si el reto pasa por esos días
        enero = madrid_midnight(2027, 1, 1)
        for n in ("a", "b", "c", "d", "e", "f", "g", "h"):
            self.assertNotIn("festiva", bingo.carton("x", n, enero, enero + 20 * 24 * H))

    def test_casillas_y_orden(self):
        t = FROM + 10 * H
        ana = [g("A1", t, True, k=16, d=0, a=20, quadra=1, triple=1, fb=True),       # 15+ kills, 10/0, cuádruple…
               g("A2", t + 2 * H, True, dur=2500, champ="Ahri", role="MIDDLE"),       # 40+ min, campeón nuevo
               g("A3", t + 4 * H, False, d=12)]                                       # vergüenza: 10+ muertes
        bea = [g("A2", t + 2 * H, True), g("B1", t + 6 * H, False)]
        ctx = {"players": [{"name": "Ana", "games": ana, "points": [[FROM - H, 1000], [t + 5 * H, 1150]]},
                           {"name": "Bea", "games": bea, "points": [[FROM - H, 1000]]}]}
        c = compute_challenges([DEF], ctx, t + 10 * H)[0]
        ana_s = next(s for s in c["standings"] if s["name"] == "Ana")
        hechas = {x["k"] for x in ana_s["cells"] if x["k"] and x["t"]}
        posibles = {"quince", "perfecta", "quadra", "triple", "fb", "larga", "nuevo", "feed", "diezKills", "sinMorir",
                    "duo", "sube", "ka30", "asist25"}
        en_carton = {x["k"] for x in ana_s["cells"]} & posibles
        self.assertEqual(hechas, en_carton)
        self.assertEqual(c["standings"][0]["name"], "Ana")
        self.assertIsNone(c["winners"])  # aún en juego
        fin = compute_challenges([DEF], ctx, TO + H)[0]
        self.assertEqual(fin["winners"], ["Ana"])

    def test_bingo_completo_y_avisos(self):
        t = FROM + 10 * H
        c = compute_challenges([DEF], {"players": [{"name": "Ana", "games": [g("A1", t, True)], "points": []}]}, t + 5 * H)[0]
        s = c["standings"][0]
        for x in s["cells"]:  # forzamos el cartón entero
            x["t"] = x["t"] or t
        s["bingoAt"], s["lineAt"], s["value"], s["label"] = t, t, 24, "¡BINGO! · 1.º"
        with tempfile.TemporaryDirectory() as d:
            st = Store(str(Path(d) / "s.db"))
            ev = bingo.avisos(st, [c], t + 5 * H)
            self.assertTrue(any("BINGO" in e["text"] for e in ev))
            self.assertEqual(bingo.avisos(st, [c], t + 6 * H), [])  # no se repiten
            st.close()


if __name__ == "__main__":
    unittest.main()
