"""Golpes y subidas del tráiler, sintetizados y sin melodía (la música va aparte). Uso: python sonido_trailer.py <salida.wav>"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR, DUR = 48000, 57.6
N = int(SR * DUR); rng = np.random.default_rng(4); seco = np.zeros(N)
T = lambda d: np.arange(int(d * SR)) / SR
F = lambda x, f, tipo: sosfilt(butter(2, f, tipo, fs=SR, output="sos"), x)


def pon(s, t, g):
    i = int(t * SR); s = s[:N - i]; seco[i:i + len(s)] += s * g


def impacto(d=3.0):
    t = T(d); grave = np.sin(2 * np.pi * np.cumsum(29 + 75 * np.exp(-t * 8)) / SR) * np.exp(-t * 1.7)
    return np.tanh(1.8 * (grave + .8 * F(rng.standard_normal(len(t)), 500, "low") * np.exp(-t * 7) + .25 * F(rng.standard_normal(len(t)), [1200, 6000], "band") * np.exp(-t * 26)))


def subida(d):
    t = T(d); return F(rng.standard_normal(len(t)), [500, 7000], "band") * (t / d) ** 3.5


REPARTO = [7.38 + 3.6 * i for i in range(7)]
for i, x in enumerate(REPARTO): pon(impacto(), x, .9 if i == 6 else .6)
pon(subida(1.5), 5.88, .35)
for x in REPARTO: pon(impacto(1.2), x + .9, .3)
for x, g in ((34.38, .8), (35.28, .4), (36.18, .45), (37.08, .5), (37.98, .9), (39.78, .4)): pon(impacto(), x, g)
for x in (41.58, 42.48, 43.38, 43.83, 44.28, 44.88, 45.33, 45.63): pon(impacto(1.5), x, .6)
pon(subida(2.6), 43.30, .45)
i = int(45.90 * SR); seco[i:i + len(T(3.2))] *= np.exp(-T(3.2) * 14)  # silencio de golpe
pon(impacto(.5), 47.40, .12); pon(subida(.8), 48.30, .35); pon(impacto(5), 49.10, 1.3); pon(impacto(3), 51.10, .4)
r = T(2.2); sala = lambda: F(rng.standard_normal(len(r)), 3500, "low") * np.exp(-r * 2.6)   # reverberación de sala grande
canales = np.stack([seco + .035 * fftconvolve(seco, sala())[:N] for _ in range(2)], 1)
canales = np.tanh(canales * .9); canales[-SR:] *= np.linspace(1, 0, SR)[:, None]
wavfile.write(sys.argv[1], SR, (canales / np.abs(canales).max() * .6 * 32767).astype(np.int16))
