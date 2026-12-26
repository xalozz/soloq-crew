"""Elo de los 10 jugadores en el detalle de una partida (Riot no lo incluye en los datos de la partida).

- `completar` (actualizador, tras cada pasada): consulta el elo de los 10 de la partida más reciente que aún no lo
  tenga y lo guarda en `elo_partida`. Una partida por pasada (unas 11 peticiones), así que las nuevas lo tienen al
  minuto de acabar y las de la última semana se van rellenando sin acercarse al límite de Riot.
- `poner` (servidor, al servir data/matches/<id>.json): añade `elo` a cada jugador y `eloAt` (cuándo se consultó). El de
  los del grupo sale de sus fotos de LP, que sí son de aquel momento.

Va aparte de run_pass: las peticiones y los JSON de la pasada siguen siendo los mismos que los de Node (paridad).
"""

import json
import logging
import sqlite3

from .js import dumps
from .riot import RiotError, is_key_error
from .stats import APEX, TIER_ORDER

log = logging.getLogger("soloq")

DAY = 86_400_000
DIAS = 7                  # más atrás, el elo de hoy ya no dice nada del de la partida
MARGEN_FOTO = 5 * 60_000  # lo que tarda como mucho el actualizador en ver el LP nuevo
DIVS = ["IV", "III", "II", "I"]


def rango(puntos):
    """De la puntuación de una foto de LP a rango. De Maestro para arriba la foto no distingue: sale Maestro."""
    if puntos >= 2800:
        return {"tier": "MASTER", "division": "I", "lp": puntos - 2800}
    return {"tier": TIER_ORDER[puntos // 400], "division": DIVS[puntos % 400 // 100], "lp": puntos % 100}


def _solo(entries):
    e = next((x for x in entries if x.get("queueType") == "RANKED_SOLO_5x5"), None)
    return {"tier": e["tier"], "division": "I" if e["tier"] in APEX else e["rank"], "lp": e["leaguePoints"]} if e else None


def pendiente(store, now):
    r = store.db.execute(
        "SELECT id FROM detalle WHERE id NOT IN (SELECT id FROM elo_partida) AND json_extract(datos, '$.t') > ?"
        " ORDER BY json_extract(datos, '$.t') DESC LIMIT 1", (now - DIAS * DAY,)).fetchone()
    return r[0] if r else None


def completar(store, riot, now):
    """Guarda el elo de una partida pendiente. Devuelve su id, o None si no queda ninguna."""
    mid = pendiente(store, now)
    if not mid:
        return None
    region = mid.split("_")[0].lower()
    elos = {}
    try:
        jugadores = riot.match(region, mid)["info"]["participants"]
    except RiotError as err:
        if err.status != 404:
            raise
        jugadores = []  # ya no existe: se apunta vacía para no pedirla cada minuto
    for p in jugadores:
        if not p.get("riotIdGameName"):
            continue
        try:
            elos[f"{p['riotIdGameName']}#{p.get('riotIdTagline')}"] = _solo(riot.league_entries(region, p["puuid"]))
        except RiotError as err:
            if is_key_error(err):
                raise
            log.warning("  ! elo en %s: %s", mid, err.status)
    store.db.execute("INSERT OR REPLACE INTO elo_partida VALUES (?, ?, ?)", (mid, now, dumps(elos)))
    return mid


def poner(con, text):
    """El JSON de un detalle con el elo de cada jugador: null = sin clasificar; sin `elo` = no se sabe."""
    d = json.loads(text)
    elos = {}
    try:
        r = con.execute("SELECT t, datos FROM elo_partida WHERE id = ?", (d.get("id"),)).fetchone()
        if r:
            d["eloAt"], elos = r[0], json.loads(r[1])
    except sqlite3.Error:  # la tabla la crea el actualizador al arrancar
        pass
    for p in (p for t in d.get("teams") or [] for p in t["players"]):
        rid = p.get("rid") or ""
        foto = con.execute("SELECT puntos FROM foto_lp WHERE clave = ? AND t <= ? ORDER BY t DESC LIMIT 1",
                           (rid.lower(), (d.get("t") or 0) + MARGEN_FOTO)).fetchone()
        if foto and foto[0] >= 0:
            p["elo"] = rango(foto[0])
        elif rid in elos:
            p["elo"] = elos[rid]
    return dumps(d)
