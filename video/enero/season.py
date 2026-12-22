"""Cambia «season» en la frase 04 por el de la toma buena de Arconte, uniendo en la «s» (que es ruido y no se nota)."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
SR = 48000; db = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-6)
def lee(f): r, x = wavfile.read(f); assert r == SR and x.ndim == 1; return x / 32768
def eses(x, a, b):
    y = sosfiltfilt(butter(4, 4500, "high", fs=SR, output="sos"), x); h = SR // 100
    return [(round(i * .01, 2), round(db(y[i * h:(i + 1) * h]) - db(x[i * h:(i + 1) * h]))) for i in range(int(a * 100), int(b * 100))]
A, B = lee("voz/04-nombres-original.wav"), lee("voz/season-buena.wav")
if __name__ == "__main__" and len(A):
    print("actual", " ".join(f"{t}:{v}" for t, v in eses(A, 2.0, 2.75))); print("buena", " ".join(f"{t}:{v}" for t, v in eses(B, .45, 1.45)))
    c, d = int(2.255 * SR), int(.665 * SR); f = int(.03 * SR); a = A[:c + f].copy(); b = B[d:int(1.55 * SR)].copy()
    b *= 10 ** ((db(A[int(2.22 * SR):int(2.30 * SR)]) - db(B[int(.64 * SR):int(.70 * SR)])) / 20) ** .5  # nivel intermedio: la s y la vocal quedan naturales
    r = np.linspace(0, np.pi / 2, f); a[-f:] = a[-f:] * np.cos(r) + b[:f] * np.sin(r); y = np.concatenate([a, b[f:]]); n = int(.12 * SR); y[-n:] *= np.linspace(1, 0, n) ** 2
    wavfile.write("voz/04-nombres-nueva.wav", SR, (y * 32767).astype(np.int16)); print(round(len(y) / SR, 2), "vocal vieja", round(db(A[int(2.52 * SR):int(2.62 * SR)]), 1), "nueva", round(db(y[int(2.53 * SR):int(2.75 * SR)]), 1), "una", round(db(A[int(1.95 * SR):int(2.13 * SR)]), 1))
