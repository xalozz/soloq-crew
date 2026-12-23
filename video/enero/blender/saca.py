"""blender -b -P saca.py -- <plano> <fotos|video> [segundos... | inicio fin] [--esc 50] [--mu 48] [--paso 2] [--cpu] [--dir carpeta]
En vídeo, sin tiempos, saca el plano entero; lo que ya esté hecho se lo salta, así que se puede parar y seguir."""
import sys, time, importlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy, numpy as np
import OpenImageIO as oiio
from comun import OUT, FPS
import acabado
a = sys.argv[sys.argv.index("--") + 1:]; op = {"esc": 50, "mu": 48, "dir": "prueba", "cpu": False}; lib = []
i = 0
while i < len(a):
    if a[i] == "--cpu": op["cpu"] = True
    elif a[i].startswith("--"): op[a[i][2:]] = a[i + 1]; i += 1
    else: lib.append(a[i])
    i += 1
que, modo, ts = lib[0], lib[1], [float(x) for x in lib[2:]]; t = time.time(); mod = importlib.import_module({"losas": "lago", "ocho": "lago", "grieta": "lago", "hilo": "lago", "golpe": "lago", "curva1": "curva", "curva2": "curva", "curva3": "curva", "diamante": "curva", "caida": "curva", "vuelo": "vuelo", "titulo": "cuesta"}.get(que, que)); mod.monta(que); print("escena", round(time.time() - t, 1), "s", len(bpy.data.objects), "objetos", flush=True)
s = bpy.context.scene; r = s.render; r.engine = "CYCLES"; r.fps = FPS; c = s.cycles; c.samples = int(op["mu"]); c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = s.get("rebotes", 10); c.transmission_bounces = s.get("rebotes", 8); c.transparent_max_bounces = s.get("capas", 24); c.diffuse_bounces = 3; c.glossy_bounces = 4; c.volume_bounces = 1; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True
if op["cpu"]: c.device = "CPU"
else:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    c.device = "GPU"; c.denoising_use_gpu = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, int(op["esc"]); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, 132 / 1080, 948 / 1080; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.use_persistent_data = modo == "video"; r.film_transparent = False; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "16"
d = OUT / op["dir"]; d.mkdir(parents=True, exist_ok=True); import math; from comun import DATOS; pl = DATOS["planos"][que]["t"]; ts = ts or pl; paso = int(op.get("paso", 1)); fr = [round(x * FPS) for x in ts] if modo == "fotos" else range(math.ceil(ts[0] * FPS - 1e-6), math.ceil(ts[1] * FPS - 1e-6), paso); q = {**getattr(mod, "REVELADO", {}), **({"vin": .12, "grano": 0} if modo == "video" else {})}
for f in fr:
    o = d / f"{que}-{f:05d}"
    if modo == "video" and (o.with_suffix(".png").exists() or f < 105): continue  # hasta el 3,5 la pantalla está en negro
    t = time.time(); s.frame_set(f); r.filepath = str(o) + ".exr"; bpy.ops.render.render(write_still=True); b = oiio.ImageBuf(str(o) + ".exr"); x = b.get_pixels(oiio.FLOAT); y = acabado.revela(x, sem=f, **q); e = oiio.ImageBuf(oiio.ImageSpec(y.shape[1], y.shape[0], 3, oiio.UINT8)); e.set_pixels(oiio.ROI(), y); e.write(str(o) + ".png"); Path(str(o) + ".exr").unlink() if modo == "video" else None; print("foto", f, round(time.time() - t, 1), "s", x.shape, flush=True)
