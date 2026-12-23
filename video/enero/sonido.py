"""Mezcla del tráiler: la música a volumen constante, la voz seca (sin eco) y los efectos puestos donde está lo que suena.
Uso: python sonido.py <carpeta de voces> <salida.wav> <música.wav> [carpeta de efectos] [sonda.json]
Cada efecto sale de un objeto que se ve: su lado, su distancia y su altura vienen de sonda.json (node sonda.cjs), que usa la misma cámara
que la imagen. Los sonidos son de ElevenLabs (out/sfx/tomas). Sin carpeta de efectos, salen solo la música y la voz."""
import json, sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d, uniform_filter1d as media
from scipy.signal import butter, resample_poly, sosfiltfilt

SR, DUR = 48000, 132
N = SR * DUR
db = lambda q: 20 * np.log10(np.sqrt((np.asarray(q) ** 2).mean()) + 1e-9)


def lee(f):
    sr, x = wavfile.read(f); x = x / 32768 if x.dtype == np.int16 else x.astype(float); x = x[:, None] if x.ndim == 1 else x
    x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
    return x if sr == SR else resample_poly(x, SR, sr, axis=0)


def pon(b, x, t, g=1.0):
    i = int(t * SR); x = x[:N - i]; b[i:i + len(x)] += x * g


def curva(x, puntos):
    return x * np.interp(np.arange(len(x)) / SR, *zip(*puntos))[:, None]


m = lee(sys.argv[3])[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0))) * .70
fx = np.zeros((N, 2)); E = Path(sys.argv[4]) if len(sys.argv) > 4 else None
filtra = lambda x, f, tipo, o=2: sosfiltfilt(butter(o, f, tipo, fs=SR, output="sos"), x, axis=0)
def nivel(x, q):  # sube o baja el sonido para que su medio segundo más fuerte quede a q dB
    n = SR // 2; e = media((x ** 2).mean(1), n)[::480] if len(x) > n else np.array([(x ** 2).mean()]); return x * 10 ** ((q - 10 * np.log10(e.max() + 1e-12)) / 20)
def medida(que, x, t):  # comparación con la música en lo que oye un móvil (250-4000 Hz) y en total
    i = int(t * SR); x = x[:N - i]; z = m[i:i + len(x)]; v = lambda q: db(filtra(q, (250, 4000), "band")); print(f"  {que:16s} {t:6.2f}-{t + len(x) / SR:6.2f}  efecto {db(x):5.1f} música {db(z):5.1f} | en un móvil: efecto {v(x):5.1f} música {v(z):5.1f}")
def emisor(x, t, tr, xs, ds, d0, alto=16000, extra=None):
    """Un sonido que se mueve: tr = tiempos, xs = lado (-1 a 1), ds = distancia. Más lejos = más flojo y con menos agudos; el oído de enfrente
    lo recibe un pelín más tarde y más apagado."""
    x = x.mean(1); n = np.arange(len(x)); tt = t + n / SR; p = np.clip(np.interp(tt, tr, xs), -1, 1) * .8; d = np.maximum(np.interp(tt, tr, ds), 1)
    lej = filtra(x, min(alto, 2200), "low", 1); cer = x if alto >= 16000 else filtra(x, alto, "low", 1); k = np.clip(d0 / d, 0, 1) ** .7; y = (cer * k + lej * (1 - k)) * np.clip(d0 / d, 0, 1.6)
    if extra is not None: y = y * np.interp(tt, *extra)
    ang = (p + 1) * np.pi / 4; som = filtra(y, 3000, "low", 1); ret = p * .0004 * SR  # hasta 0,4 ms entre un oído y otro
    izq = np.interp(n - np.maximum(ret, 0), n, np.where(p > 0, y * (1 - p) + som * p, y)); der = np.interp(n - np.maximum(-ret, 0), n, np.where(p < 0, y * (1 + p) - som * p, y)); return np.stack([izq * np.cos(ang), der * np.sin(ang)], 1) * 1.414
def bucle(x, dur, cruce=.6):  # alarga un sonido continuo sin que se note la costura
    c = int(cruce * SR); y = x.copy(); r = np.linspace(0, 1, c)[:, None]
    while len(y) < dur * SR: y = np.concatenate([y[:-c], y[-c:] * np.sqrt(1 - r) + x[:c] * np.sqrt(r), x[c:]])
    return y[:int(dur * SR)]
def tono(x, ritmo):  # ritmo[i] = velocidad de lectura en cada muestra: 1 = tal cual, menos = más grave
    q = np.cumsum(ritmo); q = q[q < len(x) - 1]; n = np.arange(len(x)); return np.stack([np.interp(q, n, x[:, c]) for c in (0, 1)], 1)
def trozo(x, a, b, k=1.0):  # un chasquido suelto; k > 1 = más lento y más grave (más grande)
    y = x[int(a * SR):int(b * SR)].copy(); n = int(.004 * SR); y[:n] *= np.linspace(0, 1, n)[:, None]; q = len(y) // 2; y[-q:] *= np.linspace(1, 0, q)[:, None] ** 2; return resample_poly(y, int(100 * k), 100, axis=0)
def CUERPO(x):  # el zumbido es casi todo grave: se aprieta para que saque armónicos (lo que oye un móvil) y se realza el chisporroteo
    x = x / np.abs(x).max(); g = filtra(x, 150, "low", 1); a = np.tanh(g * 7) + .35 * np.abs(np.tanh(g * 5)); a = filtra(filtra(a, 170, "high", 1), 1500, "low", 1); c = filtra(x, (700, 5200), "band", 1); v = np.minimum(media(np.abs(c), 960) / (np.abs(c).mean() + 1e-9), 2.6)
    r = lambda q: q / (np.sqrt((q ** 2).mean()) + 1e-9); return r(g) * .34 + r(a * (.55 + .45 * v)) * 1.15 + r(c) * .30 * (.5 + .5 * v)
def EXPLOSION(e):
    y = np.zeros((int(4.2 * SR), 2))
    for x, g in ((e("emblemas1"), .8), (e("estalla4"), .7)): x = x[:len(y)] / np.abs(x).max(); y[:len(x)] += x * g
    return y - .35 * filtra(y, (260, 620), "band", 1)  # menos medios: es lo que suena a hueco
if E:
    e = lambda n: lee(E / "tomas" / f"{n}.wav"); V = json.loads(Path(sys.argv[5] if len(sys.argv) > 5 else "sonda.json").read_text())
    # 1. viento con nieve, muy flojo, desde el principio; una racha cruza el lago de izquierda a derecha y es la que apaga los fuegos
    v = nivel(bucle(e("viento2"), 41), -39); v = curva(v, [(0, 0), (2.5, 1), (11.5, 1.1), (13, .7), (17, .7), (18, .8), (36, .8), (40.3, 0), (41, 0)]); pon(fx, v, 0); medida("viento", v[4 * SR:10 * SR], 4)
    r = emisor(nivel(e("viento1")[int(7 * SR):int(13 * SR)], -33), 18.9, [18.9, 20, 23.5, 24.9], [-.9, -.75, .75, .9], [20] * 4, 20, extra=([18.9, 20.2, 23.2, 24.7], [0, 1, .8, 0])); pon(fx, r, 18.9); medida("racha", r[SR:4 * SR], 19.9)
    # 2. cada fuego crepita en su sitio y se calla cuando se apaga: nada de soplidos
    F = V["fuegos"]; tf = [f[0] for f in F]; ll = nivel(filtra(bucle(e("llama1"), 30), 220, "high", 1), -31)
    for i in range(8):
        x = ll[int(i * 2.9 * SR):][:int(6.75 * SR)]; x = emisor(x, 17.27, tf, [f[1 + i][0] for f in F], [f[1 + i][2] for f in F], 18, extra=(tf + [24.05], [f[1 + i][3] ** .7 * min(1, (f[0] - 17.2) / .25) for f in F] + [0])); pon(fx, x, 17.27)
        if i in (0, 3, 7): medida(f"fuego {i + 1}", x[int(1.2 * SR):int(2.7 * SR)], 18.47)
    # 3. el hielo de la losa, con el mismo material que el golpe de la caída: grietas cada vez más seguidas y más cerca
    cr = filtra(e("anicos3"), 6500, "low", 1); gg = filtra(e("golpe1"), 130, "low", 1); h = np.zeros((int(4.2 * SR), 2))
    for t, (a, b), k, g in ((.30, (.06, .30), 1.8, -32), (1.25, (.30, .62), 1.7, -29), (1.95, (.06, .30), 1.95, -28), (2.35, (.06, .62), 1.7, -25), (2.75, (.30, .62), 1.5, -24), (2.98, (.06, .30), 1.6, -23)):
        i = int(t * SR); x = nivel(trozo(cr, a, b, k), g); h[i:i + len(x)] += x[:len(h) - i]; x = nivel(gg[:int(.9 * SR)], g + 1); x = curva(x, [(0, 0), (.004, 1), (.25, .8), (.9, 0)]); h[i:i + len(x)] += x[:len(h) - i]  # cada grieta, con su peso
    x = nivel(filtra(e("glaciar1")[int(.35 * SR):int(3.6 * SR)], 320, "low", 1), -30); h[:len(x)] += curva(x, [(0, 0), (1.2, .7), (3.2, 1.2)])  # el peso del bloque entero
    x = nivel(filtra(e("anicos3"), (900, 5000), "band", 1)[int(.7 * SR):int(2.6 * SR)], -43); pon3 = int(1.3 * SR); h[pon3:pon3 + len(x)] += curva(x, [(0, 0), (.3, 1), (1.9, 1)])  # esquirlas
    h = curva(h, [(0, .9), (3.2, 1.05), (3.27, 0), (4.2, 0)]); pon(fx, h, 37.3); medida("hielo", h[int(1.8 * SR):int(3.2 * SR)], 39.1)
    # 4. la curva es un haz inestable: se enciende al romperse la losa, sube y baja de tono con el elo y suena lejos cuando la cámara está lejos
    P = np.array(V["punta"]); tp, xp, dp, hp = P[:, 0], P[:, 1], np.abs(P[:, 3]), P[:, 4]; ref = lambda d: 30 + (d - 30) * .42  # el haz es enorme: se oye de lejos
    # base: la toma que a ciegas se reconoce como un sable de energía; encima, chispazos sueltos e irregulares de otra toma
    ch = filtra(e("sable1")[int(.9 * SR):int(10.3 * SR)], (900, 5200), "band", 1); ch = bucle(ch, 34); q = media(np.abs(ch).mean(1), 1440); q = np.clip((q / q.mean() - .9) / .9, 0, 1.6)[:, None]
    haz = CUERPO(bucle(e("sable2")[int(3 * SR):int(10.8 * SR)], 34)); haz = haz * (.82 + .28 * np.minimum(q, 1)) + ch / np.sqrt((ch ** 2).mean()) * q * .45
    su = tp < 57.07; hs = gaussian_filter1d(hp[su], 5) / 269; n = np.arange(int(16.45 * SR)); tt = 40.6 + n / SR; y = nivel(tono(haz, np.interp(tt, tp[su], .80 + .42 * hs)), -16.5)
    y = emisor(y, 40.6, tp[su], xp[su] * 2.2, ref(dp[su]), 34, alto=4200, extra=([40.6, 40.8, 43, 45, 49, 53, 55.5, 56.9, 57.0], [.35, .5, .5, .75, .8, .85, 1.1, 1.45, 0])); pon(fx, y, 40.6)
    for a, z in ((41.5, 44.5), (46, 49), (50, 53), (54, 56.9)): medida(f"haz {a:.0f}", y[int((a - 40.6) * SR):int((z - 40.6) * SR)], a)
    x = nivel(filtra(filtra(e("sable1"), 160, "high", 1), 4200, "low", 1)[int(.03 * SR):int(1.1 * SR)], -23); x = curva(x, [(0, 0), (.02, 1), (.4, .8), (1.07, 0)]); pon(fx, x, 40.62); medida("encendido", x, 40.62)
    # 5. la caída: el mismo haz pierde fuelle (tono abajo) y se nos viene encima, con el tajo al empezar
    ba = tp > 61.05; q = lambda tt: np.clip((tt - 61.09) / 4, 0, 1); n = np.arange(int(4.0 * SR)); tt = 61.09 + n / SR; y = nivel(tono(haz[5 * SR:], 1.18 - .66 * q(tt) ** 1.3), -17)
    y = emisor(y, 61.09, tp[ba], xp[ba] * 3, gaussian_filter1d(ref(dp[ba]), 8), 40, alto=4500, extra=([61.09, 61.2, 62.5, 64, 64.95, 65.08], [0, .8, .85, 1.15, 1.6, 0])); pon(fx, y, 61.09); medida("caída", y[2 * SR:], 63.09)
    x = nivel(filtra(filtra(e("tajo3"), 90, "high", 1), 900, "low")[int(.28 * SR):int(2.6 * SR)], -21); x = curva(x, [(0, 0), (.05, 1), (1, .7), (2.3, 0)]); pon(fx, x, 61.09); medida("tajo", x[:SR], 61.09)
    # 6. el golpe contra el hielo, igual que en la versión 6 (le gustó a Álvaro)
    g = nivel(curva(e("golpe1"), [(0, 0), (.002, 1), (3, 1)]), -15); k = nivel(filtra(e("anicos3"), 3500, "low", 1)[int(.06 * SR):int(1.2 * SR)], -17); pon(fx, g, 65.09); pon(fx, k, 65.09); medida("golpe+crujido", (g[:SR] + k[:SR]), 65.09)
    # 7. la explosión de los elos: una onda pesada y maciza, y los trozos que de verdad pasan junto a la cámara, cada uno por su lado
    TX = 111.15; g = nivel(EXPLOSION(e), -11.5); g = curva(g, [(0, 0), (.003, 1), (2.2, .8), (3.5, 0)]) if len(g) > 3.5 * SR else g; pon(fx, g, TX); medida("explosión", g[:SR], TX); medida("cola", g[SR:2 * SR], TX + 1)
    for i in range(8):  # los ocho emblemas revientan casi a la vez, cada uno en su sitio de la fila
        k = (1.55, 1.2, 1.4, 1.1, 1.65, 1.3, 1.15, 1.45)[i]; x = nivel(trozo(filtra(e("anicos3"), 4200, "low", 1), *((.06, .62) if i % 2 else (.30, .62)), k), -22.5); t = TX + (.05, .11, .03, .0, .015, .075, .14, .19)[i]; pon(fx, emisor(x, t, [0, 200], [(i - 3.5) / 3.9] * 2, [9, 9], 9), t)
    A = V["anicos"]; ta = [f[0] for f in A]
    for i, t in ((75, 112.70), (55, 112.93), (87, 113.07), (90, 113.63)):
        tr = [next(q for q in f[1:] if q[0] == i) for f in A]; x = nivel(resample_poly(e("pasa3" if i % 2 else "pasa2"), 13 if i % 3 else 9, 10, axis=0), -25); a = np.argmax(media((x ** 2).mean(1), 4800)) / SR
        x = emisor(x, t - a, ta, [q[1] for q in tr], [abs(q[2]) + 1.2 for q in tr], 2.4); x = x[:int((114.75 - t + a) * SR)]; x = curva(x, [(0, 0), (.15, 1), (len(x) / SR - .3, 1), (len(x) / SR, 0)]); pon(fx, x, t - a); medida(f"trozo {i}", x[int(max(0, a - .25) * SR):int((a + .35) * SR)], t - .25)
fondo = m + fx
# voz: solo un corte de graves inútiles; nada de sala
CUANDO = {"01": 6.2, "02": 13.9, "03": 18.7, "04": 24.6, "05": 28.9, "06": 35.6, "07": 53.0, "08": 59.25, "09": 97.6, "10": 99.35, "11": 120.2, "12": 124.8}
# timbre medido en la voz del teaser de Star Wars (22 dic 2026): menos graves y más presencia que Arconte tal cual
EQ = [(20, -9), (60, -5), (120, -4), (250, -2.5), (500, -.5), (900, .5), (1600, 2.5), (3000, 2.8), (5600, 2), (9000, 1.5), (16000, 0), (24000, 0)]
def timbre(x):
    F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * (10 ** (np.interp(np.log(f + 1), [np.log(a + 1) for a, _ in EQ], [b for _, b in EQ]) / 20))[:, None], len(x), axis=0)
voz = np.zeros((N, 2)); paso = butter(2, 65, "high", fs=SR, output="sos")
for f in sorted(Path(sys.argv[1]).glob("*.wav")):
    k = f.name[:2]; x = timbre(sosfiltfilt(paso, lee(f), axis=0)); t = CUANDO[k]; i = int(t * SR); z = np.abs(x[:, 0]) > .04 * np.abs(x).max() * 2; mu = db(fondo[i:i + len(x)]); obj = max(-22 if k == "12" else -20, mu + 3.5)
    pon(voz, x, t, 10 ** ((obj - db(x[z, 0])) / 20)); print(k, f"{t:.1f}-{t + len(x) / SR:.1f}", "voz", round(obj, 1), "fondo", round(mu, 1))
y = fondo + voz; y = np.where(np.abs(y) > .82, np.sign(y) * (.82 + .15 * np.tanh((np.abs(y) - .82) / .15)), y)
wavfile.write(sys.argv[2], SR, (y * 32767 * .97).astype(np.int16))
