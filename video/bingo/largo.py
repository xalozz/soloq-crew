"""Datos del capítulo de un jugador para el vídeo largo. Uso: python largo.py <data.json> <jugador> <salida.json>"""
import datetime as dt
import json
import sys

MADRID = dt.timezone(dt.timedelta(hours=1))
data = json.load(open(sys.argv[1], encoding="utf-8"))
reto = next(c for c in data["challenges"] if c["type"] == "bingo")
yo = next(s for s in reto["standings"] if s["name"] == sys.argv[2])
hechas = sorted((c for c in yo["cells"] if c["k"] and c["t"]), key=lambda c: c["t"])
grupos = {}
for c in hechas:
    grupos.setdefault(c["t"], []).append(c)
partidas = []
for t, cs in grupos.items():
    g = next((c["g"] for c in cs if c.get("g")), None)
    d = dt.datetime.fromtimestamp(t / 1000, MADRID)
    otros = [s["name"] for s in reto["standings"] if s is not yo and g and any((c.get("g") or {}).get("id") == g["id"] for c in s["cells"])]
    partidas.append({"t": t, "dia": d.day, "hora": d.strftime("%H:%M"), "claves": [c["k"] for c in cs], "g": g, "tambien": otros,
                     "marcador": {s["name"]: sum(1 for c in s["cells"] if c["k"] and c["t"] and c["t"] <= t) for s in reto["standings"] if s["games"]}})
fin = hechas[-1]["t"]
cuenta = max((a for p in data["players"] if p["name"] == yo["name"] for a in p["accounts"]), key=lambda a: len(a.get("seq") or []))
ini = dt.datetime(2026, 12, 5, tzinfo=MADRID).timestamp() * 1000
juego = [x for x in cuenta["seq"] if ini <= x[0] <= fin + 1000]
json.dump({"n": yo["name"], "celdas": [{k: c.get(k) for k in ("k", "ico", "txt")} for c in yo["cells"]], "partidas": partidas,
           "jugadas": len(juego), "ganadas": sum(1 for x in juego if x[1])}, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(juego), sum(1 for x in juego if x[1]))
for p in partidas:
    print(p["dia"], p["hora"], p["claves"], p["g"] and (p["g"]["champ"], p["g"]["win"]), p["tambien"], p["marcador"])
