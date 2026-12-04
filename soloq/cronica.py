"""La crónica de periódico de cada reto terminado («The SoloQ Times»), escrita a partir de lo congelado en el
palmarés (soloq/palmares.py). Se genera al servir data.json, así que mejorar estos textos cambia también las crónicas
antiguas. Las frases se eligen de forma fija por reto: la misma crónica cada vez que se abre.

Papeles que reparte: ganador, segundo, farolillo rojo (el último), fantasmas (no juegan), currante (el que más juega
sin ganar), la peor partida, el mejor y el peor día. Con eso salen el titular, el cuerpo, el despiece del farolillo,
las cifras, las notas del redactor, los breves, los anuncios por palabras y el tiempo.
"""

import hashlib

from .tiempo import madrid_parts

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre",
         "diciembre"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
NUMS = ["ninguno", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce"]


# ------------------------------------------------------------------ utilidades
def _pick(seed, key, opts):
    h = int(hashlib.sha1(f"{seed}|{key}".encode()).hexdigest(), 16)
    return opts[h % len(opts)]


def _s(n):
    n = round(n)
    return f"+{n}" if n > 0 else str(n)


def _miles(n):
    return f"{round(n):,}".replace(",", ".")


def _dec(x, nd=1):
    return f"{x:.{nd}f}".replace(".", ",")


def _num(n):
    return NUMS[n] if 0 <= n < len(NUMS) else str(n)


def _fecha(t, dia_semana=True):
    p = madrid_parts(t)
    base = f"{p['d']} de {MESES[p['m'] - 1]} de {p['y']}"
    return f"{DIAS[p['wd']]}, {base}" if dia_semana else base


def _dia(t):
    p = madrid_parts(t)
    return f"el {DIAS[p['wd']].lower()} {p['d']}"


def _y(names):
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " y " + names[-1]


def _tier(label):
    """«Oro I · 30 LP» → «Oro I»."""
    return (label or "").split(" · ")[0]


def _lp(s):
    if s.get("start") is None or s.get("end") is None:
        return None
    return s["end"] - s["start"]


def _ficha(s):
    return s.get("ficha") or {}


def _kda(p):
    return f"{p['k']}/{p['d']}/{p['a']}"


def _ratio(g):
    return (g["k"] + g["a"]) / max(1, g["d"])


# ------------------------------------------------------------------ papeles
def _papeles(p):
    st = p["standings"]
    win = [s for s in st if s["name"] in (p.get("winners") or [])]
    jugaron = [s for s in st if _ficha(s).get("games")]
    otros = [s for s in st if s not in win]
    r = {"win": win, "st": st, "jugaron": jugaron}
    r["segundo"] = otros[0] if otros else None
    r["farolillo"] = st[-1] if len(st) > 1 and st[-1] not in win else None
    r["fantasmas"] = [s for s in st if not _ficha(s).get("games") and s not in win]
    mas = max(jugaron, key=lambda s: _ficha(s)["games"], default=None)
    r["currante"] = mas if mas and mas not in win else None
    peores = [(s, _ficha(s)["peor"]) for s in jugaron if _ficha(s).get("peor")]
    r["peor"] = min(peores, key=lambda x: (_ratio(x[1]), -x[1]["d"]), default=None)
    dias = [(s, _ficha(s)["mejorDia"]) for s in jugaron if _ficha(s).get("mejorDia")]
    r["mejorDia"] = max(dias, key=lambda x: x[1]["lp"], default=None)
    dias = [(s, _ficha(s)["peorDia"]) for s in jugaron if _ficha(s).get("peorDia")]
    r["peorDia"] = min(dias, key=lambda x: x[1]["lp"], default=None)
    return r


# ------------------------------------------------------------------ piezas
def _titular(p, r, seed):
    t = p["title"].upper()
    win = r["win"]
    if not win:
        return _pick(seed, "tit0", [f"DESIERTO: NADIE GANA «{t}»", "NI UNO SOLO: EL RETO SE QUEDA SIN DUEÑO",
                                    "BANCARROTA GENERAL EN LA GRIETA"])
    w = _y(s["name"] for s in win).upper()
    if p["type"] == "bingo":
        if win[0].get("bingoAt"):
            return _pick(seed, "titBi", [f"¡BINGO! {w} CANTA PRIMERO", f"{w} COMPLETA EL CARTÓN", f"{w}, REY DEL BINGO"])
        return _pick(seed, "titBn", [f"NADIE CANTA BINGO: {w} GANA A LOS PUNTOS", f"{w} GANA EL BINGO SIN BINGO"])
    if len(win) > 1:
        return _pick(seed, "titE", [f"EMPATE HISTÓRICO: {w} SE REPARTEN LA GLORIA", f"{w}, CAMPEONES A MEDIAS"])
    seg = r["segundo"]
    margen = (win[0].get("value") or 0) - ((seg or {}).get("value") or 0)
    positivos = sum(1 for s in r["st"] if (s.get("value") or 0) > 0)
    if p["type"] == "race" and positivos == 1:
        return _pick(seed, "tit1", [f"{w}, ÚNICO SUPERVIVIENTE", f"{w} GANA Y EL RESTO SE HUNDE", f"SOLO {w} SALE A FLOTE"])
    if p["type"] == "race" and margen >= 100:
        return _pick(seed, "titA", [f"¡{w} ARRASA!", f"PASEO MILITAR DE {w}", f"{w} NO DEJA NI LAS MIGAS",
                                    f"{w} SE COME EL RETO"])
    if p["type"] == "race" and margen < 30:
        return _pick(seed, "titB", [f"FOTO FINISH: {w} GANA POR LA MÍNIMA", f"{w} GANA POR UN PELO",
                                    f"AGÓNICO TRIUNFO DE {w}"])
    return _pick(seed, "titC", [f"{w} SE LLEVA «{t}»", f"{w}, CAMPEÓN", f"VICTORIA DE {w}"])


def _subtitulo(p, r):
    st = r["st"]
    partes = []
    if r["win"] and p["type"] == "race":
        w = r["win"][0]
        partes.append(f"{_s(w['value'])} LP en {_ficha(w).get('games', 0)} partidas")
    elif r["win"] and p["type"] == "bingo":
        w = r["win"][0]
        partes.append(f"cartón completo el {_fecha(w['bingoAt'], dia_semana=False).rsplit(' de ', 1)[0]}" if w.get("bingoAt")
                      else f"{w['value']} de 24 casillas")
    elif r["win"]:
        partes.append(r["win"][0]["label"])
    neg = sum(1 for s in st if (_lp(s) or 0) < 0)
    if neg >= 2:
        partes.append(f"{_num(neg)} de {_num(len(st))} terminan en números rojos")
    total = sum(_ficha(s).get("games", 0) for s in st)
    if total:
        partes.append(f"{_miles(total)} partidas entre todos")
    if not partes:
        return ""
    txt = "; ".join(partes) + "."
    return txt[0].upper() + txt[1:]


def _entradilla(p, r, seed):
    if not r["win"]:
        return (f"Se acabó «{p['title']}» y no hay nadie a quien entregar el trofeo: nadie terminó en positivo. "
                "La organización estudia fundirlo para pagar la factura de la luz de los participantes.")
    w = r["win"][0]
    f = _ficha(w)
    lp = _lp(w)
    cuando = _fecha(p["to"] - 1, dia_semana=False)
    if p["type"] == "race":
        sube = (f", que le llevan de {_tier(w['startLabel'])} a {_tier(w['endLabel'])}"
                if _tier(w["startLabel"]) != _tier(w["endLabel"]) else "")
        return _pick(seed, "ent", [
            f"{w['name']} es el campeón de «{p['title']}». Lo certificó el {cuando} con {_s(lp)} LP "
            f"({f.get('wins', 0)} victorias en {f.get('games', 0)} partidas){sube}, mientras sus rivales se dedicaban a "
            "otras disciplinas, principalmente perder.",
            f"Cerrado el plazo el {cuando}, el jurado de esta casa no tiene dudas: {w['name']} gana «{p['title']}» con "
            f"{_s(lp)} LP ({f.get('wins', 0)}-{f.get('losses', 0)}){sube}. El resto del grupo asistió al espectáculo desde "
            "la fuente.",
        ])
    return (f"{w['name']} gana «{p['title']}» ({w['label']}). Lo hizo con {f.get('games', 0)} partidas "
            f"({f.get('wins', 0)}-{f.get('losses', 0)}) y un saldo de {_s(lp or 0)} LP.")


def _cuerpo(p, r, seed):
    out = []
    if r["win"]:
        f = _ficha(r["win"][0])
        top = (f.get("top") or [None])[0]
        frases = []
        if top:
            frases.append(f"Su arma fue {top['champ']}: {top['wins']} victorias en {top['games']} partidas.")
        if f.get("mejorDia") and f["mejorDia"]["lp"] > 0:
            frases.append(f"Su mejor día, {_dia(f['mejorDia']['d'])}: {_s(f['mejorDia']['lp'])} LP de una tacada.")
        if f.get("rachaW", 0) >= 4:
            frases.append(f"Llegó a encadenar {f['rachaW']} victorias seguidas.")
        if frases:
            out.append(" ".join(frases) + " " + _pick(seed, "winC", [
                "Fuentes de su entorno aseguran que ni siquiera tuvo que dodgear.",
                "Preguntado por el secreto, se limitó a contestar «mutear a todos».",
                "Sus junglas, según ha podido saber esta redacción, todavía no se lo creen.",
            ]))
    if p["type"] == "bingo":
        out += _bingo(p, r, seed)
    seg = r["segundo"]
    if seg and (seg.get("value") or 0) > 0 and p["type"] == "race":
        out.append(f"La plata es para {seg['name']} ({_s(seg['value'])} LP en {_ficha(seg).get('games', 0)} partidas), "
                   + _pick(seed, "seg", ["digno, serio, y olvidado por completo en cuanto acabe esta frase.",
                                         "que ya ha pedido revisar el VAR.",
                                         "primer perdedor según la definición clásica."]))
    cur = r["currante"]
    if cur:
        fc = _ficha(cur)
        lp = _lp(cur) or 0
        if lp < 0:
            out.append(f"Mención aparte merece {cur['name']}, el que más jugó: {fc['games']} partidas, {round(fc['horas'])} "
                       f"horas de su vida y un saldo de {_s(lp)} LP, a razón de {_dec(lp / fc['games'])} LP por partida. "
                       + _pick(seed, "cur", ["Un estajanovista del descenso.", "La constancia, por sí sola, no da LP.",
                                             "Si hubiese dormido, habría quedado mejor."]))
        else:
            out.append(f"El más trabajador fue {cur['name']}: {fc['games']} partidas y {round(fc['horas'])} horas para "
                       f"{_s(lp)} LP.")
    for g in r["fantasmas"]:
        lp = _lp(g)
        if lp and lp < 0:
            out.append(f"Capítulo aparte para {g['name']}, que no jugó ni una partida y aun así perdió {abs(lp)} LP. "
                       + _pick(seed, "fan" + g["name"], [
                           "El decay, ese rival que nunca falla.",
                           "Ha conseguido perder sin presentarse, algo que la ciencia aún no sabe explicar.",
                           "Riot le cobró el alquiler de la división."]))
        else:
            out.append(f"{g['name']} no se presentó. Se le espera para el próximo reto, o eso dice su madre.")
    pd = r["peorDia"]
    if pd and pd[1]["lp"] <= -40:
        out.append(f"El peor día del reto lo firmó {pd[0]['name']} {_dia(pd[1]['d'])}: {_s(pd[1]['lp'])} LP en una sola "
                   "jornada. " + _pick(seed, "pd", ["Se recomienda no preguntarle qué tal le fue.",
                                                    "Testigos hablan de un teclado volando por la ventana.",
                                                    "Ese día se inventó el «última y me voy» diez veces seguidas."]))
    pe = r["peor"]
    if pe:
        s, g = pe
        out.append(f"Y la partida del reto, en el mal sentido, es de {s['name']}: {_kda(g)} con {g['champ']} en "
                   f"{g['min']} minutos{' (y la perdió)' if not g['win'] else ' (y la ganó, que es casi peor)'}.")
    return out


def _bingo(p, r, seed):
    st = r["st"]
    out = []
    cantaron = [s for s in st if s.get("bingoAt")]
    if len(cantaron) > 1:
        out.append("Detrás cantaron bingo " + _y(f"{s['name']} ({s['label'].split('·')[-1].strip()})" for s in cantaron[1:])
                   + ". " + _pick(seed, "biS", ["Tarde, pero cantaron.", "El premio de consolación es el orgullo, que no es poco."]))
    if p.get("firstLine"):
        s = next((x for x in st if x["name"] == p["firstLine"]), None)
        if s and s.get("lineAt"):
            out.append(f"La primera línea fue de {s['name']}, {_dia(s['lineAt'])}. "
                       + _pick(seed, "biL", ["Lo gritó tan fuerte que se oyó en Discord.", "Se le vio venir desde la fase de líneas."]))
    dificiles = [(s, c) for s in st for c in s.get("cells") or [] if c.get("lvl") == "d" and c.get("t")]
    if dificiles:
        s, c = min(dificiles, key=lambda x: x[1]["t"])
        out.append(f"La casilla más cara del cartón cayó pronto: {c['txt'].lower()} de {s['name']} {_dia(c['t'])}.")
    verg = [(s, sum(1 for c in s.get("cells") or [] if c.get("lvl") == "v" and c.get("t"))) for s in st]
    verg = [v for v in verg if v[1]]
    if verg:
        s, n = max(verg, key=lambda v: v[1])
        out.append(f"En el capítulo de la vergüenza, {s['name']} tachó {_num(n)} casilla{'s' if n > 1 else ''} de las que "
                   "no se enseñan a la familia. " + _pick(seed, "biV", ["Cuentan igual, pero escuecen más.",
                                                                       "Sumar es sumar, aunque sea así."]))
    vacios = [s for s in st if not s.get("value")]
    if vacios:
        out.append(f"{_y(s['name'] for s in vacios)} no tachó ni una casilla. Se le recuerda que el bingo se juega jugando.")
    return out


def _despiece(p, r, seed):
    f_ = r["farolillo"]
    if not f_:
        return None
    f = _ficha(f_)
    lp = _lp(f_)
    if not f.get("games"):
        texto = (f"{f_['name']} cierra la tabla sin haber jugado. No ha perdido ni una partida, lo cual es técnicamente "
                 "su mejor resultado en años.")
    else:
        datos = f"{_s(lp or 0)} LP, {f['wins']} victorias y {f['losses']} derrotas ({f['wr']:.0f} %)"
        top = (f.get("top") or [None])[0]
        champ = (f" Su campeón más usado, {top['champ']} ({top['wins']}-{top['games'] - top['wins']}), ha pedido el traspaso."
                 if top else "")
        baja = (f" Empezó en {_tier(f_['startLabel'])} y termina en {_tier(f_['endLabel'])}."
                if _tier(f_["startLabel"]) != _tier(f_["endLabel"]) else "")
        texto = (f"{f_['name']} se lleva el farolillo rojo con {datos}.{baja}{champ} "
                 + _pick(seed, "far", [
                     "Desde esta redacción le deseamos una pronta recuperación del elo y, sobre todo, de la dignidad.",
                     "Su entorno pide respeto y, en la medida de lo posible, que deje de jugar ranked.",
                     "Se baraja la posibilidad de que estuviese jugando con el monitor apagado.",
                     "La comunidad científica estudia su caso como ejemplo de caída libre sin rozamiento."]))
    return {"titulo": "Farolillo rojo", "name": f_["name"], "texto": texto,
            "pie": _pick(seed, "pie", [f"{f_['name']}, en una imagen de archivo, minutos antes de pulsar «Buscar partida».",
                                       f"{f_['name']} explica a la prensa que «ha sido culpa del jungla».",
                                       f"{f_['name']}, a la salida del Nexo."])}


def _cifras(p, r):
    st = r["st"]
    total = sum(_ficha(s).get("games", 0) for s in st)
    if not total:
        return []
    horas = sum(_ficha(s).get("horas", 0) for s in st)
    neto = sum(_lp(s) or 0 for s in st)
    wins = sum(_ficha(s).get("wins", 0) for s in st)
    out = [{"n": _miles(total), "t": "partidas entre todos"},
           {"n": f"{_miles(horas)} h", "t": f"de Grieta (unos {_dec(horas / 24)} días sin parar)"},
           {"n": f"{_s(neto)} LP", "t": "saldo conjunto del grupo"},
           {"n": f"{wins * 100 / total:.0f} %", "t": "de victorias del grupo"},
           {"n": _miles(sum(_ficha(s).get("d", 0) for s in st)), "t": "muertes, a repartir"}]
    pentas = sum(_ficha(s).get("pentas", 0) for s in st)
    if pentas:
        out.append({"n": str(pentas), "t": "pentakill" + ("s" if pentas > 1 else "")})
    ff = sum(_ficha(s).get("rendiciones", 0) for s in st)
    if ff:
        out.append({"n": str(ff), "t": "derrotas por rendición"})
    return out


def _notas(p, r, seed):
    st = r["st"]
    vals = [s.get("value") or 0 for s in st if _ficha(s).get("games")]
    lo, hi = (min(vals), max(vals)) if vals else (0, 0)
    out = []
    for s in st:
        f = _ficha(s)
        n_ = s["name"]
        if not f.get("games"):
            out.append({"name": n_, "nota": "NP", "texto": _pick(seed, "np" + n_, [
                "No presentado. Ni a la revisión.", "Visto por última vez en el menú principal.",
                "Ausente con justificante del decay."])})
            continue
        if n_ in (p.get("winners") or []):
            nota = 10 if (s.get("value") or 0) - (sorted(vals)[-2] if len(vals) > 1 else 0) >= 100 else 9
        else:
            frac = 0.5 if hi == lo else ((s.get("value") or 0) - lo) / (hi - lo)
            nota = max(1, min(8, round(1 + frac * 7)))
        lp = _lp(s) or 0
        if nota >= 9:
            t = _pick(seed, "n9" + n_, ["Matrícula. Que no se le suba.", "Sobresaliente. Que pague la cena.",
                                        "Impecable. Sospechosamente impecable."])
        elif lp > 0:
            t = _pick(seed, "n6" + n_, ["Cumple. Sin alardes, pero en verde.", "Aprobado con nota. Sigue así.",
                                        "Bien. Le faltó un empujón."])
        elif f["games"] >= 100:
            t = _pick(seed, "nM" + n_, [f"{f['games']} partidas. Le sobra pasión y le falta todo lo demás.",
                                        "Pone horas como quien pone lavadoras.", "Mucho volumen, poco resultado."])
        elif nota <= 2:
            t = _pick(seed, "n1" + n_, ["Suspenso. Se recomienda ver las repeticiones, con un adulto.",
                                        "Muy deficiente. Hablaremos con sus padres.",
                                        f"{f['wr']:.0f} % de victorias. La cola de bots le espera."])
        else:
            t = _pick(seed, "n4" + n_, ["Insuficiente. Puede hacerlo mejor (y peor, ya lo ha demostrado).",
                                        "Suspenso raspado. Se le vio intención.", "Ni fu ni fa, pero en rojo."])
        out.append({"name": n_, "nota": str(nota), "texto": t})
    return out


def _breves(p, r, seed):
    out = []
    jug = r["jugaron"]
    md = r["mejorDia"]
    if md and md[1]["lp"] > 0:
        out.append({"titulo": "El día D", "texto": f"{md[0]['name']} firmó el mejor día del reto {_dia(md[1]['d'])}: "
                                                   f"{_s(md[1]['lp'])} LP. Ese día no se le podía decir nada."})
    s = max(jug, key=lambda x: _ficha(x).get("rachaL", 0), default=None)
    if s and _ficha(s).get("rachaL", 0) >= 6:
        n = _ficha(s)["rachaL"]
        out.append({"titulo": "Racha negra", "texto": f"{s['name']} encadenó {n} derrotas seguidas. Fuentes cercanas "
                                                      f"confirman que la culpa fue del equipo, las {_num(n)} veces."})
    mono = [(x, _ficha(x)["top"][0]) for x in jug if _ficha(x)["games"] >= 15 and _ficha(x).get("top")]
    mono = [m for m in mono if m[1]["games"] / _ficha(m[0])["games"] >= 0.6]
    if mono:
        s, top = max(mono, key=lambda m: m[1]["games"] / _ficha(m[0])["games"])
        out.append({"titulo": "Monógamo", "texto": f"{s['name']} jugó {top['champ']} en {top['games']} de sus "
                                                   f"{_ficha(s)['games']} partidas. Lo suyo ya no es un main, es un matrimonio."})
    s = max(jug, key=lambda x: _ficha(x).get("pentas", 0), default=None)
    if s and _ficha(s).get("pentas"):
        n = _ficha(s)["pentas"]
        out.append({"titulo": "Pentakill", "texto": f"{s['name']} hizo {n} pentakill{'s' if n > 1 else ''} durante el reto. "
                                                    "Lo enmarcará, aunque no le diera LP."})
    s = max(jug, key=lambda x: _ficha(x).get("rendiciones", 0), default=None)
    if s and _ficha(s).get("rendiciones", 0) >= 5:
        out.append({"titulo": "Bandera blanca", "texto": f"{s['name']} perdió {_ficha(s)['rendiciones']} partidas por "
                                                         "rendición. Aquí no se juzga a nadie. Bueno, un poco sí."})
    return out


def _anuncios(p, r, seed):
    out = []
    f_ = r["farolillo"]
    if f_ and (_lp(f_) or 0) < 0:
        out.append(f"SE BUSCAN los {abs(_lp(f_))} LP de {f_['name']}. Vistos por última vez en {_tier(f_['startLabel'])}. "
                   "Se gratificará.")
    cur = r["currante"]
    if cur and cur is not f_ and (_lp(cur) or 0) < 0:
        out.append(f"SE VENDE ratón con {_ficha(cur)['games']} partidas de uso. Funciona perfectamente; el problema era "
                   f"otro. Preguntar por {cur['name']}.")
    if r["fantasmas"]:
        g = r["fantasmas"][0]
        out.append(f"SE ALQUILA cuenta en {_tier(g['endLabel'])}, sin usar, a estrenar. Razón: {g['name']}.")
    out.append(_pick(seed, "anu", ["CLASES de macro a domicilio. Primera clase gratis. Sin resultados garantizados.",
                                   "PSICÓLOGO especializado en tilt. Consulta los lunes, que es cuando más hace falta.",
                                   "COMPRO wards. Pago bien. Razón: el soporte del grupo."]))
    return out


def _tiempo(p, r, seed):
    partes = []
    if r["win"]:
        partes.append(f"soleado sobre {r['win'][0]['name']}")
    if r["farolillo"]:
        partes.append(f"tormenta persistente sobre {r['farolillo']['name']}")
    if r["fantasmas"]:
        partes.append(f"niebla densa sobre {r['fantasmas'][0]['name']}")
    if not partes:
        return ""
    return ("El tiempo: " + ", ".join(partes) + ". "
            + _pick(seed, "tie", ["Se esperan rachas de derrotas en la cola nocturna.", "Probabilidad de que alguien dodgee: alta.",
                                  "Aviso amarillo por tilt a partir de las 23:00."]))


# ------------------------------------------------------------------ todo junto
def escribir(p, numero=1):
    seed = p["id"]
    r = _papeles(p)
    win = r["win"]
    return {
        "periodico": "The SoloQ Times",
        "lema": "«Todas las derrotas que merecen ser publicadas»",
        "fecha": _fecha(p["to"]),
        "numero": numero,
        "precio": "1 LP",
        "antetitulo": f"{p['title']} · Crónica final",
        "titular": _titular(p, r, seed),
        "subtitulo": _subtitulo(p, r),
        "firma": _pick(seed, "firma", ["Por nuestro enviado especial a la Grieta", "Por la redacción de deportes electrónicos",
                                       "Por un corresponsal que prefiere no dar su nombre"]),
        "foto": {"name": win[0]["name"], "pie": _pick(seed, "foto", [
            f"{win[0]['name']} posa con el trofeo, que en realidad es un poro de peluche.",
            f"{win[0]['name']}, tras conocer el resultado.",
            f"{win[0]['name']} saluda a la afición desde la base enemiga."])} if win else None,
        "entradilla": _entradilla(p, r, seed),
        "cuerpo": _cuerpo(p, r, seed),
        "despiece": _despiece(p, r, seed),
        "cifras": _cifras(p, r),
        "notas": _notas(p, r, seed),
        "breves": _breves(p, r, seed),
        "anuncios": _anuncios(p, r, seed),
        "tiempo": _tiempo(p, r, seed),
    }


def publicar(guardado):
    """Lo que se añade a data.json: el palmarés con su crónica (del más reciente al más antiguo), el campeón vigente
    (ganador del último reto terminado que tuvo ganador) y cuántos retos ha ganado cada uno."""
    lista = sorted((guardado or {}).values(), key=lambda p: p["to"])
    out = []
    titulos = {}
    for i, p in enumerate(lista):
        for w in p.get("winners") or []:
            titulos[w] = titulos.get(w, 0) + 1
        out.append({**p, "cronica": escribir(p, i + 1)})
        out[-1]["podio"] = podio(p)
    out.reverse()
    ult = next((p for p in out if p.get("winners")), None)
    campeon = {"names": ult["winners"], "id": ult["id"], "title": ult["title"], "to": ult["to"]} if ult else None
    return {"palmares": out, "campeon": campeon, "titulos": titulos, "insignias": insignias(ult)}


def podio(p):
    """Los tres primeros que puntuaron (el ganador primero): no se da medalla a quien acaba en negativo o a cero."""
    win = list(p.get("winners") or [])
    resto = [s["name"] for s in p["standings"] if s["name"] not in win and (s.get("value") or 0) > 0]
    return (win + resto)[:3]


def insignias(p):
    """Lo que lleva cada uno junto a su nombre hasta que termine el siguiente reto: 🏆 / 🥈 / 🥉 y, en el bingo,
    📢 de la primera línea."""
    if not p:
        return {}
    out = {}
    for ico, (i, n) in zip(("🏆", "🥈", "🥉"), enumerate(podio(p))):
        tit = f"Campeón de «{p['title']}»" if i == 0 else f"{i + 1}.º en «{p['title']}»"
        out.setdefault(n, []).append({"ico": ico, "tit": tit})
    if p.get("firstLine"):
        out.setdefault(p["firstLine"], []).append({"ico": "📢", "tit": f"Primera línea en «{p['title']}»"})
    return out
