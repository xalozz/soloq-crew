"""Elo que tenían los 10 jugadores al empezar una partida (Riot no lo incluye en los datos de la partida).

Riot solo da el elo actual, pero mientras se juega no cambia: basta con consultarlo durante la partida.
- `en_juego` (actualizador, tras cada pasada): el elo de los 10 de una partida en curso de alguien del grupo. Los que
  juegan en modo anónimo llegan sin identificar hasta que acaba.
- `completar`: al terminar, los que faltan (anónimos, o todos si no se vio en directo) con su elo de después; también
  rellena las partidas de la última semana.
- `poner` (servidor, al servir data/matches/<id>.json): añade `elo` a cada jugador y, si se consultó con la partida ya
  acabada, `eloT` (cuándo). El de los del grupo sale de su última foto de LP anterior al final de la partida.

Como mucho una partida por pasada (unas 11 peticiones), para no acercarse al límite de Riot. Va aparte de run_pass: las
peticiones y los JSON de la pasada siguen siendo los mismos que los de Node (paridad).

Tabla elo_partida: id, t (0 = todavía sin cerrar) y datos {riotId: {tier, division, lp, t de la consulta} | null}.
"""

import json
import logging
import sqlite3

from .js import dumps
from .riot import RiotError, is_key_error
from .stats import APEX, TIER_ORDER
from .vivo import id_de

log = logging.getLogger("soloq")

DAY = 86_400_000
DIAS = 7  # más atrás, el elo de hoy ya no dice nada del de la partida
SOLOQ = 420
DIVS = ["IV", "III", "II", "I"]


def rango(puntos):
    """De la puntuación de una foto de LP a rango. De Maestro para arriba la foto no distingue: sale Maestro."""
    if puntos >= 2800:
        return {"tier": "MASTER", "division": "I", "lp": puntos - 2800}
    return {"tier": TIER_ORDER[puntos // 400], "division": DIVS[puntos % 400 // 100], "lp": puntos % 100}


def _solo(entries):
    e = next((x for x in entries if x.get("queueType") == "RANKED_SOLO_5x5"), None)
    return {"tier": e["tier"], "division": "I" if e["tier"] in APEX else e["rank"], "lp": e["leaguePoints"]} if e else None


def _consultar(riot, region, mid, jugadores, reloj):
    """{riotId: elo o None} de [(riotId, puuid)]; si Riot falla con uno, ese se queda fuera."""
    out = {}
    for rid, puuid in jugadores:
        try:
            e = _solo(riot.league_entries(region, puuid))
        except RiotError as err:
            if is_key_error(err):
                raise
            log.warning("  ! elo en %s: %s", mid, err.status)
            continue
        out[rid] = {**e, "t": reloj()} if e else None
    return out


def _fila(store, mid):
    r = store.db.execute("SELECT datos FROM elo_partida WHERE id = ?", (mid,)).fetchone()
    return json.loads(r[0]) if r else None


def _guardar(store, mid, t, elos):
    store.db.execute("INSERT OR REPLACE INTO elo_partida VALUES (?, ?, ?)", (mid, t, dumps(elos)))


def en_juego(store, riot, vivas, reloj):
    """Guarda el elo de los jugadores de una partida en curso. `vivas`: las que ha visto la pasada, tal cual las da Riot."""
    for g in vivas:
        mid = id_de(g)
        if g.get("gameQueueConfigId") != SOLOQ or _fila(store, mid) is not None:
            continue
        jugadores = [(p["riotId"], p["puuid"]) for p in g.get("participants") or [] if p.get("puuid") and p.get("riotId")]
        _guardar(store, mid, 0, _consultar(riot, mid.split("_")[0].lower(), mid, jugadores, reloj))
        return mid
    return None


def pendiente(store, now):
    """(id, detalle) de la partida terminada más reciente que aún no se ha cerrado."""
    r = store.db.execute(
        "SELECT id, datos FROM detalle WHERE id NOT IN (SELECT id FROM elo_partida WHERE t > 0) AND json_extract(datos, '$.t') > ?"
        " ORDER BY json_extract(datos, '$.t') DESC LIMIT 1", (now - DIAS * DAY,)).fetchone()
    return (r[0], json.loads(r[1])) if r else None


def completar(store, riot, reloj):
    """Cierra partidas terminadas hasta dar con una que necesite peticiones. Devuelve su id, o None si no queda ninguna."""
    while p := pendiente(store, reloj()):
        mid, detalle = p
        elos = _fila(store, mid) or {}
        faltan = {x["rid"] for t in detalle["teams"] for x in t["players"]} - elos.keys()
        if faltan:
            region = mid.split("_")[0].lower()
            try:
                parts = riot.match(region, mid)["info"]["participants"]
            except RiotError as err:
                if err.status != 404:
                    raise
                parts = []  # ya no existe: se cierra con lo que haya para no pedirla cada minuto
            jugadores = [(f"{x.get('riotIdGameName')}#{x.get('riotIdTagline')}", x["puuid"]) for x in parts]
            elos.update(_consultar(riot, region, mid, [x for x in jugadores if x[0] in faltan], reloj))
        _guardar(store, mid, reloj(), elos)
        if faltan:
            return mid
    return None


def poner(con, text):
    """El JSON de un detalle con el elo de cada jugador: null = sin clasificar; sin `elo` = no se sabe."""
    d = json.loads(text)
    fin = d.get("t") or 1 << 62  # en curso (vivo.py): todo lo que hay es de antes de que acabe
    cierre, elos = 0, {}
    try:
        r = con.execute("SELECT t, datos FROM elo_partida WHERE id = ?", (d.get("id"),)).fetchone()
        if r:
            cierre, elos = r[0], json.loads(r[1])
    except sqlite3.Error:  # la tabla la crea el actualizador al arrancar
        pass
    for p in (p for t in d.get("teams") or [] for p in t["players"]):
        rid = p.get("rid") or ""
        foto = con.execute("SELECT puntos FROM foto_lp WHERE clave = ? AND t < ? ORDER BY t DESC LIMIT 1", (rid.lower(), fin)).fetchone()
        if foto and foto[0] >= 0:
            p["elo"] = rango(foto[0])
        elif rid in elos:
            e = p["elo"] = elos[rid]
            t = e.pop("t", cierre) if e else 0
            if t >= fin and e:
                p["eloT"] = t
    return dumps(d)
