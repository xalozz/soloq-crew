"""Partidas en curso de los del grupo, para abrirlas desde «Jugando ahora».

Tras cada pasada se guardan en `estado` (clave `en_vivo`) los equipos, bans, hechizos y runas de las que se están jugando,
y el servidor las sirve en la misma dirección que tendrá su detalle al acabar (data/matches/<id>.json), con `live: true`.
No cuesta peticiones a Riot: es lo que la pasada ya ha pedido para saber quién juega. A los que juegan en modo anónimo
Riot los da sin puuid y con el nombre del campeón: salen con `rid` null. KDA, farm y objetos no los da hasta que acaba.
"""

import json
import sqlite3

from .js import dumps

K_VIVO = "en_vivo"


def id_de(g):
    return f"{g.get('platformId')}_{g.get('gameId')}"


def compacta(g, dd):
    def nombre(tipo, clave):
        return (dd.get(tipo) or {}).get(str(clave))

    equipos = []
    for tid in sorted({p.get("teamId") for p in g.get("participants") or []}):
        jugadores = []
        for p in g["participants"]:
            if p.get("teamId") != tid:
                continue
            perks = p.get("perks") or {}
            jugadores.append({
                "rid": p.get("riotId") if p.get("puuid") else None,
                "champ": nombre("champs", p.get("championId")),
                "spells": [nombre("spells", p.get("spell1Id")), nombre("spells", p.get("spell2Id"))],
                "runes": [nombre("runes", (perks.get("perkIds") or [None])[0]), nombre("runes", perks.get("perkSubStyle"))],
            })
        bans = [nombre("champs", b.get("championId")) for b in g.get("bannedChampions") or [] if b.get("teamId") == tid]
        equipos.append({"teamId": tid, "bans": [b for b in bans if b], "players": jugadores})
    return {"id": id_de(g), "live": True, "q": g.get("gameQueueConfigId"), "s": g.get("gameStartTime") or None, "teams": equipos}


def guardar(store, vivas, cargar_dd):
    """`cargar_dd` (nombres de campeones, hechizos y runas) solo se llama si hay alguna partida nueva."""
    antes = store.get_state(K_VIVO, [])
    vistas = {x["id"]: x for x in antes}
    dd, ahora = None, []
    for g in vivas:
        x = vistas.get(id_de(g))
        if x:
            ahora.append({**x, "s": g.get("gameStartTime") or None})  # mientras carga no hay hora de inicio
            continue
        dd = dd or cargar_dd()
        if dd.get("champs"):  # sin Data Dragon no hay ni nombres: se reintenta en la siguiente pasada
            ahora.append(compacta(g, dd))
    if ahora != antes:
        store.set_state(K_VIVO, ahora)


def leer(con, mid):
    """JSON de una partida en curso, o None."""
    try:
        r = con.execute("SELECT datos FROM estado WHERE clave = ?", (K_VIVO,)).fetchone()
    except sqlite3.Error:
        return None
    x = next((x for x in json.loads(r[0]) if x["id"] == mid), None) if r else None
    return dumps(x) if x else None
