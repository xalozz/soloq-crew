"""Borrador hablado de un guion con la voz inventada de El Descuadre (Qwen3-TTS en local, sin gastar créditos).
Uso: <eldescuadre>/.venv-voz/Scripts/python voz_local.py guion-largo.md salida.wav"""
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("HF_HOME", r"D:\ia\hf")
os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np
import soundfile as sf
import torch
from faster_qwen3_tts import FasterQwen3TTS

NARRADOR = Path(r"D:\Almacenamiento\General\codigos\eldescuadre\voz\narrador")
guion = Path(sys.argv[1]).read_text(encoding="utf-8")
guion = guion[guion.index("## 1."):]
trozos = []
for linea in guion.split("\n"):
    if linea.startswith("## "):
        trozos.append(None)  # pausa larga entre partes
    elif linea.strip() and not linea.startswith("*"):
        for t in re.split(r"(?:\[[^\]]*\]\s*)+", linea):
            t = re.sub(r"\s*★", "", t).strip()
            t = re.sub(r"\b[A-ZÁÉÍÓÚÑ]{2,}\b", lambda m: m[0].lower(), t)
            if t:  # en trozos de como mucho dos o tres frases, para que no se acelere
                f = re.findall(r"[^.!?]+[.!?…]+|[^.!?]+$", t); g = ""
                for x in f:
                    if len(g) + len(x) > 230:
                        trozos.append(g.strip()); g = ""
                    g += x
                trozos.append(g.strip())
        trozos.append("")  # pausa de párrafo
m = FasterQwen3TTS.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base")
ref = (NARRADOR / "muestra.txt").read_text(encoding="utf-8").strip()
audio, sr = [], 24000
for i, t in enumerate(trozos):
    if not t:
        audio.append(np.zeros(int((.9 if t is None else .35) * sr), np.float32)); continue
    tope = int(len(t) / 9 * 12.5) + 25
    for s in range(5):
        torch.manual_seed(7 + 100 * s)
        a, sr = m.generate_voice_clone(text=t, language="Spanish", ref_audio=str(NARRADOR / "muestra.wav"), ref_text=ref, temperature=.8, max_new_tokens=tope)
        if len(t) / 25 < len(a[0]) / sr < (tope - 2) / 12.5:
            break
    audio += [np.asarray(a[0], np.float32), np.zeros(int(.12 * sr), np.float32)]
    print(f"{i + 1}/{len(trozos)}", end=" ", flush=True)
x = np.concatenate(audio); sf.write(sys.argv[2], x, sr); print(f"\n{len(x) / sr:.1f} s")
