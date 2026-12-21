"""Palmarés (resultado congelado de cada reto) y su crónica de periódico."""

import json
import tempfile
import unittest
from pathlib import Path

from soloq import cronica, palmares
from soloq.challenges import compute_challenges
from soloq.store import Store
from soloq.tiempo import madrid_midnight

H = 3600_000
FROM = madrid_midnight(2026, 11, 1)
TO = madrid_midnight(2026, 12, 1)


def partidas(n, wins, t0, champ="Jinx", d=5):
    return [{"id": f"G{t0}-{i}", "t": t0 + i * H, "win": i < wins, "champ": champ, "k": 5, "d": d, "a": 5,
             "dur": 1800, "ff": 0, "penta": 0} for i in range(n)]


def mains():
    t = FROM + 2 * 86400_000
    return [
        {"name": "Ana", "games": partidas(20, 14, t, "Ahri"), "points": [[FROM - H, 1200], [t + 30 * H, 1400]]},
        {"name": "Bea", "games": partidas(30, 12, t, "Jinx", d=9), "points": [[FROM - H, 2000], [t + 40 * H, 1850]]},
        {"name": "Cris", "games": [], "points": [[FROM - H, 2600], [t, 2560]]},  # no juega y pierde por inactividad
    ]


DEFS = [{"id": "carrera-noviembre", "title": "Carrera de noviembre", "type": "race", "from": "2026-11-01",
         "to": "2026-11-30", "players": "all"}]


class TestPalmares(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(str(Path(self.tmp.name) / "s.db"))

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def test_se_congela_al_terminar_y_no_cambia(self):
        m = mains()
        chs = compute_challenges(DEFS, {"players": m}, TO - H)
        self.assertEqual(palmares.actualizar(self.store, chs, m, TO - H), [])  # aún en juego
        chs = compute_challenges(DEFS, {"players": m}, TO + H)
        self.assertEqual(palmares.actualizar(self.store, chs, m, TO + H), ["carrera-noviembre"])
        foto = self.store.get_state(palmares.K_PALMARES)
        self.assertEqual(foto["carrera-noviembre"]["winners"], ["Ana"])
        self.assertEqual(foto["carrera-noviembre"]["standings"][0]["ficha"]["games"], 20)
        # Aunque cambien los datos o se borre el reto, lo guardado se queda igual
        self.assertEqual(palmares.actualizar(self.store, compute_challenges(DEFS, {"players": m[1:]}, TO + 2 * H), m, TO + 2 * H), [])
        self.assertEqual(self.store.get_state(palmares.K_PALMARES), foto)

    def test_cronica(self):
        m = mains()
        chs = compute_challenges(DEFS, {"players": m}, TO + H)
        palmares.actualizar(self.store, chs, m, TO + H)
        pub = cronica.publicar(self.store.get_state(palmares.K_PALMARES))
        self.assertEqual(pub["campeon"]["names"], ["Ana"])
        self.assertEqual(pub["titulos"], {"Ana": 1})
        c = pub["palmares"][0]["cronica"]
        self.assertIn("ANA", c["titular"])
        self.assertEqual(c["fecha"], "Martes, 1 de diciembre de 2026")
        self.assertEqual(c["despiece"]["name"], "Bea")  # el último (-150 LP)
        texto = json.dumps(c, ensure_ascii=False)
        self.assertIn("decay", texto)  # Cris pierde LP sin jugar
        self.assertEqual({n["name"]: n["nota"] for n in c["notas"]}["Cris"], "NP")
        # Siempre la misma crónica
        self.assertEqual(cronica.publicar(self.store.get_state(palmares.K_PALMARES))["palmares"][0]["cronica"], c)

    def test_bingo_reparte_el_protagonismo(self):
        """Quien no juega sale una sola vez (ni farolillo, ni nota, ni anuncio) y quienes juegan salen todos."""
        defs = [{"id": f"bingo-{i}", "title": "Bingo", "type": "bingo", "from": "2026-11-01", "to": "2026-11-30",
                 "players": "all"} for i in range(8)]
        t = FROM + 86400_000
        m = [
            {"name": "Ana", "games": partidas(40, 30, t, "Ahri", d=0), "points": [[FROM - H, 1200], [t + 30 * H, 1400]]},
            {"name": "Bea", "games": partidas(30, 6, t, "MissFortune", d=12), "points": [[FROM - H, 2000], [t + 40 * H, 1750]]},
            {"name": "Dani", "games": partidas(3, 1, t, "Fizz"), "points": [[FROM - H, 900], [t + 40 * H, 910]]},
            {"name": "Cris", "games": [], "points": [[FROM - H, 2600]]},
        ]
        for c in compute_challenges(defs, {"players": m}, TO + H):
            foto = palmares.congelar(c, m)
            texto = json.dumps(cronica.escribir(foto), ensure_ascii=False)
            self.assertEqual(texto.count("Cris"), 1, texto)
            self.assertNotEqual(cronica.escribir(foto)["despiece"]["name"], "Cris")
            for n in ("Ana", "Bea", "Dani"):
                self.assertIn(n, texto)
            self.assertNotIn("MissFortune", texto)
            # Con el cartón lleno (Ana lo canta) y sin que haya jugado nadie tampoco se rompe
            for cell in foto["standings"][0]["cells"]:
                cell["t"] = cell["t"] or t + 3 * H
            foto["standings"][0].update(bingoAt=t + 3 * H, value=24)
            self.assertIn("BINGO", cronica.escribir(foto)["titular"])
            vacio = palmares.congelar({**c, "winners": [], "firstLine": None}, [])
            for s in vacio["standings"]:
                s["value"] = 0
            self.assertIsNone(cronica.escribir(vacio)["despiece"])

    def test_sin_palmares(self):
        self.assertEqual(cronica.publicar(None), {"palmares": [], "campeon": None, "titulos": {}, "insignias": {}})


if __name__ == "__main__":
    unittest.main()
