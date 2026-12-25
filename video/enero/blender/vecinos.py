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

DAT = Path(os.environ.get("VECINOS") or Path(__file__).resolve().parent.parent / "vecinos").resolve()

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
def monta():
    s = bpy.context.scene; S = Sitio(); cam = s.camera; pc = lambda f: (s.frame_set(f), cam.matrix_world.translation.copy())[1]; C1, C2 = pc(438), pc(468); Q = {}
    # Vacalistar baila en el claro y Braum hace el molinillo junto a su escudo
    o = Q["vaca"] = modelo("vaca"); p = S.pixel(438, 405, 705); coloca(o, p, 2.5, hunde=.08); o.rotation_euler[2] = mira(o, C1, 6); foco(o, 13.05, 2200, C1, 2.6, (1., .74, .50), lado=.6)
    o = Q["braum"] = modelo("braum"); p = S.pixel(445, 225, 650); coloca(o, p, 2.2, hunde=.05); o.rotation_euler[2] = mira(o, C1, -20); foco(o, 13.3, 1400, C1, 3., (1., .74, .50))
    # Jinx baila en la cumbrera con el lanzacohetes al hombro
    o = Q["jinx"] = modelo("jinx", 2.5); p = S.apoyo(S.casa(0, 0, .4), "casa0"); coloca(o, p, 2.2, hunde=.12); o.rotation_euler[2] = mira(o, C2, 10); foco(o, 13.75, 1100, C2, 3.5, (1., .72, .48))
    # Mielzahar baila junto al abeto
    o = Q["abeja"] = modelo("abeja", 4.); p = S.pixel(452, 650, 640); coloca(o, p, 2.5, hunde=2.35); o.rotation_euler[2] = mira(o, C1, 10); foco(o, 13.5, 800, C1, 4.)
    # Thresh pasea por la calle con su máscara
    o = Q["thresh"] = modelo("thresh", 5.); a, b = S.pixel(420, 1085, 440), S.pixel(465, 1225, 700); o.scale = (2.15,) * 3
    for f in range(360, 523, 6): k = (f - 400) / 80; q = a.lerp(b, k); h = S.apoyo(q.xy, "t-pueblo"); o.location = Vector((q.x, q.y, h.z - .75)); o.rotation_euler[2] = mira(o, C1, 14); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    curva_lineal(o); s.frame_set(440); foco(o, 13.6, 1900, C1, 3.4, (1., .80, .66), sigue=True)
    # Fizz del Vacío baila en la cumbrera del tejado grande
    o = Q["fizz"] = modelo("fizz", 9., .5, .10); p = S.apoyo(S.casa(2, 0, 1.0), "casa2"); coloca(o, p, 2.7, hunde=.12); o.rotation_euler[2] = mira(o, C1, 10); foco(o, 13.2, 2600, C1, 2.6, (1., .80, .70), lado=.8)
    # Teemo, en el tejado de delante
    o = Q["teemo"] = modelo("teemo"); p = S.apoyo(S.casa(7, 0, -1.2), "casa7"); coloca(o, p, 1.9, hunde=.05); o.rotation_euler[2] = mira(o, pc(415), 8); foco(o, 13.0, 700, pc(415), 3.)
    # el juguete gigante se asoma por detrás de las casas en cuanto se encienden
    o = Q["cho"] = modelo("cho", 0., .75); p = S.apoyo((151.5, -44.5), "t-pueblo"); coloca(o, p, 4.9); o.rotation_euler[2] = mira(o, C1, 4); z = p.z - .4
    for t, h in ((12.1, -13.), (13.55, -13.), (14.05, -6.5), (14.35, -6.8), (14.75, 0.), (17.4, 0.)): o.location.z = z + h; o.keyframe_insert("location", frame=F(t))
    o.location.z = z; foco(o, 13.6, 10000, C1, 13., dist=17, lado=4.)
    # Diana, en la cumbrera de enfrente, levanta el eclipse
    o = Q["diana"] = modelo("diana", 2.5); p = S.apoyo(S.casa(5, 0, -2.6), "casa5"); coloca(o, p, 2.7, hunde=.1); o.rotation_euler[2] = mira(o, C2); foco(o, 13.9, 1300, C2, 3., (1., .84, .78)); lampara(p + Vector((.6, -1.6, 3.4)), 13.9, 60, (1., .20, .09), .3)
    # Heimerdinger cruza volando, colgado del dragón: por detrás del tejado, sobre el abeto y se va por delante de la aurora
    o = Q["heimer"] = modelo("heimer"); o.scale = (1.75,) * 3
    for f, x, y, d in ((396, 1900, 420, 40.), (426, 1790, 330, 36.), (447, 1700, 170, 32.), (465, 1360, 120, 27.), (483, 830, 250, 23.), (498, 430, 400, 19.5), (518, 60, 420, 17.)): o.location = S.aire(f, x, y, d) - Vector((0, 0, 3.4)); o.rotation_euler[2] = mira(o, cam.matrix_world.translation, 25 if f < 480 else -20); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    s.frame_set(460); foco(o, 13.3, 1100, pc(470), 4.5, (1., .74, .50), sigue=True)
    s.frame_set(363); return Q
