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

    def test_progreso(self):
        t = FROM + 10 * H
        games = [g("P0", FROM - 5 * H, False, champ="Garen"),
                 g("P1", t, True, d=1, k=9, a=20, cs=239), g("P2", t + H, True, role="MIDDLE", champ="Ahri"),
                 g("P3", t + 2 * H, False, d=9)]
        puntos = [[FROM - H, 1719], [t + 2 * H, 1690]]
        pr = bingo._progreso("Ana", games, FROM, t + 4 * H, puntos, {})
        self.assertEqual(pr["tresRoles"], {"n": "2/3", "det": [["Ya ha ganado de", "mid y ADC"],
                                                              ["Le vale ganar de", "top, jungla o support"]]})
        self.assertEqual(pr["sube"]["det"], [["Al empezar el reto", "Platino III"], ["Hay que llegar a", "Platino II"],
                                             ["Le faltan", "110 LP"]])
        self.assertEqual((pr["cinco"]["n"], pr["cinco"]["det"][1][1]), ("0/5", "2"))
        self.assertEqual(pr["cortaRacha"]["n"], "1/3")
        self.assertEqual(pr["maraton"]["n"], "3/5")
        self.assertEqual(pr["tresDias"]["n"], "1/3")
        self.assertEqual(pr["cs8"]["n"], "7,9/8")  # 7,97: no puede parecer un 8
        self.assertEqual(pr["nuevo"]["det"][0][1], "Ahri, Garen, Jinx")
        self.assertEqual(bingo._progreso("Ana", games, FROM, t + 30 * H, puntos, {})["maraton"]["n"], "0/5")  # otro día
        self.assertEqual([bingo._division(x) for x in (0, 27, 28, 29)], ["Hierro IV", "Diamante I", "Maestro", "Maestro con 100 LP"])
        # En el cartón: solo en las pendientes y solo con el reto en juego; sin partidas ni puntos no falla
        for ps in ([{"name": "Ana", "games": games, "points": puntos}], [{"name": "Ana", "games": [], "points": []}]):
            for now, en_juego in ((FROM - H, False), (t + 4 * H, True), (TO + H, False)):
                cells = compute_challenges([DEF], {"players": ps}, now)[0]["standings"][0]["cells"]
                self.assertEqual(any("p" in x for x in cells), en_juego)
                self.assertFalse(any("p" in x for x in cells if x["t"]))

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
