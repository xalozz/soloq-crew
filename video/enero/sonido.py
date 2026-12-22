"""Mezcla del tráiler: la música a volumen constante, la voz seca (sin eco) y muy pocos efectos.
Uso: python sonido.py <carpeta de voces> <salida.wav> <música.wav> [carpeta de efectos]
Efectos (de ElevenLabs, tomas en out/sfx/tomas): fuego1 y fuego2, hielo, subida, caida, golpe, crujido, anicos y grave. Sin carpeta, sale sin efectos."""
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d as media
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
if E:
    e = lambda n: lee(E / f"{n}.wav")
    # cada fuego que se apaga: dos tomas alternas y un poco distintas, para que no suene ocho veces lo mismo
    for i in range(8):
        f = e("fuego1" if i % 2 == 0 else "fuego2")[int(.30 * SR):]; f = resample_poly(f, [50, 47, 53, 49, 51, 46, 54, 48][i], 50, axis=0); f = nivel(curva(f, [(0, 0), (.02, 1), (.7, 1), (1.1, 0)])[:int(1.1 * SR)], -29 - .6 * abs(i - 4)); t = 19.06 + i * .56; pon(fx, f, t)
        if i in (0, 4, 7): medida(f"fuego {i + 1}", f, t)
    # el hielo cruje por dentro y se calla justo antes del golpe de la canción
    h = e("hielo")[int(.4 * SR):int(3.9 * SR)]; h = nivel(curva(h, [(0, 0), (.6, .6), (3.0, 1), (3.5, 0)]), -31); pon(fx, h, 37.0); medida("hielo", h, 37.0)
    # la curva sube: crece y se agudiza con ella, y se corta justo antes del Diamante
    x = e("subida"); a = np.sqrt(np.maximum(media((x ** 2).mean(1), 960), 0)); fin = np.nonzero(a > a.max() * .3)[0][-1]; x = x[:fin]; x = .35 * x + .65 * filtra(x, 4500, "low", 1); d = len(x) / SR; t = 56.98 - d
    x = nivel(curva(x, [(0, 0), (1, 1), (d - .05, 1), (d, 0)]), -19); pon(fx, x, t); medida("subida (final)", x[-3 * SR:], 53.98); medida("subida (mitad)", x[-9 * SR:-6 * SR], 47.98)
    # la caída: cada vez más fuerte hasta el golpe contra el hielo
    c = filtra(e("caida"), 180, "high", 1)[int(.25 * SR):int(3.25 * SR)]; r = np.sqrt(np.maximum(media((c ** 2).mean(1), 9600), 0)) + 1e-5; q = 10 ** (np.interp(np.arange(len(c)) / SR, [0, 1.2, 2.4, 3], [-38, -25, -18, -14]) / 20); c = curva(c * np.minimum(q / r, 16)[:, None], [(0, 0), (.3, 1), (2.96, 1), (3, 0)]); pon(fx, c, 62.09); medida("caída", c[-SR:], 64.09)
    g = nivel(curva(e("golpe"), [(0, 0), (.002, 1), (3, 1)]), -15); k = nivel(filtra(e("crujido"), 3500, "low", 1)[int(.06 * SR):int(1.2 * SR)], -17); pon(fx, g, 65.09); pon(fx, k, 65.09); medida("golpe", g[:SR], 65.09); medida("crujido", k, 65.09)
    # los añicos: rotura seca encima del último golpe y un grave que se va perdiendo mientras flotan los trozos
    g = nivel(e("grave")[int(.05 * SR):], -14); k = nivel(filtra(e("anicos"), 6000, "low", 1), -14); pon(fx, g, 111.2); pon(fx, k, 111.2); medida("añicos", k[:SR], 111.2); medida("grave", g[:2 * SR], 111.2)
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
