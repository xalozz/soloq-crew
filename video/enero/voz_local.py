"""Frases del tráiler con la voz inventada de El Descuadre, para ajustar tiempos sin gastar créditos. Uso: python voz_local.py <carpeta de salida>"""
import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HOME", r"D:\ia\hf")
os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np
import soundfile as sf
import torch
from faster_qwen3_tts import FasterQwen3TTS

N = Path(r"D:\Almacenamiento\General\codigos\eldescuadre\voz\narrador")
FRASES = {"01-nochebuena": "Nochebuena.", "02-navidad": "Navidad.", "03-nochevieja": "Nochevieja.", "04-reyes": "Reyes.",
          "05-fiestas": "Demasiadas fiestas... para tan poca solo kiu.", "06-season": "Pero esta síson... lo hemos dado todo.",
          "07-cielo": "Algunos tocaron el cielo.", "08-cayeron": "Y se cayeron de él.", "09-otros": "Otros.", "10-intentaron": "Lo intentaron.",
          "11-despierta": "Un nuevo año... despierta.", "12-hierro": "Hierro cuatro... para todos."}
S = Path(sys.argv[1]); S.mkdir(parents=True, exist_ok=True)
m = FasterQwen3TTS.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base"); ref = (N / "muestra.txt").read_text(encoding="utf-8").strip()
for n, t in FRASES.items():
    tope = int(len(t) / 7 * 12.5) + 30
    for s in range(6):
        torch.manual_seed(11 + 100 * s)
        a, sr = m.generate_voice_clone(text=t, language="Spanish", ref_audio=str(N / "muestra.wav"), ref_text=ref, temperature=.6, max_new_tokens=tope)
        if .35 < len(a[0]) / sr < (tope - 2) / 12.5:
            break
    sf.write(S / f"{n}.wav", np.asarray(a[0], np.float32), sr); print(n, round(len(a[0]) / sr, 2), flush=True)
