"""Palmarés: el resultado de cada reto terminado, congelado el día que acaba.

Cuando un reto termina, el actualizador guarda en la tabla `estado` (clave `palmares`) su clasificación final y los
datos de cada participante durante el reto (partidas, campeón más jugado, peor partida, rachas, mejor y peor día…).
Así el histórico no cambia aunque luego se borre el reto de /admin, se quite a un jugador o se recorte el historial.
La crónica de periódico se escribe a partir de esto al servir data.json (soloq/cronica.py), de modo que los textos se
pueden mejorar sin tocar lo guardado.

No entra en data.json del actualizador (que tiene que salir igual que el de Node, ver tests/test_paridad.py): lo
añade el servidor al servirlo.
"""

from .events import score_label
from .tiempo import day_start

K_PALMARES = "palmares"
VERSION = 1


def _kda(k, d, a):
    return round((k + a) / max(1, d), 2)


def _racha(games, win):
    best = cur = 0
    for g in games:
        cur = cur + 1 if bool(g.get("win")) == win else 0
        best = max(best, cur)
    return best


def _dias(points, frm, to):
    """LP ganados o perdidos cada día del reto (cierre del día frente al cierre anterior)."""
    pts = sorted(((p[0], p[1]) for p in points if p[0] < to), key=lambda p: p[0])
    prev = None
    for t, s in pts:
        if t <= frm:
            prev = s
    if prev is None:
        first = next((p for p in pts if p[0] >= frm), None)
        prev = first[1] if first else None
    if prev is None:
        return []
    cierre = {}
    for t, s in pts:
        if t >= frm:
            cierre[day_start(t)] = s
    out = []
    for d in sorted(cierre):
        out.append({"d": d, "lp": cierre[d] - prev})
        prev = cierre[d]
    return out


def _partida(g):
    return {"champ": g.get("champ"), "k": g.get("k", 0), "d": g.get("d", 0), "a": g.get("a", 0), "win": bool(g.get("win")),
            "min": round((g.get("dur") or 0) / 60), "t": g.get("t"), "id": g.get("id")}


def ficha(m, frm, to):
    """Lo que hizo un jugador durante el reto (solo cuenta principal y SoloQ, como el reto)."""
    games = sorted((g for g in m.get("games") or [] if frm <= g["t"] < to), key=lambda g: g["t"])
    n = len(games)
    wins = sum(1 for g in games if g.get("win"))
    k = sum(g.get("k", 0) for g in games)
    d = sum(g.get("d", 0) for g in games)
    a = sum(g.get("a", 0) for g in games)
    champs = {}
    for g in games:
        c = champs.setdefault(g.get("champ") or "?", {"champ": g.get("champ") or "?", "games": 0, "wins": 0})
        c["games"] += 1
        c["wins"] += 1 if g.get("win") else 0
    top = sorted(champs.values(), key=lambda c: (-c["games"], -c["wins"]))[:3]
    jugadas = [g for g in games if (g.get("dur") or 0) >= 600]  # sin remakes
    peor = min(jugadas, key=lambda g: (_kda(g.get("k", 0), g.get("d", 0), g.get("a", 0)), -g.get("d", 0)), default=None)
    mejor = max((g for g in jugadas if g.get("win")), key=lambda g: (_kda(g.get("k", 0), g.get("d", 0), g.get("a", 0)), g.get("k", 0)),
                default=None)
    dias = _dias(m.get("points") or [], frm, to)
    jugados = {day_start(g["t"]) for g in games}
    return {
        "games": n, "wins": wins, "losses": n - wins, "wr": round(wins * 100 / n, 1) if n else None,
        "k": k, "d": d, "a": a, "kda": _kda(k, d, a) if n else None,
        "horas": round(sum((g.get("dur") or 0) for g in games) / 3600, 1),
        "dias": len(jugados),
        "top": top, "distintos": len(champs),
        "peor": _partida(peor) if peor else None, "mejor": _partida(mejor) if mejor else None,
        "rachaW": _racha(games, True), "rachaL": _racha(games, False),
        "pentas": sum(g.get("penta") or 0 for g in games), "rendiciones": sum(1 for g in games if g.get("ff") and not g.get("win")),
        "muertesMax": max((g.get("d", 0) for g in games), default=0),
        "mejorDia": max(dias, key=lambda x: x["lp"], default=None),
        "peorDia": min(dias, key=lambda x: x["lp"], default=None),
    }


def congelar(c, mains):
    """Foto final de un reto terminado (salida de compute_challenges) con la ficha de cada participante."""
    by = {m["name"]: m for m in mains}
    filas = []
    for s in c.get("standings") or []:
        m = by.get(s["name"])
        f = ficha(m, c["from"], c["to"]) if m else None
        filas.append({**s, "startLabel": score_label(s.get("start")), "endLabel": score_label(s.get("end")), "ficha": f})
    return {
        "v": VERSION, "id": c["id"], "title": c["title"], "type": c["type"], "desc": c.get("desc") or "",
        "stake": c.get("stake") or "", "from": c["from"], "to": c["to"], "target": c.get("target"),
        "perWeek": c.get("perWeek"), "winners": c.get("winners") or [], "standings": filas,
        "firstLine": c.get("firstLine"),
    }


def actualizar(store, challenges, mains, now):
    """Congela los retos que ya han terminado y aún no están en el palmarés. Devuelve los ids añadidos."""
    guardado = store.get_state(K_PALMARES) or {}
    nuevos = []
    for c in challenges:
        if now >= c["to"] and c["id"] not in guardado and c.get("winners") is not None:
            guardado[c["id"]] = congelar(c, mains)
            nuevos.append(c["id"])
    if nuevos:
        store.set_state(K_PALMARES, guardado)
    return nuevos

