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
        self.pedidas, self.elos, self.lp = [], [], 40

    def match(self, region, mid):
        self.pedidas.append((region, mid))
        if mid == "EUW1_404":
            raise RiotError(404, "x")
        return {"info": {"participants": [{"puuid": n, "riotIdGameName": n, "riotIdTagline": "EUW"} for n in "abcd"]}}

    def league_entries(self, region, puuid):
        self.elos.append(puuid)
        flex = {"queueType": "RANKED_FLEX_SR", "tier": "IRON", "rank": "IV", "leaguePoints": 1}
        if puuid == "d":
            raise RiotError(0, "x")
        return {"a": [flex, {"queueType": "RANKED_SOLO_5x5", "tier": "GOLD", "rank": "II", "leaguePoints": self.lp}], "b": [flex],
                "c": [{"queueType": "RANKED_SOLO_5x5", "tier": "MASTER", "rank": "I", "leaguePoints": 210}]}[puuid]


def viva(gid, q=420):
    """Como la da Riot en directo: c juega en modo anónimo (sin puuid y con el campeón por nombre)."""
    return {"gameId": gid, "platformId": "EUW1", "gameQueueConfigId": q, "participants": [
        {"puuid": "a", "riotId": "a#EUW"}, {"puuid": "b", "riotId": "b#EUW"}, {"puuid": None, "riotId": "Jayce"}, {"puuid": "d", "riotId": "d#EUW"}]}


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
        """(elo de cada uno, cuándo se consultó el de los que no es el del inicio)"""
        d = json.loads(elos.poner(self.st.db, self.st.read_detail_raw(mid)))
        ps = d["teams"][0]["players"]
        return {p["rid"][0]: p.get("elo", "?") for p in ps}, {p["rid"][0]: p["eloT"] for p in ps if "eloT" in p}

    def test_rango(self):
        self.assertEqual(elos.rango(0), {"tier": "IRON", "division": "IV", "lp": 0})
        self.assertEqual(elos.rango(2233), {"tier": "EMERALD", "division": "II", "lp": 33})
        self.assertEqual(elos.rango(2799), {"tier": "DIAMOND", "division": "I", "lp": 99})
        self.assertEqual(elos.rango(3210), {"tier": "MASTER", "division": "I", "lp": 410})

    def test_en_juego_y_al_acabar(self):
        r = RiotFalso()
        inicio, fin = NOW, NOW + H // 2
        self.assertIsNone(elos.en_juego(self.st, r, [viva(5, q=440)], lambda: inicio))   # Flex: no
        self.assertEqual(elos.en_juego(self.st, r, [viva(5, q=440), viva(1)], lambda: inicio), "EUW1_1")
        self.assertEqual(r.elos, ["a", "b", "d"])
        self.assertIsNone(elos.en_juego(self.st, r, [viva(1)], lambda: inicio + 60_000))  # ya guardada
        # Acaba: a ha ganado LP, pero vale el de antes; solo se pide lo que faltaba
        r.lp, r.elos = 61, []
        self.st.write_detail("EUW1_1", detalle("EUW1_1", fin))
        self.assertEqual(elos.completar(self.st, r, lambda: fin + 90_000), "EUW1_1")
        self.assertEqual(r.elos, ["c", "d"])
        e, tarde = self.servido("EUW1_1")
        self.assertEqual(e, {"a": {"tier": "GOLD", "division": "II", "lp": 40}, "b": None,
                             "c": {"tier": "MASTER", "division": "I", "lp": 210}, "d": "?"})
        self.assertEqual(tarde, {"c": fin + 90_000})
        self.assertIsNone(elos.completar(self.st, r, lambda: fin + 90_000))

    def test_si_no_falta_nadie_no_gasta(self):
        """Una partida con todos vistos en directo se cierra sin peticiones y se pasa a la siguiente."""
        r = RiotFalso()
        self.st.write_detail("EUW1_2", {**detalle("EUW1_2", NOW), "teams": [{"teamId": 100, "players": [{"rid": "a#EUW"}, {"rid": "b#EUW"}]}]})
        self.st.write_detail("EUW1_1", detalle("EUW1_1", NOW - H))
        elos.en_juego(self.st, r, [viva(2)], lambda: NOW - 1)
        self.assertEqual(elos.completar(self.st, r, lambda: NOW + 1), "EUW1_1")
        self.assertEqual(r.pedidas, [("euw1", "EUW1_1")])
        self.assertEqual(self.servido("EUW1_2")[1], {})

    def test_una_por_pasada_de_nueva_a_vieja(self):
        for mid, t in (("EUW1_1", NOW - 30 * H), ("EUW1_2", NOW - H), ("EUW1_404", NOW - 2 * H), ("EUW1_9", NOW - 8 * 24 * H)):
            self.st.write_detail(mid, detalle(mid, t))
        r = RiotFalso()
        self.assertEqual([elos.completar(self.st, r, lambda: NOW) for _ in range(4)], ["EUW1_2", "EUW1_404", "EUW1_1", None])
        self.assertEqual(self.servido("EUW1_2")[1], {"a": NOW, "c": NOW})
        self.assertEqual(self.servido("EUW1_404")[0], dict.fromkeys("abcd", "?"))
        self.assertEqual(self.servido("EUW1_9")[0], dict.fromkeys("abcd", "?"))

    def test_filas_de_la_primera_version(self):
        """Las guardadas el 26 dic 2026 por la mañana no llevan `t` en cada jugador: vale la de la fila."""
        self.st.write_detail("EUW1_1", detalle("EUW1_1", NOW - H))
        self.st.db.execute("INSERT INTO elo_partida VALUES ('EUW1_1', ?, ?)", (NOW, '{"a#EUW":{"tier":"GOLD","division":"II","lp":40}}'))
        e, tarde = self.servido("EUW1_1")
        self.assertEqual((e["a"]["lp"], tarde), (40, {"a": NOW}))

    def test_los_del_grupo_con_su_foto_de_antes(self):
        t = NOW - 30 * H
        self.st.write_detail("EUW1_1", detalle("EUW1_1", t))
        self.st.write_lp_hist({"a#euw": [[t - 5 * H, 1250, 10], [t + 60_000, 1272, 11]], "b#euw": [[t + H, 900, 3]]})
        self.assertEqual(self.servido("EUW1_1"), ({"a": elos.rango(1250), "b": "?", "c": "?", "d": "?"}, {}))
        elos.completar(self.st, RiotFalso(), lambda: NOW)
        e, tarde = self.servido("EUW1_1")
        self.assertEqual((e["a"], tarde), (elos.rango(1250), {"c": NOW}))

    def test_sin_la_tabla(self):
        self.st.write_detail("EUW1_1", detalle("EUW1_1", NOW))
        self.st.db.execute("DROP TABLE elo_partida")
        self.assertEqual(self.servido("EUW1_1")[0], dict.fromkeys("abcd", "?"))


if __name__ == "__main__":
    unittest.main()
