"""La season de Nacho: el haz sube con su elo real (curva1, curva2, curva3), el Diamante por encima de las nubes (diamante) y la caída (caida)."""
import math
import random

import bpy
import numpy as np
from mathutils import Vector

import lago
from comun import *

def sitios_bosque(r, n, zona, cerca, ok=lambda x, z: True):
    si = []; v = 0
    while len(si) < n and v < n * 60:
        v += 1; x, z = r.uniform(*zona[0]), r.uniform(*zona[1]); d = math.hypot(x, z)
        if d < 50 or not ok(x, z) or min(math.hypot(x - p[0], z - p[1]) for p in cerca) < 14: continue
        h = float(altura(x, z)); g = max(abs(float(altura(x + 2, z)) - h), abs(float(altura(x, z + 2)) - h)) / 2
        if g > .85 or h > 92 or r.random() < h / 120: continue
        si.append((x, z, r.uniform(.7, 1.5)))
    return si
def monte(plano, n=1500, zona=((-230, 230), (-300, 90)), fuerza=(1.8, 4.6), libre=lambda x, z: True, giro=0., relleno=1.1):
    """montañas, bosque y lago con sus losas, para los planos aéreos"""
    T0, T1 = tiempos(plano); lago.T0, lago.T1 = T0, T1; limpia(); al = plano == "diamante"; AIRE.update(lejos=780., bajo=40., densidad=.40, color=(.040, .092, .205) if al else (.096, .204, .396), suelo=-2.); cielo(fuerza[0], (.040, .092, .205) if al else (.080, .170, .330), (.010, .030, .105), 1.2, giro); sol(fuerza[1], (.50, .72, 1.), 1.); sol(relleno, (.36, .64, 1.), 12., B(-.6, .6, .5).normalized()); nv = nieve_mat(); te = terreno_mat(); ro = roca_mat(); hi = lago.hielo_mat(); lago.relieves(te, nv); lago.lago(); r = random.Random(12)
    for i, d in enumerate(DATOS["losas"]):
        if i == 3: continue
        b = pon(f"losa{i}", lago.cristal(4.3, 2.4, 8.4, 11 + i), B(d["x"], 0, d["z"]), 0, .035); b.data.materials.append(hi); lago.cartel(OUT / f"emblema-{d['r']}.png", 2.95, (0, -1.20, 4.45), lago.COLOR[d["r"]], f"emb{i}", b, 0, 2.2, .10)
    ti = [abeto(s, 9., mats_abeto() if s == 0 else [bpy.data.materials["aguja"], bpy.data.materials["tronco"], nv]) for s in range(5)]; ca = [(c[1], c[3]) for c in DATOS["planos"][plano]["cam"][::15]]; bosque(ti, sitios_bosque(r, n, zona, ca, libre)); return hi, nv, ro, r
def mar_de_nubes(r, y=208, n=420, centro=(20, -150), radio=430, hueco=None, tam=(30, 74), claras=False):
    s = []
    for k in range(n):
        d = radio * math.sqrt(r.random()); a = r.uniform(0, 6.28); x, z = centro[0] + math.cos(a) * d, centro[1] + math.sin(a) * d
        if hueco and math.hypot(x - hueco[0], z - hueco[1]) < hueco[2]: continue
        s.append((x, y + r.uniform(-14, 9) + math.sin(a * 3 + d * .03) * 6, z, r.uniform(*tam) * mix(.8, 1.35, d / radio)))
    nubes(s, *((.34, .50, .86), (.040, .085, .22)) if claras else ((.20, .31, .56), (.022, .050, .145)), foco=B(*DATOS["joya"]))
def monta(plano):
    T0, T1 = tiempos(plano); hi, nv, ro, r = monte(plano, *((1500,) if plano != "diamante" else (0,))); baja = plano == "caida"; pu = [p for p in DATOS["punta"] if p[1] == int(baja) and T0 - .05 <= p[0] / FPS <= T1 + .05]
    J = Vector(B(*DATOS["joya"]))
    if plano != "diamante":
        co = (1., .070, .016) if baja else (.14, .50, 1.); haz("curva", DATOS["bajada" if baja else "subida"], co, .75, [(p[0] / FPS, p[2]) for p in pu], 11., (1., .62, .42) if baja else (.80, .93, 1.), True, T0, T1, 3.6, antes=[(DATOS["bajada"][0][0], mix(J.z - 12, DATOS["bajada"][0][1], (q / 24) ** 1.6), mix(-J.y, DATOS["bajada"][0][2], 1 - (1 - q / 24) ** 2.4)) for q in range(24)] if baja else (), aura=2.2 if baja else 1.4); l = punto((0, 0, 0), (1., .24, .08) if baja else (.30, .62, 1.), 0, 3., "punta"); l.visible_glossy = False; c = pon("cabeza", None); ic = _ico_(3); me = bpy.data.meshes.new("cabeza"); me.from_pydata((ic[0] * (1.5 if baja else 1.25)).tolist(), [], ic[1]); me.materials.append(luz_mat("cabeza", (1., .55, .30) if baja else (.65, .86, 1.), 26., False)); o = pon("cabeza-m", me)
        for p in pu:
            f = p[0]; q = B(*p[3:6]); l.location = q + Vector((0, 0, 1)); o.location = q; e = 1 + .10 * math.sin(f * 2.7) * math.sin(f * 1.3); o.scale = (e, e, e); l.data.energy = (340000 if plano != "curva3" else 26000) * e * e; [x.keyframe_insert(k, frame=f) for x, k in ((l, "location"), (o, "location"), (o, "scale"))]; l.data.keyframe_insert("energy", frame=f)
        for x in (l, o): curva_lineal(x)
    if plano in ("curva3", "diamante", "caida"):
        mar_de_nubes(r, 208, 380 if plano != "diamante" else 620, (20, -150), 420 if plano != "diamante" else 620, (42, -158, 92) if plano == "curva3" else None, claras=plano == "diamante"); o, v = emblema("diamond", 64, .020, .5); o.location = J; no = tiempos("diamante")[0]
        for f in range(round(F(T0)) - 1, round(F(T1)) + 2, 2): t = f / FPS; ya = t >= no; o.scale = [1 + (.16 * math.exp(-(t - no) * 4) if ya else 0)] * 3; o.rotation_euler = (.05 + (-.3 * min(1, (t - T0) / 2) if baja else 0), 0, math.sin((t - 59) * .3) * .34); v.default_value = .22 if baja else (.42 + 1.5 * math.exp(-(t - no) * 2.6)) if ya else .30; o.keyframe_insert("scale", frame=f); o.keyframe_insert("rotation_euler", frame=f); v.keyframe_insert("default_value", frame=f)
        rayos(J, T0, T1, .30 if baja else .50 if plano == "diamante" else .45); l = punto(J + Vector((0, -46, 6)), (.55, .76, 1.), 0, 14., "frente"); l2 = punto(J + Vector((0, 30, 0)), (.30, .55, 1.), 0, 20., "contra")
        for t, w in ((T0, 2.6e6 if plano == "diamante" else 3e5), (T0 + .9, 9e5 if plano == "diamante" else 3e5)): l.data.energy = w; l2.data.energy = w * .8; l.data.keyframe_insert("energy", frame=F(t)); l2.data.keyframe_insert("energy", frame=F(t))
        l.visible_glossy = l2.visible_glossy = False
        if plano == "diamante": destellos(J, r, T0, T1)
    c = DATOS["planos"][plano]["cam"]; m = c[len(c) // 2]; v = (6., -2.5, -4.) if plano == "curva1" else (4, -2, -6) if not baja else (3., -2., 26.); nevada(B(m[1], m[2], m[3]), (260, 260, 200) if not baja else (200, 200, 420), 22000, v, T0, T1, (.03, .09), .45); nubes_a_camara(camara(plano))
def _ico_(n):
    import comun; return comun._ico(n)
def rayos(J, T0, T1, f):
    """abanico de luz detrás del emblema"""
    m = Nodos("rayos"); x, _, z = m("SeparateXYZ", {0: m("TexCoord").outputs[3]}).outputs[:3]; T = m("Value"); t = T.outputs[0]; anima(t, [(T0 - 1, T0 - 1), (T1 + 1, T1 + 1)]); curva_lineal(m.a); d = m.mat_("DIVIDE", m.mat_("SQRT", m.mat_("ADD", m.mat_("POWER", x, 2.), m.mat_("POWER", z, 2.))), 150.); a = m.mat_("ARCTAN2", z, x); s = m.ruido(1.5, 2, .5, m("CombineXYZ", {0: m.mat_("COSINE", a), 1: m.mat_("SINE", a), 2: 0.}), w=m.mat_("MULTIPLY", t, .16)); s2 = m.ruido(5., 2, .5, m("CombineXYZ", {0: m.mat_("COSINE", a), 1: m.mat_("SINE", a), 2: 4.}), w=m.mat_("MULTIPLY", t, -.10)); k = m.mat_("MULTIPLY", m.mat_("MULTIPLY", m.mat_("POWER", m.rango(d, 1., .0), 1.7), m.rango(z, -84., -44.)), m.mat_("ADD", .10, m.mat_("MULTIPLY", m.rango(s, .42, .70), m.rango(s2, .30, .70, .25, 1.))))
    me = bpy.data.meshes.new("rayos"); me.from_pydata([(-150, 0, -150), (150, 0, -150), (150, 0, 150), (-150, 0, 150)], [], [(0, 1, 2, 3)]); me.materials.append(m.fin(m("AddShader", {0: m("BsdfTransparent"), 1: m("Emission", {0: (.24, .52, 1.), 1: m.mat_("MULTIPLY", k, 1.7 * f)})}), niebla=False)); o = pon("rayos", me, J + Vector((0, 9, 0))); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
def destellos(J, r, T0, T1):
    M = luz_mat("destello", (.72, .88, 1.), 40., False); ic = _ico_(0); me = bpy.data.meshes.new("destello"); me.from_pydata((ic[0] * .16).tolist(), [], ic[1]); me.materials.append(M)
    for k in range(260):
        d = Vector((r.gauss(0, 1), r.gauss(0, .5), r.gauss(0, .8))).normalized(); o = pon("de", me); a, z = r.uniform(18, 34), r.uniform(48, 95)
        for q in range(7): u = q / 6; o.location = J + d * mix(a, z, 1 - (1 - u) ** 2.6) + Vector((0, 0, -6 * u * u)); e = max(.001, (1 - u) ** .8 * r.uniform(.5, 1.5)); o.scale = (e, e, e); o.keyframe_insert("location", frame=F(T0 - .03 + u * 3.6)); o.keyframe_insert("scale", frame=F(T0 - .03 + u * 3.6))
