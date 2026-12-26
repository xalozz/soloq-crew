"""Elo de los jugadores en el detalle: qué partida toca, qué se guarda y qué se sirve."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from soloq import elos
from soloq.riot import RiotError
from soloq.store import Store

NOW = 1_798_000_000_000
H = 3_600_000


class RiotFalso:
    """La partida EUW1_n la juegan a#EUW (Oro II), b#EUW (sin clasificar), c#EUW (Maestro) y d#EUW (Riot falla)."""

    def __init__(self):
        self.pedidas = []

    def match(self, region, mid):
        self.pedidas.append((region, mid))
        if mid == "EUW1_404":
            raise RiotError(404, "x")
        return {"info": {"participants": [{"puuid": n, "riotIdGameName": n, "riotIdTagline": "EUW"} for n in "abcd"]}}

    def league_entries(self, region, puuid):
        flex = {"queueType": "RANKED_FLEX_SR", "tier": "IRON", "rank": "IV", "leaguePoints": 1}
        if puuid == "d":
            raise RiotError(0, "x")
        return {"a": [flex, {"queueType": "RANKED_SOLO_5x5", "tier": "GOLD", "rank": "II", "leaguePoints": 40}], "b": [flex],
                "c": [{"queueType": "RANKED_SOLO_5x5", "tier": "MASTER", "rank": "I", "leaguePoints": 210}]}[puuid]


def detalle(mid, t):
    return {"id": mid, "t": t, "dur": 1800, "teams": [{"teamId": 100, "players": [{"rid": f"{n}#EUW"} for n in "abcd"]}]}


class Elos(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.st = Store(self.tmp / "s.db")

    def tearDown(self):
        self.st.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def servido(self, mid):
        d = json.loads(elos.poner(self.st.db, self.st.read_detail_raw(mid)))
        return d, {p["rid"][0]: p.get("elo", "?") for p in d["teams"][0]["players"]}

    def test_rango(self):
        self.assertEqual(elos.rango(0), {"tier": "IRON", "division": "IV", "lp": 0})
        self.assertEqual(elos.rango(2233), {"tier": "EMERALD", "division": "II", "lp": 33})
        self.assertEqual(elos.rango(2799), {"tier": "DIAMOND", "division": "I", "lp": 99})
        self.assertEqual(elos.rango(3210), {"tier": "MASTER", "division": "I", "lp": 410})

    def test_una_por_pasada_de_nueva_a_vieja(self):
        for mid, t in (("EUW1_1", NOW - 30 * H), ("EUW1_2", NOW - H), ("EUW1_404", NOW - 2 * H), ("EUW1_9", NOW - 8 * 24 * H)):
            self.st.write_detail(mid, detalle(mid, t))
        r = RiotFalso()
        self.assertEqual([elos.completar(self.st, r, NOW) for _ in range(4)], ["EUW1_2", "EUW1_404", "EUW1_1", None])
        self.assertEqual(r.pedidas[0], ("euw1", "EUW1_2"))
        d, e = self.servido("EUW1_2")
        self.assertEqual(d["eloAt"], NOW)
        self.assertEqual(e, {"a": {"tier": "GOLD", "division": "II", "lp": 40}, "b": None,
                             "c": {"tier": "MASTER", "division": "I", "lp": 210}, "d": "?"})
        self.assertEqual(self.servido("EUW1_404")[1], dict.fromkeys("abcd", "?"))
        d, e = self.servido("EUW1_9")
        self.assertNotIn("eloAt", d)

    def test_los_del_grupo_con_su_elo_de_entonces(self):
        t = NOW - 30 * H
        self.st.write_detail("EUW1_1", detalle("EUW1_1", t))
        self.st.write_lp_hist({"a#euw": [[t - 5 * H, 1250, 10], [t + 60_000, 1272, 11], [t + 2 * H, 1290, 12]], "b#euw": [[t + H, 900, 3]]})
        self.assertEqual(self.servido("EUW1_1")[1], {"a": elos.rango(1272), "b": "?", "c": "?", "d": "?"})
        elos.completar(self.st, RiotFalso(), NOW)
        self.assertEqual(self.servido("EUW1_1")[1]["a"], elos.rango(1272))

    def test_sin_la_tabla(self):
        self.st.write_detail("EUW1_1", detalle("EUW1_1", NOW))
        self.st.db.execute("DROP TABLE elo_partida")
        self.assertEqual(self.servido("EUW1_1")[1], dict.fromkeys("abcd", "?"))


if __name__ == "__main__":
    unittest.main()
