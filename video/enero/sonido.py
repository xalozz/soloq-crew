"""Mezcla del tráiler: la música a volumen constante, la voz seca (sin eco) y muy pocos efectos.
Uso: python sonido.py <carpeta de voces> <salida.wav> <música.wav> [carpeta de efectos]
Efectos (de ElevenLabs): hielo.wav, golpe.wav, viento.wav, fuego.wav. Si falta alguno, ese sonido no suena."""
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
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
ef = {n: lee(E / f"{n}.wav") for n in ("hielo", "golpe", "viento", "fuego") if E and (E / f"{n}.wav").exists()}
print("efectos:", ", ".join(ef) or "ninguno")
if "viento" in ef:
    v = ef["viento"] / (np.abs(ef["viento"]).max() + 1e-9); d = len(v) / SR
    pon(fx, curva(v, [(0, 0), (3, 1), (d - 3, 1), (d, 0)]), 2.5, .10); pon(fx, curva(v, [(0, 0), (3, 1), (d - 3, 1), (d, 0)]), 2.5 + d - 3, .08); pon(fx, curva(v, [(0, 0), (3, 1), (11, 1), (13, 0), (d, 0)]), 118.5, .09)
if "fuego" in ef:  # cada fuego que se apaga, un poco más lejos
    f = ef["fuego"] / np.abs(ef["fuego"]).max()
    for i in range(8): pon(fx, f, 19.02 + i * .56, .13 * (.9 ** abs(i - 4)))
if "hielo" in ef:
    h = ef["hielo"] / np.abs(ef["hielo"]).max(); d = len(h) / SR; pon(fx, curva(h, [(0, 0), (1, .35), (d - .4, 1), (d, 0)]), 40.5 - d, .34)
if "golpe" in ef:  # solo donde la imagen golpea de verdad y la música ya lo pide
    g = ef["golpe"] / np.abs(ef["golpe"]).max(); a = np.argmax(np.abs(g).max(1) > .25) / SR
    for t, k in ((40.58, .55), (65.09, .42), (73.1, .34), (93.13, .34), (114.92, .60)): pon(fx, g, t - a, k)
# voz: solo un corte de graves inútiles; nada de sala
CUANDO = {"01": 6.9, "02": 13.0, "03": 18.7, "04": 24.6, "05": 28.9, "06": 35.3, "07": 53.0, "08": 59.25, "09": 97.6, "10": 99.35, "11": 120.2, "12": 124.8}
# timbre medido en la voz del teaser de Star Wars (22 dic 2026): menos graves y más presencia que Arconte tal cual
EQ = [(20, -9), (60, -5), (120, -4), (250, -2.5), (500, -.5), (900, .5), (1600, 2.5), (3000, 2.8), (5600, 2), (9000, 1.5), (16000, 0), (24000, 0)]
def timbre(x):
    F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * (10 ** (np.interp(np.log(f + 1), [np.log(a + 1) for a, _ in EQ], [b for _, b in EQ]) / 20))[:, None], len(x), axis=0)
voz = np.zeros((N, 2)); paso = butter(2, 65, "high", fs=SR, output="sos")
for f in sorted(Path(sys.argv[1]).glob("*.wav")):
    k = f.name[:2]; x = timbre(sosfiltfilt(paso, lee(f), axis=0)); t = CUANDO[k]; i = int(t * SR); z = np.abs(x[:, 0]) > .04 * np.abs(x).max() * 2; mu = db(m[i:i + len(x)]); obj = max(-22 if k == "12" else -20, mu + 3.5)
    pon(voz, x, t, 10 ** ((obj - db(x[z, 0])) / 20)); print(k, f"{t:.1f}-{t + len(x) / SR:.1f}", "voz", round(obj, 1), "música", round(mu, 1))
y = m + fx + voz; y = np.where(np.abs(y) > .82, np.sign(y) * (.82 + .15 * np.tanh((np.abs(y) - .82) / .15)), y)
wavfile.write(sys.argv[2], SR, (y * 32767 * .97).astype(np.int16))
