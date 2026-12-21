"""Base de sonido provisional del trozo del día 9, sintetizada (sin material de nadie).
Uso: python sonido.py <salida.wav>"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR, DUR = 48000, 16.0
N = int(SR * DUR)
mezcla = np.zeros((N, 2))
rng = np.random.default_rng(9)


def pon(s, t, g=1.0, pan=0.0):
    i = int(t * SR); s = s[:max(0, N - i)] * g
    mezcla[i:i + len(s), 0] += s * (1 - max(0, pan)); mezcla[i:i + len(s), 1] += s * (1 + min(0, pan))


def T(d): return np.arange(int(d * SR)) / SR
def filtro(x, f, tipo): return sosfilt(butter(2, f, tipo, fs=SR, output="sos"), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)


def bombo(g=1.0):
    t = T(.5); return np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-t * 28)) / SR) * np.exp(-t * 9) * g


def golpe():
    t = T(2.4); return np.tanh((np.sin(2 * np.pi * np.cumsum(34 + 60 * np.exp(-t * 9)) / SR) * np.exp(-t * 2)
                               + filtro(rng.standard_normal(len(t)), 900, "low") * np.exp(-t * 16)) * 1.4)


def caja():
    t = T(.25); return filtro(rng.standard_normal(len(t)), [900, 7000], "band") * np.exp(-t * 20)


def cuerda(m, d=.28):
    t = T(d); f = hz(m); s = sum(2 * ((t * f * k) % 1) - 1 for k in (.996, 1.004))
    return filtro(s, 1900, "low") * np.exp(-t * 9)


def campana(m, d=1.6):
    t = T(d); return sum(a * np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * c) for k, a, c in ((1, 1, 3), (2.76, .5, 5), (5.4, .25, 9)))


def subida(d):
    t = T(d); return filtro(rng.standard_normal(len(t)), [800, 9000], "band") * (t / d) ** 3


NEGRA = 60 / 120
ACORDES = [(50, 53, 57), (46, 50, 53), (53, 57, 60), (48, 52, 55)]       # Re m, Si b, Fa, Do
pon(subida(.75), 0, .25); pon(golpe(), .75, .8); pon(campana(74), .75, .12)
t = 2.0; k = 0
while t < 13.2 - 1e-6:                                                   # corcheas partidas: ostinato
    a = ACORDES[int((t - 2) // 2) % 4]; fuerza = .55 if t < 6.25 else .9
    pon(cuerda(a[(0, 1, 2, 1)[k % 4]] + (12 if k % 8 > 3 else 0)), t, .13 * fuerza, (-1) ** k * .3)
    if k % 4 == 0: pon(bombo(), t, .5 * fuerza)
    if k % 8 == 4: pon(caja(), t, .16 * fuerza)
    if k % 8 == 0: pon(cuerda(a[0] - 12, .9), t, .22 * fuerza)
    pon(filtro(rng.standard_normal(int(.05 * SR)), 7000, "high") * np.exp(-T(.05) * 90), t, .05 * fuerza, .3)  # cascabel
    t += NEGRA / 4; k += 1
for i, x in enumerate((2.5, 3.0, 3.25, 3.8, 4.05, 4.3, 4.8, 5.2)): pon(campana(74 + (0, 3, 5, 7)[i % 4], .7), x, .07)
for i, x in enumerate((6.9, 8.6, 10.1, 11.8)): pon(golpe(), x, .55); pon(campana(74 + (0, 3, 7, 12)[i]), x, .16)
pon(subida(1.2), 12.9, .3)
pon(golpe(), 14.1, 1.0)
for m in (50, 57, 62, 65, 69, 74): pon(campana(m, 1.9), 14.1, .09)
fin = np.ones(N); fin[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR))
mezcla = np.tanh(mezcla * 1.2) * fin[:, None]
wavfile.write(sys.argv[1], SR, (mezcla / np.abs(mezcla).max() * .82 * 32767).astype(np.int16))
