"""Partidas en curso: qué se guarda tras la pasada y qué sirve la web en la dirección de la partida."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from soloq import config, elos, server, vivo
from soloq.store import Store

HOST = "soloq-nuevo.xalozz.es"
DD = {"champs": {"51": "Caitlyn", "126": "Jayce", "1": "Annie"}, "spells": {"4": "SummonerFlash", "7": "SummonerHeal"},
      "runes": {"8008": "ritmo.png", "8300": "inspiracion.png"}}


def partida(gid=7, inicio=0):
    return {"gameId": gid, "platformId": "EUW1", "gameQueueConfigId": 420, "gameStartTime": inicio,
            "bannedChampions": [{"championId": 1, "teamId": 100, "pickTurn": 1}, {"championId": -1, "teamId": 200, "pickTurn": 6}],
            "participants": [
                {"puuid": None, "riotId": "Jayce", "championId": 126, "teamId": 200, "spell1Id": 4, "spell2Id": 7},
                {"puuid": "pa", "riotId": "Ana#EUW", "championId": 51, "teamId": 100, "spell1Id": 7, "spell2Id": 4,
                 "perks": {"perkIds": [8008, 1], "perkStyle": 8000, "perkSubStyle": 8300}}]}


class Vivo(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self._cfg = (config.DB_PATH, config.HOSTS)
        config.DB_PATH, config.HOSTS = self.tmp / "soloq.db", [HOST]
        self.st = Store(config.DB_PATH)
        server._local.__dict__.clear()
        self.web = TestClient(server.app, base_url=f"https://{HOST}")
        self.cargas = 0

    def tearDown(self):
        self.st.close()
        con = getattr(server._local, "con", None)
        if con:
            con.close()
        server._local.__dict__.clear()
        config.DB_PATH, config.HOSTS = self._cfg
        shutil.rmtree(self.tmp, ignore_errors=True)

    def dd(self):
        self.cargas += 1
        return DD

    def test_de_principio_a_fin(self):
        vivo.guardar(self.st, [partida()], self.dd)
        elos._guardar(self.st, "EUW1_7", 0, {"Ana#EUW": {"tier": "GOLD", "division": "II", "lp": 40, "t": 5}})
        j = self.web.get("/data/matches/EUW1_7.json").json()
        self.assertEqual((j["live"], j["q"], j["s"]), (True, 420, None))
        azul, rojo = j["teams"]
        self.assertEqual((azul["teamId"], azul["bans"], rojo["bans"]), (100, ["Annie"], []))
        self.assertEqual(azul["players"], [{"rid": "Ana#EUW", "champ": "Caitlyn", "spells": ["SummonerHeal", "SummonerFlash"],
                                            "runes": ["ritmo.png", "inspiracion.png"], "elo": {"tier": "GOLD", "division": "II", "lp": 40}}])
        self.assertEqual(rojo["players"], [{"rid": None, "champ": "Jayce", "spells": ["SummonerFlash", "SummonerHeal"], "runes": [None, None]}])
        # La siguiente pasada ya trae la hora de inicio y no vuelve a cargar Data Dragon
        vivo.guardar(self.st, [partida(inicio=1000)], self.dd)
        self.assertEqual((self.web.get("/data/matches/EUW1_7.json").json()["s"], self.cargas), (1000, 1))
        # Acaba: 404 hasta que llega el detalle, y luego el detalle
        vivo.guardar(self.st, [], self.dd)
        self.assertEqual(self.web.get("/data/matches/EUW1_7.json").status_code, 404)
        self.st.write_detail("EUW1_7", {"id": "EUW1_7", "t": 9000, "dur": 1800, "teams": []})
        self.assertNotIn("live", self.web.get("/data/matches/EUW1_7.json").json())

    def test_sin_data_dragon_se_reintenta(self):
        vivo.guardar(self.st, [partida()], lambda: {"champs": {}})
        self.assertIsNone(vivo.leer(self.st.db, "EUW1_7"))
        vivo.guardar(self.st, [partida()], self.dd)
        self.assertEqual(json.loads(vivo.leer(self.st.db, "EUW1_7"))["id"], "EUW1_7")


if __name__ == "__main__":
    unittest.main()
