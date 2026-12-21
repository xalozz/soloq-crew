"""Mide intensidad, golpes y pulso de una canción para decidir los cortes. Uso: python ritmo.py <cancion.wav>"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, find_peaks, sosfilt

sr, x = wavfile.read(sys.argv[1]); x = x.astype(float).mean(1) / 32768
h = sr // 100
def env(y): n = len(y) // h; return np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1))
bajo = env(sosfilt(butter(4, 120, "low", fs=sr, output="sos"), x)); todo = env(x)
print("intensidad por segundo (dB):")
for a in range(0, len(todo) // 100, 10):
    print(f"{a:4d}", " ".join(f"{20*np.log10(todo[s*100:(s+1)*100].mean()+1e-6):5.0f}" for s in range(a, min(a + 10, len(todo) // 100))))
n = 1024; w = np.hanning(n); m = (len(x) - n) // h
esp = np.log1p(100 * np.abs(np.fft.rfft(np.stack([x[i * h:i * h + n] * w for i in range(m)]), axis=1)))
flujo = np.maximum(0, np.diff(esp, axis=0)).sum(1); flujo -= np.convolve(flujo, np.ones(100) / 100, "same"); flujo = np.maximum(flujo, 0)
for a in range(0, m // 100 - 30, 30):
    f = flujo[a * 100:(a + 30) * 100]; ac = np.correlate(f, f, "full")[len(f):]; lag = np.arange(1, len(ac) + 1)
    r = (lag >= 33) & (lag <= 100); k = lag[r][np.argsort(ac[r])[::-1][:3]]; print(f"pulso {a}-{a+30}s:", [round(6000 / v, 1) for v in k])
p, q = find_peaks(flujo, height=np.percentile(flujo, 97), distance=20)
print("golpes más fuertes:", " ".join(f"{(i+1)/100:.2f}({v/flujo.max():.2f})" for i, v in sorted(sorted(zip(p, q["peak_heights"]), key=lambda z: -z[1])[:70])))
