"""Deja listas las capas para la cámara: campeón con transparencia (-s.png, el relieve va en -z.png) a partir de lo que saca capas.py.
Uso: python capas_final.py <carpeta de jpg> <carpeta de capas>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

ent, cap = Path(sys.argv[1]), Path(sys.argv[2])
for f in sorted(cap.glob("*-r.png")):
    n = f.name[:-6]
    if (cap / f"{n}-z.png").exists():
        continue
    im = Image.open(ent / f"{n}.jpg").convert("RGB").resize((1824, 1080), Image.LANCZOS)
    m = np.asarray(Image.open(cap / f"{n}-m.png").resize((912, 540), Image.LANCZOS)) > 110
    m = nd.binary_closing(np.pad(m, 12), iterations=5)[12:-12, 12:-12] | m
    hueco, k = nd.label(~m)  # tapa los huecos pequeños que deja el dibujo de las líneas
    tam = nd.sum_labels(np.ones_like(hueco), hueco, range(k + 1)); m |= (tam < 700)[hueco] & (hueco > 0)
    isla, k = nd.label(m); tam = nd.sum_labels(np.ones_like(isla), isla, range(k + 1)); m &= ~((tam < 220)[isla])
    a = Image.fromarray((nd.gaussian_filter(nd.binary_erosion(m, border_value=1).astype(float), 1.1) * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS)
    im.putalpha(a); im.save(cap / f"{n}-s.png")
    r = np.asarray(Image.open(f).resize((456, 270), Image.LANCZOS)).astype(float) / 255; mm = np.asarray(Image.fromarray(m).resize((456, 270))).astype(float)
    w = nd.gaussian_filter(mm, 5) + 1e-3; rel = nd.gaussian_filter(r * mm, 5) / w; domo = np.clip(nd.distance_transform_edt(mm > .5) / 45, 0, 1) ** .6
    z = .45 * domo + .55 * np.clip((rel - .55) / .45, 0, 1) * np.clip(domo * 3, 0, 1); Image.fromarray((nd.gaussian_filter(z, 4) * 255).clip(0, 255).astype(np.uint8)).save(cap / f"{n}-z.png"); print(n, flush=True)
