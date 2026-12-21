"""Prepara los datos de un día del bingo para el vídeo.
Uso: python datos.py <data.json descargado de la web> <día> <salida.json>"""
import datetime as dt
import json
import sys

MADRID = dt.timezone(dt.timedelta(hours=1))  # diciembre: siempre horario de invierno
data = json.load(open(sys.argv[1], encoding="utf-8"))
dia = int(sys.argv[2])
reto = next(c for c in data["challenges"] if c["type"] == "bingo")
ini = dt.datetime(2026, 12, dia, tzinfo=MADRID)
a, b = ini.timestamp() * 1000, (ini + dt.timedelta(days=1)).timestamp() * 1000
iconos = {p["name"]: p["accounts"][p["bestAccount"]]["profileIconId"] for p in data["players"]}

jugadores, sucesos = [], []
for s in reto["standings"]:
    celdas = []
    for i, c in enumerate(s["cells"]):
        t = c["t"]
        libre = c["k"] is None
        celdas.append({"ico": c["ico"], "txt": c["txt"], "lvl": c["lvl"], "antes": libre or bool(t and t < a)})
        if not libre and t and a <= t < b:
            hora = dt.datetime.fromtimestamp(t / 1000, MADRID).strftime("%H:%M")
            sucesos.append({"t": t, "hora": hora, "quien": s["name"], "celda": i, "txt": c["txt"], "g": c.get("g")})
    previas = [c["t"] for c in s["cells"] if c["k"] and c["t"] and c["t"] < a]
    jugadores.append({"n": s["name"], "icono": iconos[s["name"]], "celdas": celdas,
                      "antes": len(previas), "ultima": max(previas, default=0)})
sucesos.sort(key=lambda e: e["t"])
json.dump({"dia": dia, "dd": data["ddragonVersion"], "jugadores": jugadores, "sucesos": sucesos},
          open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for e in sucesos:
    print(e["hora"], e["quien"], e["celda"], e["txt"])
