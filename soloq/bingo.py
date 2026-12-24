"""Reto de tipo «bingo»: cada uno tiene un cartón de 5×5 (centro libre) con hazañas que se tachan solas con sus
partidas de SoloQ (cuenta principal) durante el reto.

- Cartón: 8 fáciles, 2 «de la vergüenza», 10 medias y 4 difíciles, sorteadas de forma fija a partir del id del reto
  y el nombre del jugador. Ojo: cambiar CASILLAS a mitad de un reto cambia los cartones en juego.
- Clasificación: por orden de bingo (quien lo canta antes, 1.º; el siguiente, 2.º…); detrás, por casillas tachadas y,
  a igualdad, quien llegó antes a ese número. Gana el primer bingo; si nadie lo canta, quien más casillas tenga.
- Avisos (web y Discord, tipo «bingo»): casillas nuevas de cada uno, primera línea de cada uno y bingo. Lo ya
  avisado se guarda en la tabla `estado` (clave `bingo_avisos`).
- Progreso: cada casilla pendiente lleva en `p` cómo va (2/3 roles, división a la que llegar, mejor marca…).
"""

import hashlib
import math
from datetime import date

from .events import DIVS, TIER_ES, TIERS
from .tiempo import day_start, madrid_parts

K_AVISOS = "bingo_avisos"
MIN = 60_000
REMAKE_S = 600
CENTRO = 12
REPARTO = {"f": 8, "v": 2, "m": 10, "d": 4}
LINEAS = ([[r * 5 + c for c in range(5)] for r in range(5)] + [[r * 5 + c for r in range(5)] for c in range(5)]
          + [[i * 6 for i in range(5)], [i * 4 + 4 for i in range(5)]])

# clave: (nivel, icono, texto corto del cartón, descripción). Niveles: f fácil, v de la vergüenza, m media, d difícil.
CASILLAS = {
    "larga": ("f", "⏳", "Ganar 40+ min", "Ganar una partida de más de 40 minutos"),
    "rapida": ("f", "⚡", "Ganar en <20 min", "Ganar una partida en menos de 20 minutos"),
    "fb": ("f", "🩸", "First blood", "Hacer la primera sangre"),
    "triple": ("f", "🔱", "Triple kill", "Hacer un triple kill (o más)"),
    "nuevo": ("m", "🆕", "Ganar con un campeón nuevo", "Ganar con un campeón que no habías jugado esta temporada"),
    "maraton": ("f", "🛋️", "5 partidas en un día", "Jugar 5 partidas el mismo día"),
    "cortaRacha": ("f", "🌤️", "Cortar racha de 3 derrotas", "Ganar justo después de perder 3 seguidas"),
    "tresRoles": ("f", "🔄", "Ganar en 3 roles", "Ganar al menos una partida en 3 roles distintos"),
    "kp": ("f", "🤝", "Ganar con 70 % de KP", "Ganar participando en el 70 % de las kills del equipo"),
    "feed": ("v", "💀", "Perder con 10+ muertes", "Perder una partida muriendo 10 veces o más"),
    "tirada": ("v", "🎁", "Tirar una ganada", "Perder una partida después de ir 5.000 de oro por delante"),
    "ffTemprano": ("v", "🏳️", "Rendirse antes del 20", "Perder por rendición antes del minuto 20"),
    "tresDia": ("v", "🧊", "3 derrotas seguidas en un día", "Perder 3 seguidas el mismo día"),
    "sinMorir": ("m", "😇", "Ganar sin morir", "Ganar una partida sin morir ni una vez"),
    "diezKills": ("m", "🔪", "10+ kills", "Hacer 10 kills o más en una partida"),
    "asist25": ("m", "🫶", "25+ asistencias", "Hacer 25 asistencias o más en una partida"),
    "mochila": ("m", "🎒", "Ganar con 30 % del daño", "Ganar haciendo el 30 % o más del daño de tu equipo"),
    "remontada": ("m", "🧗", "Remontar 5k de oro", "Ganar después de ir 5.000 de oro por detrás"),
    "cs8": ("m", "🌾", "Ganar con 8+ CS/min", "Ganar con 8 o más de CS por minuto"),
    "duo": ("m", "👯", "Ganar en dúo con el grupo", "Ganar una partida con otro del grupo en tu equipo"),
    "vision": ("m", "👁️", "2+ de visión/min", "Hacer 2 o más de visión por minuto en una partida"),
    "tresSeguidas": ("m", "🔥", "3 victorias seguidas", "Ganar 3 seguidas durante el reto"),
    "ka30": ("m", "💥", "30+ kills + asistencias", "Sumar 30 o más entre kills y asistencias en una partida"),
    "tresDias": ("m", "📅", "3 días seguidos jugando", "Jugar al menos una partida 3 días seguidos"),
    "quadra": ("d", "✋", "Cuádruple o penta", "Hacer un cuádruple kill o un pentakill"),
    "perfecta": ("d", "💎", "Ganar 10/0 o mejor", "Ganar con 10 kills o más y sin morir"),
    "sube": ("d", "⬆️", "Subir de división", "Estar en una división más alta que al empezar el reto"),
    "cinco": ("d", "🚀", "5 victorias seguidas", "Ganar 5 seguidas durante el reto"),
    "quince": ("d", "☠️", "15+ kills", "Hacer 15 kills o más en una partida"),
    "festiva": ("d", "🎄", "Ganar en Nochebuena, Nochevieja o Navidad", "Ganar una partida el 24, el 25 o el 31 de diciembre, a cualquier hora"),
}
FESTIVOS = (24, 25, 31)  # de diciembre, día de inicio de la partida en hora de Madrid


def _h(*parts):
    return int(hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest(), 16)


def _festiva_cabe(frm, to):
    t = frm
    while t < to:
        p = madrid_parts(t)
        if p["m"] == 12 and p["d"] in FESTIVOS:
            return True
        t += 864e5
    return False


def carton(cid, name, frm, to):
    """Las 25 claves del cartón (la central es None: casilla libre)."""
    keys = []
    for lvl, n in REPARTO.items():
        pool = [k for k, v in CASILLAS.items() if v[0] == lvl and (k != "festiva" or _festiva_cabe(frm, to))]
        pool.sort(key=lambda k: _h(cid, name, k))
        keys += pool[:n]
    keys.sort(key=lambda k: _h(cid, name, "pos", k))
    return keys[:CENTRO] + [None] + keys[CENTRO:]


def _fin(g):
    return g["t"] + (g.get("dur") or 0) * 1000


def _tachar(name, games_all, frm, cutoff, points, por_partida):
    """Primera vez que se cumple cada casilla: {clave: (instante, partida o None)}."""
    season = sorted(games_all, key=lambda g: g["t"])
    out = {}

    def mark(k, t, g=None):
        if k not in out:
            out[k] = (t, g)

    vistos = set()
    racha_l_prev = 0
    seguidas = 0
    roles = set()
    por_dia = {}
    derrotas_dia = (None, 0)
    ordinales = set()
    for g in season:
        dentro = frm <= g["t"] < cutoff and (g.get("dur") or 0) >= REMAKE_S
        champ = g.get("champ")
        win = bool(g.get("win"))
        if not dentro:
            if g["t"] < frm:
                vistos.add(champ)
                racha_l_prev = 0 if win else racha_l_prev + 1
            continue
        t = _fin(g)
        mins = (g.get("dur") or 0) / 60
        k, d, a = g.get("k", 0), g.get("d", 0), g.get("a", 0)
        gold = g.get("gold") or {}
        if win and mins >= 40:
            mark("larga", t, g)
        if win and mins < 20:
            mark("rapida", t, g)
        if g.get("fb"):
            mark("fb", t, g)
        if g.get("triple") or g.get("quadra") or g.get("penta"):
            mark("triple", t, g)
        if win and champ not in vistos:
            mark("nuevo", t, g)
        vistos.add(champ)
        dia = day_start(g["t"])
        pd = madrid_parts(g["t"])
        o = date(pd["y"], pd["m"], pd["d"]).toordinal()
        ordinales.add(o)
        por_dia[dia] = por_dia.get(dia, 0) + 1
        if por_dia[dia] >= 5:
            mark("maraton", t, g)
        if win and racha_l_prev >= 3:
            mark("cortaRacha", t, g)
        racha_l_prev = 0 if win else racha_l_prev + 1
        if win and g.get("role"):
            roles.add(g["role"])
            if len(roles) >= 3:
                mark("tresRoles", t, g)
        if win and (g.get("kp") or 0) >= 70:
            mark("kp", t, g)
        if not win and d >= 10:
            mark("feed", t, g)
        if not win and (gold.get("maxLead") or 0) >= 5000:
            mark("tirada", t, g)
        if not win and g.get("ff") and mins < 20:
            mark("ffTemprano", t, g)
        if not win:
            derrotas_dia = (dia, derrotas_dia[1] + 1) if derrotas_dia[0] == dia else (dia, 1)
            if derrotas_dia[1] >= 3:
                mark("tresDia", t, g)
        else:
            derrotas_dia = (dia, 0)
        if win and d == 0:
            mark("sinMorir", t, g)
        if k >= 10:
            mark("diezKills", t, g)
        if a >= 25:
            mark("asist25", t, g)
        if win and g.get("teamDmg") and (g.get("dmg") or 0) / g["teamDmg"] >= 0.30:
            mark("mochila", t, g)
        if win and (gold.get("maxDef") or 0) <= -5000:
            mark("remontada", t, g)
        if win and mins and (g.get("cs") or 0) / mins >= 8:
            mark("cs8", t, g)
        otros = [x for x in por_partida.get(g.get("id"), []) if x[0] != name]
        if win and any(x[1] == win for x in otros):
            mark("duo", t, g)
        if mins and (g.get("vis") or 0) / mins >= 2:
            mark("vision", t, g)
        seguidas = seguidas + 1 if win else 0
        if seguidas >= 3:
            mark("tresSeguidas", t, g)
        if seguidas >= 5:
            mark("cinco", t, g)
        if k + a >= 30:
            mark("ka30", t, g)
        if {o - 1, o - 2} <= ordinales:
            mark("tresDias", t, g)
        if g.get("quadra") or g.get("penta"):
            mark("quadra", t, g)
        if win and k >= 10 and d == 0:
            mark("perfecta", t, g)
        if k >= 15:
            mark("quince", t, g)
        if win and pd["m"] == 12 and pd["d"] in FESTIVOS:
            mark("festiva", t, g)
    # división: la del principio del reto frente a cualquier momento posterior
    pts = sorted(((x[0], x[1]) for x in points), key=lambda x: x[0])
    start = None
    for t, s in pts:
        if t <= frm:
            start = s
    if start is None:
        start = next((s for t, s in pts if t >= frm), None)
    if start is not None:
        for t, s in pts:
            if frm <= t < cutoff and s // 100 > start // 100:
                mark("sube", t)
                break
    return out


ROL_ES = {"TOP": "top", "JUNGLE": "jungla", "MIDDLE": "mid", "BOTTOM": "ADC", "UTILITY": "support"}


def _lista(xs, nexo="y"):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else f"{', '.join(xs[:-1])} {nexo} {xs[-1]}" if xs else "–"


def _dec(x, n=1):
    """Con n decimales y sin redondear hacia arriba: una marca que no llega no puede parecer que llega."""
    f = 10 ** n
    return f"{math.floor(x * f) / f:.{n}f}".replace(".", ",")


def _reloj(seg):
    return f"{int(seg // 60)}:{int(seg % 60):02d}"


def _division(n):
    """Nombre del escalón de 100 LP número n (0 = Hierro IV)."""
    if n >= 28:
        return f"Maestro con {(n - 28) * 100} LP" if n > 28 else "Maestro"
    return f"{TIER_ES[TIERS[n // 4]]} {DIVS[n % 4]}"


def _plural(n, uno, varios):
    return f"{n} {uno if n == 1 else varios}"


def _progreso(name, games_all, frm, now, points, por_partida):
    """Cómo va cada casilla por tachar: {clave: {"n": texto corto para el cartón, "det": [[rótulo, valor]…]}}.
    Mismos criterios que _tachar; solo se publica de las casillas pendientes y con el reto en juego."""
    season = sorted((g for g in games_all if g["t"] < now), key=lambda g: g["t"])
    mias = [g for g in season if g["t"] >= frm and (g.get("dur") or 0) >= REMAKE_S]
    antes = [g for g in season if g["t"] < frm]
    ganadas = [g for g in mias if g.get("win")]
    perdidas = [g for g in mias if not g.get("win")]
    hoy = day_start(now)
    out = {}

    def poner(k, n, *det):
        out[k] = {"n": n, "det": [list(x) for x in det]}

    # Rachas: la de derrotas viene de antes del reto; la de victorias, solo desde que empezó
    derrotas = 0
    for g in antes + mias:
        derrotas = 0 if g.get("win") else derrotas + 1
    victorias = mejor_v = 0
    for g in mias:
        victorias = victorias + 1 if g.get("win") else 0
        mejor_v = max(mejor_v, victorias)
    poner("cortaRacha", f"{min(derrotas, 3)}/3", ("Derrotas seguidas ahora", str(derrotas)),
          *([("Siguiente paso", "la próxima victoria la tacha")] if derrotas >= 3 else []))
    for k, meta in (("tresSeguidas", 3), ("cinco", 5)):
        poner(k, f"{victorias}/{meta}", ("Victorias seguidas ahora", str(victorias)), ("Mejor racha del reto", str(mejor_v)))

    # Por días
    por_dia, derrotas_dia, mejor_dd = {}, {}, 0
    for g in mias:
        dia = day_start(g["t"])
        por_dia[dia] = por_dia.get(dia, 0) + 1
        derrotas_dia[dia] = 0 if g.get("win") else derrotas_dia.get(dia, 0) + 1
        mejor_dd = max(mejor_dd, derrotas_dia[dia])
    poner("maraton", f"{por_dia.get(hoy, 0)}/5", ("Partidas hoy", str(por_dia.get(hoy, 0))),
          ("Día con más partidas", str(max(por_dia.values(), default=0))))
    poner("tresDia", f"{derrotas_dia.get(hoy, 0)}/3", ("Derrotas seguidas hoy", str(derrotas_dia.get(hoy, 0))),
          ("Máximo en un día", str(mejor_dd)))

    def ordinal(t):
        p = madrid_parts(t)
        return date(p["y"], p["m"], p["d"]).toordinal()

    dias = {ordinal(g["t"]) for g in mias}
    o = ordinal(now)
    jugado_hoy = o in dias
    fin = o if jugado_hoy else o - 1
    n = 0
    while fin - n in dias:
        n += 1
    poner("tresDias", f"{n}/3", ("Días seguidos", str(n)), ("Hoy", "ya ha jugado" if jugado_hoy else "todavía sin jugar"))

    # Roles y campeones
    roles = {g["role"] for g in ganadas if g.get("role")}
    poner("tresRoles", f"{min(len(roles), 3)}/3", ("Ya ha ganado de", _lista(v for r, v in ROL_ES.items() if r in roles)),
          ("Le vale ganar de", _lista((v for r, v in ROL_ES.items() if r not in roles), "o")))
    vistos = sorted({str(g["champ"]) for g in antes + mias if g.get("champ")}, key=str.lower)
    poner("nuevo", "", ("Campeones ya jugados (no valen)", ", ".join(vistos) or "ninguno"))

    juntos = [g for g in mias if any(x[0] != name and x[1] == bool(g.get("win")) for x in por_partida.get(g.get("id"), []))]
    poner("duo", "", ("Partidas con el grupo en el reto", _plural(len(juntos), "jugada, sin ganar", "jugadas, sin ganar")
                      if juntos else "ninguna"))

    # División: la misma cuenta que en _tachar
    pts = sorted(((x[0], x[1]) for x in points if x[0] < now), key=lambda x: x[0])
    inicio = next((s for t, s in reversed(pts) if t <= frm), None)
    if inicio is None:
        inicio = next((s for t, s in pts if t >= frm), None)
    if inicio is None:
        poner("sube", "", ("Ahora", "sin clasificar"))
    else:
        meta = inicio // 100 + 1
        faltan = meta * 100 - pts[-1][1]
        poner("sube", f"a {faltan} LP", ("Al empezar el reto", _division(inicio // 100)), ("Hay que llegar a", _division(meta)),
              ("Le faltan", f"{faltan} LP"))

    # Mejores marcas en una partida: (clave, partidas que cuentan, valor, corto, rótulo, largo)
    def mins(g):
        return g["dur"] / 60

    def oro(g, k):
        return (g.get("gold") or {}).get(k) or 0

    def marca(k, gs, valor, corto, rotulo, largo=None, menor=False):
        vs = [valor(g) for g in gs]
        if not vs:
            return
        v = min(vs) if menor else max(vs)
        poner(k, corto(v), (rotulo, (largo or corto)(v)))

    marca("diezKills", mias, lambda g: g.get("k", 0), lambda v: f"{v}/10", "Máximo en una partida", lambda v: _plural(v, "kill", "kills"))
    marca("quince", mias, lambda g: g.get("k", 0), lambda v: f"{v}/15", "Máximo en una partida", lambda v: _plural(v, "kill", "kills"))
    marca("asist25", mias, lambda g: g.get("a", 0), lambda v: f"{v}/25", "Máximo en una partida",
          lambda v: _plural(v, "asistencia", "asistencias"))
    marca("ka30", mias, lambda g: g.get("k", 0) + g.get("a", 0), lambda v: f"{v}/30", "Máximo en una partida",
          lambda v: f"{v} entre kills y asistencias")
    marca("feed", perdidas, lambda g: g.get("d", 0), lambda v: f"{v}/10", "Máximo en una derrota",
          lambda v: _plural(v, "muerte", "muertes"))
    marca("sinMorir", ganadas, lambda g: g.get("d", 0), lambda v: _plural(v, "muerte", "muertes"), "Victoria con menos muertes", menor=True)
    marca("perfecta", [g for g in ganadas if g.get("d", 0) == 0], lambda g: g.get("k", 0), lambda v: f"{v}/10",
          "Mejor victoria sin morir", lambda v: _plural(v, "kill", "kills"))
    marca("larga", ganadas, mins, lambda v: f"{int(v)}/40", "Victoria más larga", lambda v: f"{_reloj(v * 60)} min")
    marca("rapida", ganadas, mins, lambda v: f"{_reloj(v * 60)}", "Victoria más rápida", lambda v: f"{_reloj(v * 60)} min", menor=True)
    marca("ffTemprano", [g for g in perdidas if g.get("ff")], mins, lambda v: f"{_reloj(v * 60)}", "Rendición más temprana",
          lambda v: f"{_reloj(v * 60)} min", menor=True)
    marca("kp", ganadas, lambda g: g.get("kp") or 0, lambda v: f"{v}/70 %", "Máximo en una victoria", lambda v: f"{v} % de las kills")
    marca("mochila", [g for g in ganadas if g.get("teamDmg")], lambda g: (g.get("dmg") or 0) / g["teamDmg"] * 100,
          lambda v: f"{int(v)}/30 %", "Máximo en una victoria", lambda v: f"{_dec(v)} % del daño")
    marca("cs8", ganadas, lambda g: (g.get("cs") or 0) / mins(g), lambda v: f"{_dec(v)}/8", "Máximo en una victoria",
          lambda v: f"{_dec(v)} CS/min")
    marca("vision", mias, lambda g: (g.get("vis") or 0) / mins(g), lambda v: f"{_dec(v)}/2", "Máximo en una partida",
          lambda v: f"{_dec(v, 2)} de visión/min")
    marca("remontada", ganadas, lambda g: max(0, -oro(g, "maxDef")), lambda v: f"{_dec(v / 1000)}k/5k", "Mayor desventaja remontada",
          lambda v: f"{_dec(v / 1000)}k de oro")
    marca("tirada", perdidas, lambda g: max(0, oro(g, "maxLead")), lambda v: f"{_dec(v / 1000)}k/5k", "Mayor ventaja perdida",
          lambda v: f"{_dec(v / 1000)}k de oro")
    return out


def _partida(g):
    if not g:
        return None
    return {"id": g.get("id"), "champ": g.get("champ"), "k": g.get("k", 0), "d": g.get("d", 0), "a": g.get("a", 0),
            "win": bool(g.get("win"))}


def compute(d, ctx, now, frm, to, parts, base_of):
    """Salida de compute_challenges para un reto de bingo. `base_of(p)` da los campos comunes (start, end, games…)."""
    cutoff = min(now, to)
    started = now >= frm
    por_partida = {}
    for p in ctx["players"]:
        for g in p["games"]:
            if frm <= g["t"] < cutoff:
                por_partida.setdefault(g.get("id"), []).append((p["name"], bool(g.get("win"))))
    standings = []
    for p in parts:
        keys = carton(d["id"], p["name"], frm, to)
        hechas = _tachar(p["name"], p["games"], frm, cutoff, p["points"], por_partida) if started else {}
        prog = _progreso(p["name"], p["games"], frm, now, p["points"], por_partida) if started and now < to else {}
        cells = []
        for k in keys:
            if k is None:
                cells.append({"k": None, "lvl": "libre", "ico": "🎄", "txt": "Libre", "desc": "Casilla libre", "t": frm})
                continue
            lvl, ico, txt, desc = CASILLAS[k]
            h = hechas.get(k)
            cell = {"k": k, "lvl": lvl, "ico": ico, "txt": txt, "desc": desc,
                    "t": h[0] if h else None, "g": _partida(h[1]) if h else None}
            if not h and k in prog:
                cell["p"] = prog[k]
            cells.append(cell)
        tiempos = [c["t"] for c in cells]
        lineas = [max(tiempos[i] for i in ln) for ln in LINEAS if all(tiempos[i] is not None for i in ln)]
        n = sum(1 for c in cells if c["k"] and c["t"] is not None)
        bingo_at = max(tiempos) if all(x is not None for x in tiempos) else None
        ultima = max((c["t"] for c in cells if c["k"] and c["t"] is not None), default=None)
        label = "¡BINGO!" if bingo_at else (f"Línea · {n}/24" if lineas else f"{n}/24")
        standings.append({**base_of(p), "value": n, "label": label, "cells": cells, "lines": len(lineas),
                          "lineAt": min(lineas) if lineas else None, "bingoAt": bingo_at, "lastAt": ultima})
    inf = float("inf")
    standings.sort(key=lambda s: (s["bingoAt"] or inf, -s["value"], s["lastAt"] or inf, s["lineAt"] or inf))
    pos = 0
    for s in standings:
        if s["bingoAt"]:
            pos += 1
            s["label"] = f"¡BINGO! · {pos}.º"
    winners = None
    if now >= to and standings:
        winners = [standings[0]["name"]] if standings[0]["value"] > 0 else []
    primera = min((s for s in standings if s["lineAt"]), key=lambda s: s["lineAt"], default=None)
    return {"standings": standings, "winners": winners, "firstLine": primera["name"] if primera else None}


# ------------------------------------------------------------------ avisos
def avisos(store, challenges, now):
    """Hitos nuevos de los bingos en juego (o recién terminados): casillas tachadas, líneas y bingos."""
    bingos = [c for c in challenges if c["type"] == "bingo" and c["from"] <= now]
    if not bingos:
        return []
    estado = store.get_state(K_AVISOS) or {}
    out = []
    for c in bingos:
        ya = estado.setdefault(c["id"], {})
        for s in c["standings"]:
            a = ya.setdefault(s["name"], {"k": [], "linea": False, "bingo": False})
            nuevas = [x for x in s["cells"] if x["k"] and x["t"] is not None and x["k"] not in a["k"]]
            base = {"type": "bingo", "t": now, "name": s["name"], "key": c["id"], "title": c["title"]}
            if s["bingoAt"] and not a["bingo"]:
                pos = s["label"].split("·")[-1].strip()
                txt = (f"🎉 ¡BINGO de {s['name']}! Gana «{c['title']}»" if pos == "1.º"
                       else f"🎉 {s['name']} canta BINGO ({pos}) en «{c['title']}»")
                out.append({**base, "id": f"bingo:{c['id']}:{s['name']}:bingo", "text": txt,
                            "desc": "Cartón completo: las 24 casillas tachadas."})
                a["bingo"] = True
            elif s["lineAt"] and not a["linea"]:
                primero = c.get("firstLine") == s["name"]
                out.append({**base, "id": f"bingo:{c['id']}:{s['name']}:linea",
                            "text": f"📢 {s['name']} canta LÍNEA{' (¡la primera!)' if primero else ''} en «{c['title']}»",
                            "desc": f"Lleva {s['value']} de 24 casillas."})
            if s["lineAt"]:
                a["linea"] = True
            if nuevas and not (s["bingoAt"] and len(nuevas) == 1):
                nombres = ", ".join(f"{x['ico']} {x['txt']}" for x in nuevas[:6]) + ("…" if len(nuevas) > 6 else "")
                verg = sum(1 for x in nuevas if x["lvl"] == "v")
                out.append({**base, "id": f"bingo:{c['id']}:{s['name']}:{'+'.join(sorted(x['k'] for x in nuevas))}",
                            "text": f"🎄 {s['name']} tacha {len(nuevas)} casilla{'s' if len(nuevas) > 1 else ''} del bingo: {nombres}",
                            "desc": f"Lleva {s['value']} de 24{' · incluye casilla de la vergüenza 🙈' if verg else ''}."})
            a["k"] = sorted(set(a["k"]) | {x["k"] for x in nuevas})
    store.set_state(K_AVISOS, estado)
    # primero las casillas, luego líneas y bingos (en el registro lo último queda arriba)
    out.sort(key=lambda e: (0 if e["text"].startswith("🎄") else 1))
    return out
