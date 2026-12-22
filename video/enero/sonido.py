"""Sonido del tráiler. Uso: python sonido.py <carpeta de voces> <salida.wav> [musica.wav a 48 kHz]  (con música, la baja mientras habla la voz)"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR, DUR = 48000, 132
rng = np.random.default_rng(7); N = SR * DUR; fx = np.zeros(N); voz = np.zeros(N)
T = lambda d: np.arange(int(d * SR)) / SR
F = lambda x, f, tipo: sosfilt(butter(2, f, tipo, fs=SR, output="sos"), x)
def pon(b, s, t, g): i = int(t * SR); s = s[:N - i]; b[i:i + len(s)] += s * g
def impacto(d=2.5):
    t = T(d); return np.tanh(1.7 * (np.sin(2 * np.pi * np.cumsum(30 + 70 * np.exp(-t * 8)) / SR) * np.exp(-t * 2) + .5 * F(rng.standard_normal(len(t)), 450, "low") * np.exp(-t * 8)))
def subida(d): t = T(d); return F(rng.standard_normal(len(t)), [500, 7000], "band") * (t / d) ** 3.5
def cristal(d=1.6):  # hielo que se rompe: muchos timbres agudos cortos
    x = np.zeros(int(d * SR)); t = T(.35)
    for _ in range(46):
        i = int(rng.random() ** 2 * (d - .4) * SR); x[i:i + len(t)] += np.sin(2 * np.pi * rng.uniform(1800, 8200) * t) * np.exp(-t * rng.uniform(12, 40)) * rng.uniform(.2, 1)
    return x / np.abs(x).max()
t = T(DUR); viento = F(rng.standard_normal(N), [220, 800], "band") * (.55 + .45 * np.sin(t * .8) * np.sin(t * .31))
pon(fx, viento * (np.interp(t, [0, 3, 38, 41, 111, 112, 114, 119, 122, 129, 132], [0, 1, .8, 0, 0, .5, .3, .5, 1, 1, 0])), 0, .05)
for x, g in ((40.55, .8), (46.1, .5), (50.1, .4), (64.75, .6), (71.1, .4), (73.5, .4), (103.4, .5), (106.2, .5), (109, .5), (114.92, 1.1)): pon(fx, impacto(), x, g)
for j in range(16): pon(fx, impacto(.7), 56.8 + j * (64.75 - 56.8) / 16, .3 if j % 4 else .45)
for j in range(8): pon(fx, impacto(.9), 78 + j * 8.6 / 8, .35)
pon(fx, subida(4.6), 35.9, .5)
for i in range(8):  # los fuegos se apagan uno a uno
    q = T(.9); pon(fx, F(rng.standard_normal(len(q)), [300, 2600], "band") * np.minimum(1, q / .03) * np.exp(-q * 6), 19.1 + i * .56, .30)
for i in range(9):  # cohetes lejanos
    q = T(1.6); pon(fx, F(rng.standard_normal(len(q)), 240, "low") * np.exp(-q * 3.2), 14.6 + i * .45, .55)
for i in range(26):  # el hielo cruje cada vez más
    k = (i / 26) ** .6; q = T(.12); pon(fx, F(rng.standard_normal(len(q)), [900, 6500], "band") * np.exp(-q * 55), 35.8 + 4.5 * k + rng.uniform(0, .1), .15 + .45 * k)
pon(fx, cristal(), 40.45, .5); pon(fx, subida(4), 107.95, .4); pon(fx, cristal(), 111.95, .35); pon(fx, impacto(1.2), 111.95, .6)
CUANDO = {"01": 6.9, "02": 13.0, "03": 18.7, "04": 24.6, "05": 28.9, "06": 35.3, "07": 42.6, "08": 51.0, "09": 87.3, "10": 100.9, "11": 120.2, "12": 124.8}
for f in sorted(Path(sys.argv[1]).glob("*.wav")):
    sr, x = wavfile.read(f); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x; x = resample_poly(x, SR, sr); x /= np.abs(x).max()
    k = f.name[:2]; print(k, round(CUANDO[k] + len(x) / SR, 1)); pon(voz, x, CUANDO[k], .45 if k == "12" else .75)
r = T(1.6); sala = lambda: F(rng.standard_normal(len(r)), 3500, "low") * np.exp(-r * 3.4)
y = np.stack([fx * .55 + voz + .03 * fftconvolve(voz + fx * .3, sala())[:N] for _ in range(2)], 1); y = np.tanh(y)
if len(sys.argv) > 3:
    sr, m = wavfile.read(sys.argv[3]); assert sr == SR and m.ndim == 2, "la música, a 48 kHz y en estéreo"
    m = m[:N] / 32768; m = np.pad(m, ((0, N - len(m)), (0, 0)))
    habla = np.zeros(N)  # 1 mientras hay voz, con entrada y salida suaves
    for i in np.flatnonzero(np.abs(voz[::480]) > .01): habla[max(0, i * 480 - 9600):i * 480 + 19200] = 1
    w = np.hanning(14400); habla = np.clip(fftconvolve(habla, w / w.sum(), "same"), 0, 1)
    fuerte = np.interp(t, [0, 40, 41, 80, 84, 112, 112.5, 132], [0, 0, 1, 1, 2, 2, 0, 0])  # con la orquesta hay que bajar más
    baja = 10 ** (-(3 + 7 * fuerte) * habla / 20)
    y = .85 * m * baja[:, None] + np.stack([fx * .3 + voz * (.8 + .25 * fuerte) + .03 * fftconvolve(voz, sala())[:N] for _ in range(2)], 1); y = np.where(np.abs(y) > .8, np.sign(y) * (.8 + .2 * np.tanh((np.abs(y) - .8) / .2)), y)
    for b, a in ((42.9, 45), (51.3, 53), (87.3, 88.5), (101, 102.5)): i, j = int(b * SR), int(a * SR); v = lambda q: 20 * np.log10(np.sqrt((q[i:j] ** 2).mean()) + 1e-9); print(b, "voz", round(v(voz * (.8 + .25 * fuerte)), 1), "música", round(v(.85 * m[:, 0] * baja), 1))
wavfile.write(sys.argv[2], SR, (y / np.abs(y).max() * .85 * 32767).astype(np.int16))
