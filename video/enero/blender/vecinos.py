"""Los vecinos del pueblo: los campeones del grupo, con su skin, haciendo vida entre las casas (0:12,1-0:17,3).
Los modelos salen del juego instalado con hornea_pue.py (cada uno en bucle, en <DATOS>/<nombre>.pc2, .npz y -cN.png); aquí solo se colocan.
Se activa con la variable VECINOS=<carpeta de esos datos> al sacar el plano del pueblo."""
import math
import os
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

from comun import *

DAT = Path(os.environ.get("VECINOS") or Path(__file__).resolve().parent.parent / "vecinos2").resolve()

def material(n, j, brillo=0., rug=.62, propio=0., t0=13.4):
    """textura del juego tal cual; brillo = lo que ya brilla en el juego (ojos, gemas); propio = un punto de luz propia para que se lea de noche"""
    m = Nodos(f"vecino-{n}{j}"); t = m("TexImage", interpolation="Cubic"); t.image = bpy.data.images.load(str(DAT / f"{n}-c{j}.png"), check_existing=True); g = m("TexImage"); g.image = bpy.data.images.load(str(DAT / f"{n}-g{j}.png"), check_existing=True); g.image.colorspace_settings.name = "Non-Color"
    V = m("Value"); anima(V.outputs[0], [(12.1, .12), (t0, .12), (t0 + .3, 1.)]); curva_lineal(m.a)  # a oscuras apenas se adivina
    s = m("BsdfPrincipled", {"Base Color": t.outputs[0], "Roughness": rug, "Specular IOR Level": .35, "Sheen Weight": .12, "Emission Color": t.outputs[0], "Emission Strength": m.mat_("MULTIPLY", V.outputs[0], m.mat_("ADD", propio, m.mat_("MULTIPLY", g.outputs[0], brillo)))}); return m.fin(s)
def modelo(n, brillo=0., rug=.62, propio=0.):
    d = np.load(DAT / f"{n}.npz"); me = bpy.data.meshes.new(n); me.from_pydata(d["V0"].tolist(), [], d["F"].tolist()); me.polygons.foreach_set("material_index", d["M"].astype(np.int32)); u = me.uv_layers.new(); uv = d["uv"].copy(); uv[:, 1] = 1 - uv[:, 1]; u.data.foreach_set("uv", uv.astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    for j in range(int(d["M"].max()) + 1): me.materials.append(material(n, j, brillo, rug, propio))
    co = bpy.data.collections.new(f"vecino-{n}"); bpy.context.scene.collection.children.link(co); o = pon(n, me, col=co); c = o.modifiers.new("bucle", "MESH_CACHE"); c.cache_format = "PC2"; c.filepath = str(DAT / f"{n}.pc2"); c.time_mode = "FRAME"; c.play_mode = "SCENE"; c.frame_start = 360.; c.interpolation = "LINEAR"; q = o.modifiers.new("s", "SUBSURF"); q.levels = 0; q.render_levels = 1; o["col"] = co.name
    return o
class Sitio:
    """sitios relativos a una casa (a lo ancho, a lo largo; la fachada en -Y) o al abeto, apoyados en lo que haya debajo"""
    def __init__(s): bpy.context.view_layer.update(); s.dg = bpy.context.evaluated_depsgraph_get()
    def casa(s, i, x, y): o = bpy.data.objects[f"casa{i}"]; return (o.matrix_world @ Vector((x, y, 0))).xy
    def apoyo(s, p, sobre=None, alto=60.):
        if sobre == "t-pueblo":  # la nieve del suelo, sin lo que haya encima
            o = bpy.data.objects["t-pueblo"]; m = o.matrix_world; i = m.inverted(); ok, h, *_ = o.ray_cast(i @ Vector((p[0], p[1], 200.)), Vector((0, 0, -1))); return m @ h if ok else None
        q = Vector((p[0], p[1], alto))
        for _ in range(60):
            ok, h, no, _, o, _ = bpy.context.scene.ray_cast(s.dg, q, (0, 0, -1))
            if not ok: return None
            if (o.name.startswith(sobre) if sobre else o.name.startswith(("casa", "t-pueblo"))): return h
            q = h - Vector((0, 0, .02))
    def rayo(s, f, px, py):
        """punto y dirección de la cámara por un píxel (de 1920x816) en un fotograma"""
        sc = bpy.context.scene; sc.frame_set(f); c = sc.camera; m = c.matrix_world.copy(); t = 12 / c.data.lens; v = Vector(((px - 960) / 540 * t, (540 - (py + 132)) / 540 * t, -1)); return m.translation.copy(), m.to_3x3() @ v
    def pixel(s, f, px, py, sobre=("t-pueblo",)):
        p, d = s.rayo(f, px, py); q = p.copy()
        for _ in range(80):
            ok, h, no, _, o, _ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), q, d)
            if not ok: raise ValueError((f, px, py))
            if o.name.startswith(sobre): return h
            q = h + d * .001
    def aire(s, f, px, py, dist): p, d = s.rayo(f, px, py); return p + d * dist
def mira(o, p, a=0.): d = Vector(p).xy - o.location.xy; return math.atan2(d.x, -d.y) + math.radians(a)
def lampara(p, t, w, color=(1., .52, .20), radio=.25, nombre="calor"):
    """luz pequeña que se enciende con las del pueblo"""
    l = punto(p, color, 0, radio, nombre); [(setattr(l.data, "energy", v), l.data.keyframe_insert("energy", frame=F(s))) for s, v in ((T[0], 0), (t, 0), (t + .28, w))]; return l
T = (12.1, 17.3)
def coloca(o, p, esc, yaw=0., hunde=0.): o.scale = (esc,) * 3; o.location = Vector((p[0], p[1], p[2] - hunde)); o.rotation_euler = (0, 0, yaw)
def foco(o, t, w, cam, alto, color=(1., .62, .32), dist=5.5, lado=1.6, sigue=False):
    """la luz cálida de las casas que le da a cada uno desde el lado de la cámara; solo le ilumina a él, para no manchar la nieve"""
    p = o.location; d = (Vector(cam) - p); d.z = 0; d.normalize(); n = Vector((-d.y, d.x, 0)); l = lampara(p + d * dist + n * lado + Vector((0, 0, alto)), t, w, color, .7, "foco"); l.light_linking.receiver_collection = bpy.data.collections[o["col"]]
    if sigue: l.location = l.location - p; k = l.constraints.new("COPY_LOCATION"); k.target = o; k.use_offset = True
    return l
def anda(o, S, puntos, f0, vel, pasos=(360, 522), alto=.03):
    """recorre unos puntos del suelo a velocidad constante (metros por fotograma, la de la zancada) y pasa por el primero en f0"""
    P = np.array([p[:2] for p in puntos]); n = len(P); X = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); C = []
    for i in range(n - 1):
        a, b, c, d = X[i:i + 4]
        for t in np.linspace(0, 1, 24, endpoint=False): C.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    C = np.array(C + [P[-1]]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    def en(s):
        if s < 0: return C[0] + (C[0] - C[1]) / L[1] * -s
        if s > L[-1]: return C[-1] + (C[-1] - C[-2]) / (L[-1] - L[-2]) * (s - L[-1])
        return np.array([np.interp(s, L, C[:, 0]), np.interp(s, L, C[:, 1])])
    ant = None
    for f in range(pasos[0], pasos[1] + 1, 2):
        s = (f - f0) * vel; p = en(s); d = en(s + .5) - en(s - .5); h = S.apoyo(p, "t-pueblo"); yaw = math.atan2(d[0], -d[1])
        if ant is not None: yaw = ant + (yaw - ant + math.pi) % (2 * math.pi) - math.pi
        ant = yaw; o.location = (p[0], p[1], h.z - alto); o.rotation_euler = (0, 0, yaw); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    curva_lineal(o)
def monta():
    """vecinos en un momento cualquiera: cada uno a lo suyo por las calles, nadie en los tejados"""
    s = bpy.context.scene; S = Sitio(); cam = s.camera; pc = lambda f: (s.frame_set(f), cam.matrix_world.translation.copy())[1]; C1, C2 = pc(438), pc(465); Q = {}; BL = (1., .78, .58); px = lambda f, *q: [S.pixel(f, *p) for p in q]
    def camina(n, puntos, f0, esc, paso_, t, w, C=C1, **k):  # paso_ = avance de la animación por fotograma, ya con su ritmo
        o = Q[n] = modelo(n, **k); o.scale = (esc,) * 3; anda(o, S, puntos, f0, paso_ * esc); s.frame_set(440); foco(o, t, w, C, 3., BL, sigue=True)
    def quieto(n, p, esc, giro, t, w, C=C1, hacia=None, **k): o = Q[n] = modelo(n, **k); coloca(o, p, esc, hunde=.05); o.rotation_euler[2] = mira(o, hacia or C, giro); foco(o, t, w, C, 3., BL)
    # recorridos en metros del mapa (mapa.py), comprobados sin choques con colision.py
    camina("vaca", [(159.6, -25.5), (160.7, -28.6), (163.2, -31.1), (167.2, -32.5), (172.2, -34.9), (175.6, -36.3), (179.2, -36.0), (182.2, -39.0)], 345, 1.85, .0812 * .8, 13.05, 2000)
    camina("jinx", [(161.8, -70.0), (167.0, -69.4), (171.2, -67.4), (174.6, -68.0), (177.5, -69.0), (181.5, -67.8)], 344, 1.65, .1303 * .6, 13.05, 1700, brillo=2.5, propio=.04)
    camina("thresh", [(181.1, -46.2), (184.2, -48.6), (187.4, -50.9), (190.6, -53.4)], 363, 1.65, .1026 * .4, 13.6, 1500, brillo=5.)
    camina("fizz", [(194.6, -28.9), (194.5, -31.6), (197.3, -33.4), (197.9, -36.6), (199.6, -39.0), (201.5, -40.2)], 363, 1.6, .042 * 1.7, 13.2, 1700, brillo=9., propio=.10)
    camina("abeja", [(165.6, -46.9), (166.4, -48.2), (167.4, -49.4)], 363, 1.65, .013, 13.5, 800, brillo=4.)
    quieto("diana", S.apoyo((177.1, -39.0), "t-pueblo"), 1.65, 0, 13.7, 1000, C2, hacia=B(GRID["pueblo"][0], 0, GRID["pueblo"][1]), brillo=2.5)
    p = S.apoyo((192.3, -25.1), "t-pueblo"); quieto("braum", p, 1.75, 10, 13.2, 3000); lampara(p + Vector((1.2, -2.4, 3.)), 13.2, 380)  # junto a la puerta, con su luz
    quieto("teemo", S.apoyo((184.2, -52.5), "t-pueblo"), 1.6, 15, 13.45, 900)
    # el juguete gigante, detrás de las casas, ruge al abeto
    o = Q["cho"] = modelo("cho", 0., .75); p = S.apoyo((151.0, -45.25), "t-pueblo"); coloca(o, p, 4.9); o.rotation_euler[2] = mira(o, C1, 25); z = p.z - .4
    o.location.z = z  # quieto en su sitio desde el principio: a oscuras apenas se adivina y se le descubre al encenderse las casas
    foco(o, 13.6, 10000, C1, 13., dist=17, lado=4.)
    # Heimerdinger cruza volando, colgado del dragón: por detrás del tejado, sobre el abeto y se va por delante de la aurora
    o = Q["heimer"] = modelo("heimer"); o.scale = (1.75,) * 3
    for f, x, y, d in ((396, 1900, 420, 40.), (426, 1790, 330, 36.), (447, 1700, 170, 32.), (465, 1360, 120, 27.), (483, 830, 250, 23.), (498, 430, 400, 19.5), (518, 60, 420, 17.)): o.location = S.aire(f, x, y, d) - Vector((0, 0, 3.4)); o.rotation_euler[2] = mira(o, cam.matrix_world.translation, 25 if f < 480 else -20); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    s.frame_set(460); foco(o, 13.3, 1100, pc(470), 4.5, (1., .74, .50), sigue=True)
    s.frame_set(363); return Q
