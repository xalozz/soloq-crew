"""0:00-0:12,1 · Vuelo rasante entre montañas nevadas hasta que se abre el valle: el pueblo a oscuras y, al fondo, el lago con sus ocho fuegos."""
import math
import random

import bpy
import numpy as np
from mathutils import Vector

import lago
import pueblo
from comun import *

def monta(plano="vuelo"):
    T0, T1 = tiempos(plano); lago.T0, lago.T1 = T0, T1; limpia(); AIRE.update(lejos=620., bajo=60., densidad=.42, color=(.080, .175, .345), suelo=0.); cielo(3.0, (.125, .26, .50), (.012, .036, .12), 1.35, 1.6); sol(7.5, (.52, .74, 1.), .8); sol(1.5, (.36, .60, 1.), 10., B(-.85, .42, .30).normalized()); nv = nieve_mat(); te = terreno_mat(); ro = roca_mat(); hi = lago.hielo_mat(); r = random.Random(33)
    for n in ("lago", "pueblo", "grande"):
        cx, cz, l, k = GRID[n]; s = np.linspace(-.5, .5, k) * l; X, Z = np.meshgrid(cx + s, cz + s); H = cuadricula(n).astype(float).copy(); q = None
        if n == "lago": R = np.hypot(X, Z); H[R < 36] = -.6; q = (np.abs(X - 175) < 94) & (np.abs(Z - 45) < 94)
        if n == "grande": H -= .2; q = ((np.abs(X) < 73) & (np.abs(Z) < 73)) | ((np.abs(X - 175) < 93) & (np.abs(Z - 45) < 93))
        malla_grid(f"t-{n}", X, -Z, H, te if n == "grande" else (bpy.data.materials.get("suelo") or nieve_mat("suelo", roca=True)), q)
    lago.lago(); mt = pueblo.mats(); pueblo.T0 = T0; si = pueblo.caserio(mt, random.Random(21), lambda k: -3. if k < .14 else 400., [(c[1], c[3]) for c in DATOS["planos"]["pueblo"]["cam"]], None); fu = luz_mat("lumbre", (1., .34, .06), 60., False); ic = _ico_(2)
    for i, d in enumerate(DATOS["losas"]):
        b = pon(f"losa{i}", lago.cristal(4.3, 2.4, 8.4, 11 + i), B(d["x"], 0, d["z"]), 0, .035); b.data.materials.append(hi); M = Malla(); M.mete(ic[0] * np.array([.42, .42, 1.0]) + np.array([0, 0, 2.1]), ic[1]); o = M.objeto("lumbre", [fu], pos=B(d["x"], 0, d["z"] + 4.6)); l = punto(B(d["x"], 2.4, d["z"] + 5.4), (1., .40, .10), 1500, .4)
        for f in range(round(F(T0)) - 1, round(F(T1)) + 2, 3): e = .85 + .3 * math.sin(f * .9 + i * 3) * math.sin(f * .37 + i); o.scale = (1, 1, e); l.data.energy = 1500 * e; o.keyframe_insert("scale", frame=f); l.data.keyframe_insert("energy", frame=f)
    ti = [abeto(s, 9., mats_abeto() if s == 0 else [bpy.data.materials["aguja"], bpy.data.materials["tronco"], nv]) for s in range(5)]; ca = [(c[1], c[3]) for c in DATOS["planos"][plano]["cam"][::12]]; bo = []; v = 0
    while len(bo) < 5200 and v < 90000:
        v += 1; x, z = r.uniform(-190, 480), r.uniform(-260, 470); h = float(altura(x, z)); g = max(abs(float(altura(x + 2, z)) - h), abs(float(altura(x, z + 2)) - h)) / 2
        if g > .9 or h > 86 or math.hypot(x, z) < 50 or math.hypot(x - 175, z - 45) < 66 or min(math.hypot(x - p[0], z - p[1]) for p in ca) < 9 or r.random() < h / 150: continue
        bo.append((x, z, r.uniform(.7, 1.5)))
    bosque(ti, bo); c = DATOS["planos"][plano]["cam"]; m = c[len(c) // 2]; nevada(B(m[1], m[2], m[3]), (380, 420, 200), 60000, (5., -2.4, -3.4), T0, T1, (.02, .065), .40); camara(plano)
def _ico_(n):
    import comun; return comun._ico(n)
