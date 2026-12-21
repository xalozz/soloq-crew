"""Crónica de «The SoloQ Times» para los retos de bingo (la de los demás, en cronica.py).

El protagonismo se reparte entre quienes han jugado: cada pieza se la lleva quien le toca por datos y, a igualdad, quien
menos haya salido. Quien no ha jugado sale una sola vez, en los breves, y nunca es el farolillo rojo.
"""

import re

from .cronica import _dec, _dia, _ficha, _kda, _lp, _miles, _num, _pick, _ratio, _s, _tier, _y
from .tiempo import madrid_parts

CHAMPS = {"MonkeyKing": "Wukong", "Velkoz": "Vel'Koz", "Chogath": "Cho'Gath", "Khazix": "Kha'Zix", "Kaisa": "Kai'Sa",
          "KogMaw": "Kog'Maw", "RekSai": "Rek'Sai", "Belveth": "Bel'Veth", "KSante": "K'Sante", "DrMundo": "Dr. Mundo",
          "JarvanIV": "Jarvan IV", "Leblanc": "LeBlanc", "Nunu": "Nunu y Willump"}

# Comentario de cada casilla. {n} jugador, {c} campeón, {k} marcador.
CHISTES = {
    "feed": "{n} tachó «Perder con 10+ muertes» con un {k} de {c}. Lo que para otros es un mal día, aquí fue trabajo bien hecho.",
    "tirada": "{n} tachó «Tirar una ganada»: 5.000 de oro por delante con {c} y derrota. Lo difícil ya estaba hecho; lo imposible, también.",
    "ffTemprano": "{n} se rindió antes del 20 con {c} y encima le dieron una casilla. El crimen, a veces, compensa.",
    "tresDia": "{n} perdió tres seguidas en un día y tachó casilla. La cuarta, por si acaso, también la buscó.",
    "maraton": "{n} se metió cinco partidas en un día por una casilla. Su silla ha pedido la baja.",
    "larga": "{n} estuvo más de 40 minutos con {c} para ganar una partida. Cenó frío, pero cenó con casilla.",
    "rapida": "{n} ganó en menos de 20 minutos con {c}. El equipo contrario alega que no le dio tiempo ni a insultar.",
    "fb": "{n} hizo la primera sangre con {c}. Fue de las pocas veces que la sangre la puso otro.",
    "triple": "{n} sacó un triple con {c} y desde entonces lo cuenta como si fuera una penta.",
    "nuevo": "{n} estrenó {c} y ganó. Se recomienda no volver a tocarlo y retirarse en lo más alto.",
    "cortaRacha": "{n} ganó con {c} después de perder tres seguidas. A eso, en esta redacción, lo llamamos milagro navideño.",
    "tresRoles": "{n} ganó en tres roles distintos. En los otros dos se le sigue buscando.",
    "kp": "{n} estuvo en el 70 % de las kills con {c}. En el otro 30 % estaba en base, comprando.",
    "sinMorir": "{n} ganó sin morir con {c} ({k}). Sus rivales han pedido el control antidopaje.",
    "diezKills": "{n} pasó de las 10 kills con {c} ({k}) y no se ha callado desde entonces.",
    "asist25": "{n} repartió 25 asistencias con {c} ({k}). La Navidad era esto: dar sin recibir ni las gracias.",
    "mochila": "{n} hizo casi un tercio del daño del equipo con {c}. La espalda, bien; las rodillas, regular.",
    "remontada": "{n} remontó 5.000 de oro con {c}. Quien ya había votado el ff no quiere hacer declaraciones.",
    "cs8": "{n} pasó de 8 de CS por minuto con {c}. Los súbditos, por primera vez, tuvieron miedo.",
    "duo": "{n} ganó con otro del grupo en el equipo. La amistad resistió, que era lo complicado.",
    "vision": "{n} llenó el mapa de wards con {c}. Nadie los miró, pero ahí estaban.",
    "tresSeguidas": "{n} ganó tres seguidas y ya se veía en Challenger. Se le pasó en la siguiente.",
    "ka30": "{n} firmó un {k} con {c}: más de 30 entre kills y asistencias. Aquello era un ARAM y nadie avisó.",
    "tresDias": "{n} jugó tres días seguidos por una casilla. En su casa ya preguntaban si seguía viviendo allí.",
    "quadra": "{n} hizo un cuádruple con {c}. La quinta kill se la quitó alguien cuyo nombre se investiga.",
    "perfecta": "{n} ganó con un {k} de {c}. El recorte de esta crónica ya está en su nevera.",
    "sube": "{n} subió de división y tachó casilla. Bajar no puntuaba, y mira que se intentó en el grupo.",
    "cinco": "{n} ganó cinco seguidas. Los junglas de esas partidas han pedido que se les cite. No caben.",
    "quince": "{n} se fue a más de 15 kills con {c} ({k}). Que el equipo tenga otros cuatro jugadores es un detalle menor.",
    "festiva": "{n} ganó en plena noche festiva con {c}. La familia brindó en el salón; el Nexo también cayó.",
}
# De lo más jugoso a lo más soso, para elegir la casilla que se cuenta de cada uno
ORDEN = ["perfecta", "festiva", "quadra", "tirada", "feed", "sinMorir", "ffTemprano", "asist25", "cinco", "nuevo", "remontada",
         "quince", "ka30", "cs8", "maraton", "larga", "vision", "rapida", "tresRoles", "duo", "mochila", "cortaRacha", "sube",
         "triple", "diezKills", "tresDia", "kp", "tresSeguidas", "fb", "tresDias"]


def _champ(c):
    return CHAMPS.get(c) or re.sub(r"(?<=[a-z])(?=[A-Z])", " ", c or "?")


def _hechas(s):
    return [c for c in s.get("cells") or [] if c.get("k") and c.get("t")]


def _faltan(s):
    return [c for c in s.get("cells") or [] if c.get("k") and not c.get("t")]


def _verguenza(s):
    return sum(1 for c in _hechas(s) if c.get("lvl") == "v")


def _plural(n, uno, varios):
    return f"{_miles(n)} {uno if n == 1 else varios}"


class Redaccion:
    """Reparte las piezas: lleva la cuenta de cuántas veces sale cada uno y de las casillas ya contadas."""

    def __init__(self, p):
        self.p, self.seed = p, p["id"]
        st = p["standings"]
        self.jug = [s for s in st if _ficha(s).get("games") or s.get("value")]
        self.ausentes = [s for s in st if s not in self.jug]
        self.win = [s for s in st if s["name"] in (p.get("winners") or [])]
        self.otros = [s for s in self.jug if s not in self.win]
        self.ultimo = self.otros[-1] if self.otros else None
        self.veces, self.contadas, self.usadas = {}, set(), set()

    def sale(self, s):
        self.veces[s["name"]] = self.veces.get(s["name"], 0) + 1
        return s["name"]

    def pick(self, key, opts):
        """Como _pick, pero sin repetir frase en el mismo número."""
        libres = [o for o in opts if o not in self.usadas] or opts
        o = _pick(self.seed, key, libres)
        self.usadas.add(o)
        return o

    def menos(self, gente):
        """Primero, quien menos ha salido."""
        return sorted(gente, key=lambda s: self.veces.get(s["name"], 0))

    def chiste(self, s):
        for k in ORDEN:
            c = next((c for c in _hechas(s) if c["k"] == k), None)
            if not c or k in self.contadas:
                continue
            g, txt = c.get("g"), CHISTES[k]
            if not g and ("{c}" in txt or "{k}" in txt):
                continue
            self.contadas.add(k)
            return txt.format(n=self.sale(s), c=_champ(g["champ"]) if g else "", k=_kda(g) if g else "")
        return None


def _titular(r):
    if not r.win:
        return "SE ACABAN LAS BOLAS Y NADIE CANTA NADA"
    w = _y(s["name"] for s in r.win).upper()
    if r.win[0].get("bingoAt"):
        return r.pick("titBi", [f"¡BINGO! {w} CANTA Y LOS DEMÁS DESAFINAN", f"{w} CANTA BINGO; EL RESTO, LAS CUARENTA"])
    return r.pick("titBn", [f"NADIE CANTA BINGO, PERO {w} TARAREA MEJOR", f"{w} GANA UN BINGO SIN BINGO"])


def _subtitulo(r):
    partes = []
    if r.win:
        w = r.win[0]
        g = _ficha(w).get("games", 0)
        partes.append(f"Cartón lleno tras {_plural(g, 'partida', 'partidas')}" if w.get("bingoAt")
                      else f"{w['value']} de 24 casillas en {_plural(g, 'partida', 'partidas')}")
    neto = sum(_lp(s) or 0 for s in r.jug)
    if neto < 0:
        partes.append(f"el grupo paga la fiesta con {_miles(-neto)} LP")
    elif neto > 0:
        partes.append(f"el grupo, contra todo pronóstico, gana {_miles(neto)} LP")
    partes.append("los junglas niegan cualquier implicación")
    return "; ".join(partes) + "."


def _entradilla(r):
    if not r.win:
        return "Se acabó el bingo y no hay a quién darle la copa. La organización la usará para echar cacahuetes."
    w = r.win[0]
    f, n = _ficha(w), r.sale(w)
    g = _plural(f.get("games", 0), "partida", "partidas")
    if not w.get("bingoAt"):
        return (f"Se apagaron las luces de la sala y nadie había cantado bingo. {n} se lleva el premio a los puntos, con "
                f"{w['value']} casillas de 24 en {g}. Ganar, ganó. Cantar, lo que se dice cantar, no.")
    h = madrid_parts(w["bingoAt"])["hh"]
    hora = (" de madrugada, a una hora en la que solo hay despiertos panaderos y gente con tilt" if h < 6 else
            ", entre semana y en horario de oficina" if 9 <= h < 14 and madrid_parts(w["bingoAt"])["wd"] < 5 else "")
    ult = [c for c in _hechas(w) if c["t"] == w["bingoAt"]]
    con = ""
    if ult and ult[0].get("g"):
        c = ult[0]
        r.contadas.add(c["k"])
        con = f" La última casilla, «{c['txt']}», cayó con {_champ(c['g']['champ'])} ({_kda(c['g'])})."
    return (f"¡Silencio en la sala! {n} cantó bingo {_dia(w['bingoAt'])}{hora}.{con} Le costó {g} llenar un cartón que en el "
            "bingo del barrio se llena en diez minutos y con merienda.")


def _cuerpo(r):
    p, out = r.p, []
    pl = next((s for s in r.jug if s["name"] == p.get("firstLine") and s.get("lineAt")), None)
    if pl and pl not in r.win:
        out.append(f"Y eso que la primera línea la cantó {r.sale(pl)}, {_dia(pl['lineAt'])}. "
                   + (r.pick("biL", ["Empezó a preparar el discurso. Lo sigue teniendo preparado.",
                                     "Se vio con la copa en la mano y avisó a la familia. La familia ya se ha ido a casa."])
                      if not pl.get("bingoAt") else "El bingo le llegó después, cuando ya habían recogido las sillas."))
    elif pl:
        out.append(f"También cantó la primera línea, {_dia(pl['lineAt'])}. Lo de repartir no va con {pl['name']}.")

    cantaron = [s for s in r.otros if s.get("bingoAt")]
    if cantaron:
        out.append(f"También cantó bingo {_y(r.sale(s) for s in cantaron)}, " if len(cantaron) == 1 else
                   f"También cantaron bingo {_y(r.sale(s) for s in cantaron)}, ")
        out[-1] += "que es como llegar a la cena cuando están fregando: se agradece el esfuerzo y quedan aceitunas."

    # La factura: a cuánto le salió la casilla a quien más LP perdió
    caro = min((s for s in r.jug if s.get("value") and (_lp(s) or 0) <= -40), key=_lp, default=None)
    if caro:
        lp, v = -_lp(caro), caro["value"]
        out.append(f"La factura más alta es la de {r.sale(caro)}: {v} casillas y {lp} LP menos, a {_dec(lp / v)} LP la casilla. "
                   + r.pick("cara", ["Hay cruceros por el Mediterráneo que salen más baratos.",
                                     "Preguntamos si lo volvería a hacer. Ya estaba en cola."]))

    # Quien menos partidas necesitó por casilla, si no ha ganado
    tacano = min((s for s in r.otros if s.get("value", 0) >= 5 and s not in (caro, r.ultimo) and _ficha(s).get("games")),
                 key=lambda s: _ficha(s)["games"] / s["value"], default=None)
    if tacano:
        g = _ficha(tacano)["games"]
        out.append(f"En el otro extremo, {r.sale(tacano)} tachó {tacano['value']} casillas en {_plural(g, 'partida', 'partidas')}. "
                   + r.pick("taca", ["Con ese ritmo ganaba el bingo de calle. Pero para eso había que jugar.",
                                     "Vino, tachó y se fue a cenar. A alguien tenía que irle bien la vida."]))

    # Una casilla de cada uno, empezando por quien menos ha salido
    for s in r.menos(r.jug):
        if s in r.win and len(r.jug) > 4 and r.veces.get(s["name"], 0) > 1:
            continue
        t = r.chiste(s)
        if t:
            out.append(t)

    verg = sum(_verguenza(s) for s in r.jug)
    if verg:
        out.append(f"Las casillas de la vergüenza se tacharon {_plural(verg, 'vez', 'veces')} en total. "
                   "Nadie necesitó que le explicaran cómo se hacía.")
    peores = [(s, _ficha(s)["peor"]) for s in r.jug if _ficha(s).get("peor")]
    if peores:
        s, g = min(peores, key=lambda x: (_ratio(x[1]), -x[1]["d"]))
        out.append(f"Y el premio a la partida que nadie debería volver a ver es para el {_kda(g)} de {r.sale(s)} con "
                   f"{_champ(g['champ'])}. " + ("Fueron" if g["min"] != 1 else "Fue") + f" {g['min']} minutos. "
                   + ("Se ruega una oración por el resto del equipo." if not g["win"] else "Ganó. No preguntéis cómo."))
    return out


def _despiece(r):
    s = r.ultimo
    if not s:
        return None
    n, f, v = r.sale(s), _ficha(s), s.get("value") or 0
    txt = f"{n} cierra la tabla con {_plural(v, 'casilla', 'casillas')} de 24 en {_plural(f.get('games', 0), 'partida', 'partidas')}."
    facil = next((c for k in ("fb", "triple", "kp", "rapida", "larga", "maraton", "tresRoles", "cortaRacha")
                  for c in _faltan(s) if c["k"] == k), None)
    if facil:
        txt += f" Se dejó sin tachar hasta «{facil['txt']}», que venía de regalo con el cartón."
    top = (f.get("top") or [None])[0]
    if top:
        txt += f" {_champ(top['champ'])}, su campeón de confianza, declara que solo cumplía órdenes."
    txt += " " + r.pick("far", ["La organización le regala el rotulador, que está casi sin estrenar.",
                                "El cartón se expondrá en un museo de arte minimalista."])
    return {"titulo": "Farolillo rojo", "name": n, "texto": txt,
            "pie": r.pick("pie", [f"{n} pregunta si las casillas se pueden tachar a boli.",
                                  f"{n} explica a la prensa que «ha sido culpa del jungla»."])}


def _cifras(r):
    st = r.jug
    total = sum(_ficha(s).get("games", 0) for s in st)
    if not total:
        return []
    casillas = sum(s.get("value") or 0 for s in st)
    horas = sum(_ficha(s).get("horas", 0) for s in st)
    out = [{"n": _miles(casillas), "t": "casillas tachadas entre todos"},
           {"n": _miles(total), "t": f"partidas ({_dec(total / max(1, casillas))} por casilla)"},
           {"n": f"{_miles(horas)} h", "t": "de Grieta que nadie va a devolver"},
           {"n": f"{_s(sum(_lp(s) or 0 for s in st))} LP", "t": "saldo conjunto del grupo"},
           {"n": _miles(sum(_ficha(s).get("d", 0) for s in st)), "t": "muertes, todas culpa del jungla"}]
    ff = sum(_ficha(s).get("rendiciones", 0) for s in st)
    if ff:
        out.append({"n": str(ff), "t": "derrotas por rendición"})
    return out


def _notas(r):
    out = []
    for s in r.jug:
        n, f, v, lp = s["name"], _ficha(s), s.get("value") or 0, _lp(s) or 0
        nota = max(1, min(10, round(v * 10 / 24)))
        g = f.get("games", 0)
        falta = _faltan(s)
        if s in r.win:
            t = ["Matrícula de honor. Ya está insoportable.", "Sobresaliente. Que invite a las cenas hasta el próximo reto."]
        elif not falta:
            t = ["Cartón lleno y ni un titular. Así es la vida."]
        elif lp <= -100:
            t = [f"{lp} LP. El bingo, según se mire, era para subir.", f"{lp} LP. Ha entendido el reto al revés, pero con ganas.",
                 f"{lp} LP. Sus LP se fueron a por tabaco."]
        elif len(falta) <= 6:
            t = [f"Se quedó a {len(falta)}. Le perseguirá «{falta[0]['txt']}» en sueños."]
        elif g and g / max(1, v) <= 2.2 and s is not r.ultimo:
            t = [f"{_plural(g, 'partida', 'partidas')}. Cabeza tiene; ganas, menos."]
        elif s is r.ultimo:
            t = [f"{len(falta)} casillas en blanco. Le ha quedado muy limpio."]
        elif lp > 0:
            t = [f"{_s(lp)} LP y {v} casillas. Ni tan mal para lo que hay en este grupo."]
        else:
            t = [f"{v} casillas en {g} partidas. El esfuerzo se nota; el resultado, menos.",
                 "Tachó a medias y perdió entero."]
        out.append({"name": n, "nota": str(nota), "texto": r.pick("n" + n, t)})
    return out


def _breves(r):
    out = []
    def cand(clave, minimo):
        c = [s for s in r.jug if _ficha(s).get(clave, 0) >= minimo]
        return max(c, key=lambda s: _ficha(s)[clave], default=None)
    dias = [s for s in r.jug if (_ficha(s).get("mejorDia") or {}).get("lp", 0) > 0]
    if dias:
        s = max(dias, key=lambda s: _ficha(s)["mejorDia"]["lp"])
        d = _ficha(s)["mejorDia"]
        out.append({"titulo": "El día D", "texto": f"{r.sale(s)} ganó {d['lp']} LP {_dia(d['d'])}. Esa noche cenó con "
                                                   "las gafas de sol puestas."})
    s = cand("rachaL", 5)
    if s:
        n = _ficha(s)["rachaL"]
        out.append({"titulo": "Racha negra", "texto": f"{r.sale(s)} perdió {_num(n)} seguidas. El jungla era distinto en "
                                                      f"las {_num(n)}. La culpa, según consta, la misma."})
    mono = [(s, _ficha(s)["top"][0]) for s in r.jug if _ficha(s).get("games", 0) >= 15 and _ficha(s).get("top")]
    mono = [m for m in mono if m[1]["games"] / _ficha(m[0])["games"] >= 0.6]
    if mono:
        s, top = max(mono, key=lambda m: m[1]["games"] / _ficha(m[0])["games"])
        c = _champ(top["champ"])
        out.append({"titulo": "Monógamo", "texto": f"{r.sale(s)} jugó {c} en {top['games']} de sus {_ficha(s)['games']} "
                                                   f"partidas. {c} ha pedido espacio."})
    # La casilla que más cartones dejaron en blanco
    n = {}
    for s in r.jug:
        for c in _faltan(s):
            n.setdefault(c["txt"], []).append(s)
    hueso = max(n.items(), key=lambda x: len(x[1]), default=None)
    if hueso and len(hueso[1]) >= 3:
        out.append({"titulo": "Casilla maldita", "texto": f"«{hueso[0]}» se quedó en blanco en {_num(len(hueso[1]))} cartones. "
                                                          "Se estudia ponerla en el próximo solo por hacer daño."})
    s = cand("rendiciones", 3)
    if s:
        out.append({"titulo": "Bandera blanca", "texto": f"{r.sale(s)} perdió {_ficha(s)['rendiciones']} partidas por "
                                                         "rendición. El botón ya tiene la forma de su dedo."})
    if r.ausentes:
        out.append({"titulo": "Ausencias", "texto": f"{_y(s['name'] for s in r.ausentes)} no "
                                                    f"{'ha' if len(r.ausentes) == 1 else 'han'} jugado este reto."})
    return out


def _anuncios(r):
    out = []
    pierde = min((s for s in r.jug if (_lp(s) or 0) < 0), key=_lp, default=None)
    if pierde:
        a, b = _tier(pierde.get("startLabel")), _tier(pierde.get("endLabel"))
        out.append(f"PERDIDOS {-_lp(pierde)} LP " + (f"entre {a} y {b}" if a != b else f"en {a}")
                   + f". Tienen valor sentimental. Razón: {r.sale(pierde)}.")
    casi = [s for s in r.otros if 0 < len(_faltan(s)) <= 9 and s is not pierde]
    if casi:
        s = r.menos(casi)[0]
        out.append(f"VENDO cartón de bingo seminuevo. {_plural(len(_faltan(s)), 'casilla', 'casillas')} sin estrenar. "
                   f"Razón: {r.sale(s)}.")
    resto = [s for s in r.otros if s is not pierde and s not in casi and _ficha(s).get("top")]
    if resto:
        s = r.menos(resto)[0]
        out.append(f"CEDO {_champ(_ficha(s)['top'][0]['champ'])} por no poder atenderlo. Come poco y tiltea mucho. "
                   f"Razón: {r.sale(s)}.")
    out.append("BUSCO jungla para echarle la culpa. Imprescindible experiencia. Razón: todo el grupo.")
    return out


def _tiempo(r):
    partes = []
    if r.win:
        partes.append(f"sol y bajo cero de humildad sobre {r.win[0]['name']}")
    pierde = min((s for s in r.otros if (_lp(s) or 0) <= -40), key=_lp, default=None)
    if pierde:
        partes.append(f"desplome de LP sobre {pierde['name']}")
    if r.ultimo and r.ultimo is not pierde:
        partes.append(f"cartones despejados sobre {r.ultimo['name']}")
    return "El tiempo: " + ", ".join(partes) + ". Aviso amarillo por tilt a partir de las 23:00." if partes else ""


def piezas(p):
    """Las piezas de la crónica que cambian en un bingo. El orden importa: reparte las apariciones."""
    r = Redaccion(p)
    out = {"titular": _titular(r), "subtitulo": _subtitulo(r)}
    w = r.win[0]["name"] if r.win else None
    out["foto"] = {"name": w, "pie": f"{w}, con cara de haber cantado bingo. La copa, más abajo; esta vez no es un poro de "
                                     "peluche."} if w else None
    out["entradilla"] = _entradilla(r)
    out["cuerpo"] = _cuerpo(r)
    out["despiece"] = _despiece(r)
    out["cifras"] = _cifras(r)
    out["notas"] = _notas(r)
    out["breves"] = _breves(r)
    out["anuncios"] = _anuncios(r)
    out["tiempo"] = _tiempo(r)
    return out
