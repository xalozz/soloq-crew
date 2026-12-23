"""1:54,8-2:12 · El título sobre la montaña y, al pie de la cuesta, ocho viajeros con antorcha que empiezan a subir."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import curva
import lago
from comun import *

CAPAS = [(.030, .180, .420), (.420, .060, .030), (.030, .240, .190), (.110, .080, .340), (.440, .220, .040), (.330, .330, .360), (.340, .040, .140), (.060, .130, .110)]
def viajero(i, mats):
    """capa con pliegues, cuello de pelo, capucha, macuto y bastón con llama"""
    r = random.Random(90 + i); np.random.seed(90 + i); M = Malla(); n = 22; a = np.arange(n) / n * 2 * math.pi; al = r.uniform(1.62, 1.92); an = r.uniform(.92, 1.10); V = []
    for k, (z, ra) in enumerate(((0., .50), (.18, .49), (.45, .43), (.75, .36), (1.0, .33), (1.18, .29), (1.30, .20))): pl = 1 + np.cos(a * 7 + i) * .09 * (1 - z / 1.3) + np.cos(a * 3 + i * 2) * .05 * (1 - z / 1.3); V.append(np.stack([np.cos(a) * ra * pl * an, np.sin(a) * ra * pl * an * .82, np.full(n, z * al / 1.7) + (np.cos(a * 5 + i) * .03 if k == 0 else 0)], 1))
    M.mete(np.concatenate(V), [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(6) for j in range(n)] + [tuple(range(6 * n, 7 * n))], 0, .4); e = al / 1.7
    for k in range(26): b = k / 26 * 6.283; M.piedra((math.cos(b) * .25 * an, math.sin(b) * .20 * an, 1.24 * e + math.sin(b) * .03), (.20, .17, .17), 1, sem=k)
    M.torno((0, .02, 1.26 * e), [(.20, 0), (.235, .10), (.225, .22), (.15, .34), (.04, .43)], 12, 0, tono=.6); M.cuerno([(0, .02, 1.66 * e), (0, -.10, 1.76 * e), (0, -.20, 1.72 * e)], [.06, .04, .01], 6, 0, .6); M.piedra((0, -.34, .98 * e), (.46, .26, .52), 2); M.cuerno([(-.24, -.36, 1.27 * e), (.24, -.36, 1.27 * e)], [.09, .09], 8, 3)
    for s in (-1, 1): M.piedra((s * .14, .06, .03), (.20, .36, .16), 2)
    M.cuerno([(.22, .04, 1.10 * e), (.42, .16, 1.00 * e), (.52, .30, 1.12 * e)], [.10, .085, .06], 7, 0, .5); M.cuerno([(.53, .31, .25), (.54, .33, 2.02 * e)], [.026, .030], 6, 4); M.torno((.54, .33, 1.98 * e), [(.05, 0), (.10, .06), (.09, .15), (.04, .16)], 7, 5)
    return M.objeto(f"viajero{i}", mats, .008, seg=1), Vector((.54, .33, 2.16 * e))
def llamita(m1, m2):
    M = Malla(); M.torno((0, 0, 0), [(.03, 0), (.10, .07), (.105, .16), (.07, .30), (.03, .44), (.004, .54)], 9, 0, tapa=False); M.torno((0, 0, .03), [(.02, 0), (.055, .05), (.055, .12), (.03, .22), (.004, .32)], 8, 1, tapa=False); o = M.objeto("llamita", [m1, m2], liso=True); o.hide_render = True; return o.data
def despejado(x, z):
    """ni un abeto sobre la senda ni entre la cámara y los viajeros"""
    if min((x - q[0]) ** 2 + (z - q[2]) ** 2 for q in DATOS["senda"][::12]) < 64: return False
    for c in DATOS["planos"]["cuesta"]["cam"][::20]:
        ax, az = c[1], c[3]; bx, bz = 9., -86.; dx, dz = bx - ax, bz - az; l2 = dx * dx + dz * dz; u = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / l2))
        if math.hypot(x - ax - u * dx, z - az - u * dz) < 7 + 5 * u: return False
    return True
def monta(plano):
    T0, T1 = tiempos(plano); hi, nv, ro, r = curva.monte(plano, 2600, ((-260, 260), (-330, 160)), (2.6, 5.4), despejado if plano == "cuesta" else lambda x, z: True, 1.0, 1.7); w = bpy.context.scene.world; AU = w.node_tree.nodes["aurora"].outputs[0]
    if plano == "titulo": anima(AU, [(114.7, .3), (114.95, .8), (116.4, 3.2), (119., 3.0)])
    else: AU.default_value = 2.8
    caminantes(plano, T0, T1, nv, r); c = DATOS["planos"][plano]["cam"]
    for n0, m in ((0, c[len(c) // 4]), (1, c[-len(c) // 5])): nevada(B(m[1], m[2], m[3]), (90, 90, 70), 9000, (2.4, -.8, -1.8), T0, T1, (.012, .040), .40, 2, 5 + n0 * 7)
    camara(plano)
def farolillos(pts, claves, n=330):
    """las luces del camino: se prenden una a una detrás de los viajeros, más grandes cuanto más lejos para que se vean desde el valle"""
    r = np.random.RandomState(3); m = Nodos("farolillo"); K = m("Value"); anima(K.outputs[0], claves); at = m("Attribute", attribute_name="u").outputs[2]; v = m.rango(m.mat_("SUBTRACT", K.outputs[0], at), 0., .008); az = m("Attribute", attribute_name="azar").outputs[2]
    mat = m.fin(m("AddShader", {0: m("BsdfTransparent"), 1: m("Emission", {0: m.color(az, (1., .36, .07), (1., .60, .22)), 1: m.mat_("MULTIPLY", v, m.mat_("ADD", 12., m.mat_("MULTIPLY", az, 26.)))})}), niebla=False); u = np.sort(r.rand(n)) * .97 + .015; P = []
    for k in u: q = k * (len(pts) - 1); i = int(q); a, b = pts[i], pts[min(len(pts) - 1, i + 1)]; x, z = mix(a[0], b[0], q - i) + r.normal() * mix(.35, 1.5, k), mix(a[2], b[2], q - i) + r.normal() * mix(.35, 1.5, k); P.append(B(x, float(altura(x, z)) + mix(.35, 1.1, k), z)[:])
    az_ = r.rand(n); o = puntos("farolillos", P, np.interp(u, (0, .12, 1), (.05, .13, .42)) * (.6 + .8 * az_), mat); o.visible_shadow = False
    for nom, val in (("u", u), ("azar", az_)): at_ = o.data.attributes.new(nom, "FLOAT", "POINT"); at_.data.foreach_set("value", np.asarray(val, np.float32))
def caminantes(plano, T0, T1, nv, r):
    S = DATOS["senda"]; f1, f2 = luz_mat("fl1", (1., .26, .03), 16.), luz_mat("fl2", (1., .68, .26), 34.); me = llamita(f1, f2); pel, cue, ma, hi_ = pintado("pelo", ((.10, .085, .075), (.30, .26, .22), (.62, .57, .50)), .9, esc=6), pintado("cuero", ((.020, .012, .010), (.070, .040, .026), (.16, .10, .06)), .7), pintado("palo", ((.030, .018, .012), (.085, .050, .030), (.18, .11, .07)), .8, (6, 6, 1)), pintado("hierro2", ((.010, .012, .018), (.030, .034, .046), (.085, .090, .110)), .42, metal=.85)
    A = DATOS["andan"]; hue = []
    for i in range(8):
        c = CAPAS[i]; o, m = viajero(i, [pintado(f"capa{i}", (tuple(x * .30 for x in c), c, tuple(min(1, x * 1.8 + .02) for x in c)), .85, (1, 1, .3), 2.6), pel, cue, pintado(f"manta{i}", (tuple(x * .3 for x in CAPAS[(i + 3) % 8]), CAPAS[(i + 3) % 8], tuple(min(1, x * 1.6) for x in CAPAS[(i + 3) % 8])), .9), ma, hi_]); o.scale = (1.12,) * 3; fl = pon(f"llama{i}", me); fl.visible_shadow = False; l = punto((0, 0, 0), (1., .44, .13), 0, .10, f"antorcha{i}"); ante = None
        for a in A[::3] if plano == "cuesta" else [A[0]]:
            f = a[0] if plano == "cuesta" else round(F(T0)); t = a[0] / FPS; x, y, z = a[1 + i]; k = min(range(0, 60), key=lambda q: (S[q][0] - x) ** 2 + (S[q][2] - z) ** 2); d = Vector((S[k + 4][0] - S[max(0, k - 2)][0], -(S[k + 4][2] - S[max(0, k - 2)][2]), 0)).normalized(); gi = math.atan2(d.y, d.x) - math.pi / 2; pa = t > 124; pz = float(altura(x, z)) + .02; bo = abs(math.sin(t * 5 + i)) * (.07 if pa else .012); o.location = B(x, pz + bo, z); o.rotation_euler = (.10 if pa else .02, math.sin(t * 5 + i) * (.045 if pa else .012), gi); q = o.matrix_basis if 0 else Matrix.LocRotScale(o.location, o.rotation_euler, o.scale); p = q @ m; fl.location = p; fl.rotation_euler = (.12 * math.sin(t * 7 + i), .22 + .12 * math.sin(t * 9.3 + i * 2), t * 3 + i); e = 1.25 + .22 * math.sin(t * 17 + i * 3) * math.sin(t * 11 + i); fl.scale = (1.35, 1.35, e * 1.35); l.location = p + Vector((0, 0, .25)); l.data.energy = 210 * e
            for ob, ks in ((o, ("location", "rotation_euler")), (fl, ("location", "rotation_euler", "scale")), (l, ("location",))): [ob.keyframe_insert(k_, frame=f) for k_ in ks]
            l.data.keyframe_insert("energy", frame=f)
            if pa and (ante is None or (o.location - ante).length > .55): ante = o.location.copy(); hue.append((ante, gi, t))
    # el rastro de luz que sube hasta la cumbre y los faros que se prenden a su paso
    if plano != "cuesta": return
    su = lambda k: k ** 3 * (k * (k * 6 - 15) + 10); cl = [(123.6 + q / 24 * 6.6, -.05 + 1.10 * su(q / 24)) for q in range(25)]; pts = [(x, float(altura(x, z)) + .30, z) for x, _, z in S]; farolillos(pts, [(T0, -.05)] + cl)
    M = Malla(); M.cuerno([(0, 0, -.3), (0, 0, 2.6)], [.10, .08], 6, 0); M.torno((0, 0, 2.5), [(.10, 0), (.34, .12), (.44, .34), (.36, .34), (.1, .16)], 8, 1, tapa=False); M.cuerno([(.30, 0, 2.75), (.52, 0, 3.05), (.44, 0, 3.45)], [.06, .05, .01], 6, 0); M.cuerno([(-.30, 0, 2.75), (-.52, 0, 3.05), (-.44, 0, 3.45)], [.06, .05, .01], 6, 0); fa = M.objeto("faro", [ma, hi_], .01); fa.hide_render = True
    for j in range(22):
        k = int(60 + j / 21 * 820); x, _, z = S[k]; la = 1.8 if j % 2 else -1.8; x += la; e = mix(1., 3.4, j / 21); p = B(x, float(altura(x, z)), z); o = pon("faro", fa.data, p); o.scale = (e,) * 3; fl = pon("fuego-faro", me, p + Vector((0, 0, 2.75 * e))); t = next(tt for tt, v in cl if v >= k / 900) if any(v >= k / 900 for _, v in cl) else 130.2; l = punto(p + Vector((0, 0, 3.5 * e)), (1., .46, .14), 0, .3 * e); l.visible_glossy = False
        for s, v in ((T0, .001), (t, .001), (t + .15, 4.2 * e), (t + .45, 3.0 * e), (T1, 3.0 * e)): fl.scale = (v,) * 3; fl.keyframe_insert("scale", frame=F(s)); l.data.energy = 420 * e * e * (v / (3 * e)); l.data.keyframe_insert("energy", frame=F(s))
