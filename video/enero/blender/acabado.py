"""Revelado: resplandor, color y bandas. Entra luz lineal (EXR) y sale la imagen final."""
import numpy as np
def _mitad(x): h, w = x.shape[0] // 2 * 2, x.shape[1] // 2 * 2; x = x[:h, :w]; return (x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]) / 4
def _borra(x):
    k = np.array([1, 4, 6, 4, 1]) / 16; p = np.pad(x, ((2, 2), (2, 2), (0, 0)), "edge"); p = sum(k[i] * p[i:i + x.shape[0]] for i in range(5)); return sum(k[i] * p[:, i:i + x.shape[1]] for i in range(5))
def _sube(x, h, w):
    v, u = (np.arange(h) + .5) / h * x.shape[0] - .5, (np.arange(w) + .5) / w * x.shape[1] - .5; j, i = np.clip(np.floor(v).astype(int), 0, x.shape[0] - 2), np.clip(np.floor(u).astype(int), 0, x.shape[1] - 2); b, a = np.clip(v - j, 0, 1)[:, None, None], np.clip(u - i, 0, 1)[None, :, None]; f = x[j] * (1 - b) + x[j + 1] * b; return f[:, i] * (1 - a) + f[:, i + 1] * a
def revela(x, exp=1.0, brillo=.16, umbral=.9, sat=1.10, vin=.42, grano=.012, sem=0, contraste=1.07):
    x = np.maximum(x[..., :3], 0).astype(np.float32) * exp; h, w = x.shape[:2]; l = x.max(-1, keepdims=True); y = np.minimum(x * np.clip((l - umbral) / np.maximum(l, 1e-6), 0, 1), 24); g = 0; niv = []
    while min(y.shape[:2]) > 10 and len(niv) < 7: y = _borra(_mitad(y)); niv.append(y)
    for k, q in enumerate(niv): g = g + _sube(_borra(q), h, w) * (.75 + .25 * k)
    x = x + g * brillo / max(1, len(niv)) * 4
    # curva de cine (ACES ajustada) y reparto de color: sombras azul verdoso, luces cálidas
    M1 = np.array([[.59719, .35458, .04823], [.07600, .90834, .01566], [.02840, .13383, .83777]], np.float32); M2 = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]], np.float32); x = x @ M1.T; x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); x = np.clip(x @ M2.T, 0, 1); x = np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)
    l = (x @ np.array([.2126, .7152, .0722], np.float32))[..., None]; x = l + (x - l) * sat; x = x + (1 - l) ** 3 * np.array([-.012, .004, .020], np.float32) + l ** 2 * np.array([.018, .006, -.016], np.float32); x = (x - .42) * contraste + .42; yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; x = x * (1 - vin * np.clip((xx ** 2 * .62 + yy ** 2 * .55) - .28, 0, 1)[..., None])
    if grano: x = x + (np.random.RandomState(sem).rand(h, w, 1).astype(np.float32) - .5) * 2 * grano
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
