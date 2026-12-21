"""Golpes y subidas del vídeo largo, sintetizados y sin melodía (la música va aparte). Uso: python sonido_largo.py <salida.wav>"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR, DUR = 48000, 122.4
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


compases = [3, 2, 2, 3, 2, 2, 2, 2, 2, 2, 3, 3, 2, 3, 2, 2, 2, 3]; t = 7.2
pon(impacto(), 1.8, .5)
for k, c in enumerate(compases):
    pon(impacto(2), t, .75 if k in (10, 13) else .35); pon(impacto(.5), t + .35, .3); t += 1.8 * c
pon(subida(3), 83.4, .5); pon(impacto(5), 86.4, 1.3)
for k in range(6): pon(impacto(1.5), 93.6 + 3.6 * k, .4); pon(impacto(1), 95.4 + 3.6 * k, .6)
pon(impacto(4), 115.2, .9)
r = T(2.2); sala = lambda: F(rng.standard_normal(len(r)), 3500, "low") * np.exp(-r * 2.6)   # reverberación de sala grande
canales = np.stack([seco + .035 * fftconvolve(seco, sala())[:N] for _ in range(2)], 1)
canales = np.tanh(canales * .9); canales[-SR:] *= np.linspace(1, 0, SR)[:, None]
wavfile.write(sys.argv[1], SR, (canales / np.abs(canales).max() * .6 * 32767).astype(np.int16))
