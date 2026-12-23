"""Convierte los emblemas (imágenes planas y pequeñas) en relieves con volumen para Blender. python emblemas.py -> ../../out/blender/relieve-<rango>.npz"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom
A = Path(__file__).resolve().parent
for n in sys.argv[1:] or ("diamond", "platinum", "emerald", "master", "iron"):
    im = Image.open(A.parent / "img" / f"{n}.png").convert("RGBA"); im = im.crop(im.getchannel("A").getbbox()); k = 1400 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x = np.asarray(im).astype(np.float32) / 255
    al = gaussian_filter(x[..., 3], 2.2); m = al > .5; m = np.pad(m, 6); x = np.pad(x, ((6, 6), (6, 6), (0, 0))); c = x[..., :3]
    peso = gaussian_filter(m.astype(np.float32), 9) + 1e-4; rell = np.stack([gaussian_filter(c[..., i] * m, 9) / peso for i in range(3)], -1); c = np.where(m[..., None], c, rell); c = np.clip(c + .8 * (c - np.stack([gaussian_filter(c[..., i], 3.5) for i in range(3)], -1)), 0, 1)
    d = distance_transform_edt(m); l = c @ [.3, .59, .11]; base = np.minimum(d / 38, 1) ** .6; det = gaussian_filter(l, 2.5) - gaussian_filter(l, 46); h = base * 1.0 + det * 1.5 * np.minimum(d / 12, 1); h = gaussian_filter(np.where(m, h, 0), 1.6)
    q = 3; ny, nx = m.shape[0] // q, m.shape[1] // q; ms = m[: ny * q, : nx * q].reshape(ny, q, nx, q).mean((1, 3)); hs = h[: ny * q, : nx * q].reshape(ny, q, nx, q).mean((1, 3)); np.savez_compressed(A.parent.parent / "out" / "blender" / f"relieve-{n}.npz", alto=hs.astype(np.float32), masc=ms.astype(np.float32), al=m.shape[0] / m.shape[1])
    am = np.pad(np.clip((al - .5) * 5 + .5, 0, 1), 6)[..., None]; Image.fromarray((np.clip(np.concatenate([c, am], -1), 0, 1) * 255).astype(np.uint8)).save(A.parent.parent / "out" / "blender" / f"emblema-{n}.png"); print(n, m.shape, hs.shape, round(float(hs.max()), 2))
