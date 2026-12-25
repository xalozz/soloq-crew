"""0:12,1-0:17,3 · El pueblo: casas de Freljord que se encienden una a una alrededor del abeto, y cohetes sobre la montaña."""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import comun
from comun import *

T0, T1 = 12.1, 17.3
CX, CZ = GRID["pueblo"][:2]
REVELADO = {"exp": 1.05}
Hc = float(altura(CX, CZ))

def mats():
    ma = {"madera": pintado("madera", ((.045, .024, .016), (.115, .060, .034), (.240, .135, .075)), .72, (1, 1, 1), 3.2, desgaste=(.34, .21, .13)), "viga": pintado("viga", ((.022, .015, .015), (.060, .038, .032), (.140, .088, .062)), .7, esc=2.6, desgaste=(.26, .17, .12)), "piedra": roca_mat("piedra", (.060, .062, .078), (.230, .235, .265), .93), "nieve": bpy.data.materials["nieve"], "hierro": pintado("hierro", ((.010, .012, .018), (.030, .034, .046), (.085, .090, .110)), .42, metal=.85, esc=4), "hielo": None}
    for n, c in (("azul", (.025, .150, .360)), ("teja", (.330, .050, .024)), ("verde", (.022, .190, .150)), ("ocre", (.420, .200, .030))): ma[n] = pintado(f"pintura-{n}", (tuple(x * .35 for x in c), c, tuple(min(1, x * 1.9 + .01) for x in c)), .6, esc=2.4, desgaste=(.42, .30, .20))
    m = Nodos("carambano"); ma["hielo"] = m.fin(m("AddShader", {0: m("BsdfPrincipled", {"Base Color": (.75, .90, 1.), "Transmission Weight": .8, "Roughness": .12, "IOR": 1.3}), 1: m("Emission", {0: (.10, .28, .50), 1: .25})})); return ma
def cristal_mat(i, t, tono):
    """ventana: luz de hogar con vetas, más clara en el centro; se enciende en t con un parpadeo"""
    m = Nodos(f"vidrio{i}"); q = m("TexCoord").outputs[3]; n = m.ruido(1.6, 3, vec=q); c = m.color(m.rango(n, .3, .7), (1., .30 + tono * .06, .045), (1., .58 + tono * .05, .17)); V = m("Value"); k = V.outputs[0]; e = m("Emission", {0: c, 1: m.mat_("MULTIPLY", k, m.rango(m("LightPath").outputs[0], 0, 1, 44., 8.5, "LINEAR"))}); anima(k, [(T0 - 1, .003), (t, .003), (t + .07, .8), (t + .14, .3), (t + .30, 1.)]); curva_lineal(m.a); return m.fin(m("AddShader", {0: e, 1: m("BsdfGlossy", {0: (.05, .06, .08), 1: .12})}))

ORD = ["madera", "viga", "piedra", "nieve", "hierro", "hielo", "pintura", "vidrio"]; MA, VI, PI, NI, HI, CA, PT, CR = range(8)
def manto(M, a, b, c, d, gr, sem, nu=30, nv=16, cuelga=.16):
    """nieve sobre un plano a-b (alero) c-d (cumbrera): almohada redondeada, con el borde ondulado que cuelga"""
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); P = (a * (1 - u[..., None]) + b * u[..., None]) * (1 - v[..., None]) + (c * (1 - u[..., None]) + d * u[..., None]) * v[..., None]; no = np.cross(b - a, c - a); no /= np.linalg.norm(no); no = no if no[2] > 0 else -no
    e = np.minimum(1, np.minimum(np.minimum(u, 1 - u) * nu / 2.2, v * nv / 2.0 + .0)) ** .5; r = ruido(P * .55, sem) * .42 + ruido(P * 1.4, sem + 5) * .16; al = gr * e * (1 + r) + .03; ba = (1 - np.clip(v * nv / 1.6, 0, 1)) * cuelga * (1 + ruido(P * 1.3, sem + 9)) ; T = P + no * al[..., None] - np.array([0, 0, 1]) * ba[..., None]; S = P - no * .02 - np.array([0, 0, 1]) * ba[..., None] * .9
    n = nu * nv; i = np.arange(n).reshape(nv, nu); f = [(i[y, x], i[y, x + 1], i[y + 1, x + 1], i[y + 1, x]) for y in range(nv - 1) for x in range(nu - 1)]; bo = list(i[0, :]) + list(i[1:, -1]) + list(i[-1, -2::-1]) + list(i[-2:0, 0]); f += [(bo[k], bo[(k + 1) % len(bo)], bo[(k + 1) % len(bo)] + n, bo[k] + n) for k in range(len(bo))]
    if np.dot(np.cross(b - a, c - a), no) < 0: f = [q[::-1] for q in f]
    M.mete(np.concatenate([T.reshape(-1, 3), S.reshape(-1, 3)]), f, NI, .5)
def ventana(M, c, w, h, eje, r, post=True):
    """eje = (derecha, fuera) en planta"""
    d, o = np.array([*eje[0], 0.]), np.array([*eje[1], 0.]); z = np.array([0, 0, 1.]); R = np.stack([d, o, z], 1); c = np.array(c, float); M.caja(c + o * .02, (w, .05, h), R, CR, 0)
    for s in (-1, 1): M.caja(c + d * s * (w / 2 + .06) + o * .06, (.15, .16, h + .30), R, VI, .05); M.caja(c + z * s * (h / 2 + .06) + o * .07, (w + .34, .20 if s > 0 else .30, .15), R, VI, .05)
    M.caja(c + o * .05, (.06, .07, h), R, VI, .03); M.caja(c + o * .05 + z * h * .08, (w, .07, .06), R, VI, .03); M.piedra(c - z * (h / 2 - .06) + o * .17, (w + .30, .26, .15), NI)
    if post:
        for s in (-1, 1): g = rot(rz=s * r.uniform(-.1, .35)); M.caja(c + d * s * (w * .5 + .14 + w * .26) + o * .08, (w * .50, .07, h + .10), R @ g, PT, .04); [M.caja(c + d * s * (w * .5 + .14 + w * .26) + o * .13 + z * q * h * .30, (w * .46, .05, .09), R @ g, VI, .04) for q in (-1, 1)]
def casa(nombre, W, L, H, sem, mt, t_enc, chim=True, porche=True):
    """cumbrera a lo largo de Y; la fachada mira a -Y"""
    r = random.Random(sem); np.random.seed(sem); M = Malla(); ap = W * r.uniform(.80, 1.05); vu, vg = .42, .60; zc = H + ap; an = math.atan2(ap, W / 2)
    for k in range(int((W + L) * 2 / .62)):  # zócalo de piedra
        s = k * .62; p = s % ((W + L) * 2); x, y = (p - W / 2, -L / 2) if p < W else (W / 2, p - W - L / 2) if p < W + L else (W / 2 - (p - W - L), L / 2) if p < 2 * W + L else (-W / 2, L / 2 - (p - 2 * W - L)); M.piedra((x, y, r.uniform(.05, .22)), (r.uniform(.6, .95), r.uniform(.6, .95), r.uniform(.55, .9)), PI)
    M.caja((0, 0, H / 2), (W - .22, L - .22, H), None, VI, 0); M.mete([(-W / 2 + .1, y, H) for y in (-L / 2 + .12, L / 2 - .12)] + [(W / 2 - .1, y, H) for y in (-L / 2 + .12, L / 2 - .12)] + [(0, y, zc - .1) for y in (-L / 2 + .12, L / 2 - .12)], [(0, 2, 4), (1, 5, 3), (0, 4, 5, 1), (2, 3, 5, 4)], VI)
    n = max(4, round(H / .40)); al = H / n
    for s in (-1, 1):  # troncos en los costados
        for k in range(n): M.caja((s * W / 2, r.uniform(-.05, .05), al * (k + .5)), (.30, L + r.uniform(.25, .60), al * .94), rot(rx=r.uniform(-.008, .008)), MA, .06)
    for y in (-L / 2, L / 2):  # tablas verticales en los hastiales
        k = max(7, round(W / .46)); a = W / k
        for i in range(k): x = -W / 2 + a * (i + .5); h = H + max(0, (1 - abs(x) / (W / 2))) * ap - .18; M.caja((x, y + r.uniform(-.03, .03), h / 2), (a * .93, .22, h), rot(ry=r.uniform(-.012, .012)), MA, .05)
        M.caja((0, y * 1.02, H + .05), (W + .5, .34, .30), None, VI, .05); M.caja((0, y * 1.03, H + ap * .50), (W * .5, .30, .24), None, VI, .05)
        for s in (-1, 1): M.caja((s * W / 2, y, H / 2 + .1), (.42, .42, H + .3), None, VI, .06)
    # tejado: tablazón, manto de nieve, canto pintado y cumbrera con cuernos
    lo = math.hypot(W / 2, ap); dy = L / 2 + vg; xa = W / 2 + vu * math.cos(an); za = H - vu * math.sin(an)
    for s in (-1, 1):
        c = np.array([s * (xa / 2), 0, (za + zc) / 2]); R = rot(ry=s * an); M.caja(c + np.array([s * math.sin(an), 0, math.cos(an)]) * .02, (lo + vu, 2 * dy, .16), R, VI, .02)
        for q in range(4): z = za + (zc - za) * (q * .10 + .02); M.caja((s * (xa - (za + (zc - za) * (q * .10 + .02) - za) / math.tan(an) - .0), 0, z + .13), (.34, 2 * dy + .05, .07), R, MA, .06)
        manto(M, (s * (xa - .10), -dy + .06, za + .20), (s * (xa - .10), dy - .06, za + .20), (0, -dy + .06, zc + .14), (0, dy - .06, zc + .14), r.uniform(.34, .52), sem + s, cuelga=.20)
        for y in (-1, 1):
            M.caja((s * xa / 2, y * (dy + .02), (za + zc) / 2 + .06), (lo + vu + .1, .16, .40), R, PT, .04); M.caja((s * xa / 2, y * (dy + .09), (za + zc) / 2 + .06), (lo + vu, .05, .10), R, HI if r.random() < .2 else MA, .03)
            e = np.array([-s * .02, y * dy, zc - .15]); d = np.array([-s * math.cos(an), 0, math.sin(an)]); M.cuerno([e, e + d * .6, e + d * 1.05 + [0, y * .10, .02], e + d * 1.30 + [s * .14, y * .22, .20], e + d * 1.25 + [s * .36, y * .28, .42]], [.15, .15, .12, .08, .02], 7, VI)
        for k in range(int(L * 1.5)):
            if r.random() < .62: h = r.uniform(.15, .75) ** 1.3; y = r.uniform(-dy + .2, dy - .2); M.cuerno([(s * (xa - .02), y, za + .10), (s * (xa - .02), y, za + .10 - h)], [.055, .003], 5, CA)
    q = ruido(np.stack([np.zeros(16), np.linspace(-dy, dy, 16), np.zeros(16)], 1) * .9, sem) * .10; M.cuerno([(0, y, zc + .16 + k) for y, k in zip(np.linspace(-dy + .08, dy - .08, 16), q)], [.14] + [.27 + k * .5 for k in q[1:-1]] + [.14], 9, NI)
    # puerta con dintel y farol
    y = -L / 2 - .14; x0 = r.uniform(-.12, .12) * W; pw, ph = 1.15, min(2.05, H - .15)
    for k in range(4): M.caja((x0 + (k - 1.5) * pw / 4, y, ph / 2 + .12), (pw / 4 * .94, .14, ph), None, PT, .04)
    for z in (.55, ph - .25): M.caja((x0, y - .08, z), (pw, .05, .11), None, HI, .02)
    for s in (-1, 1): M.caja((x0 + s * (pw / 2 + .13), y - .05, ph / 2 + .1), (.24, .30, ph + .35), None, VI, .06)
    M.caja((x0, y - .08, ph + .28), (pw + .80, .40, .28), None, VI, .06); M.piedra((x0, y - .55, .02), (1.8, 1.1, .34), PI); M.piedra((x0, y - .12, ph + .48), (pw + .8, .55, .22), NI)
    if porche and W > 4.6:
        for s in (-1, 1): M.caja((x0 + s * 1.15, y - 1.15, ph / 2 + .1), (.22, .22, ph + .2), None, VI, .06); M.caja((x0 + s * .72, y - .62, ph + .62), (1.60, 1.50, .12), rot(ry=s * .62), VI, .04); manto(M, (x0 + s * 1.36, y - 1.38, ph + .24), (x0 + s * 1.36, y + .10, ph + .24), (x0, y - 1.38, ph + 1.16), (x0, y + .10, ph + 1.16), .22, sem + 30 + s, 9, 7, .10)
    for s in (-1, 1):
        if W > 4.2: ventana(M, (x0 * .3 + s * W * .32, -L / 2 - .10, H * .56), .62, .74, ((1, 0), (0, -1)), r, False)
    ventana(M, (0, -L / 2 - .12, H + ap * .30), .56, .70, ((1, 0), (0, -1)), r, False); ventana(M, (0, L / 2 + .12, H * .62), .8, .8, ((-1, 0), (0, 1)), r)
    k = 2 if L > 6.4 else 1
    for s in (-1, 1):
        for q in range(k): ventana(M, (s * (W / 2 + .13), (q - (k - 1) / 2) * L * .46 + r.uniform(-.2, .2), H * .56), .82, min(.86, H * .42), ((0, s), (s, 0)), r)
    if chim:
        cx, cy = r.choice((-1, 1)) * W * .25, r.uniform(-.1, .30) * L; zt = zc + .85
        M.caja((cx, cy, (H * .8 + zt) / 2), (.80, .80, zt - H * .8), None, PI, .03, .2)
        for i in range(int((zt - H * .8) / .40)):
            for k in range(4): a = k * math.pi / 2; M.piedra((cx + math.cos(a) * .36 + r.uniform(-.14, .14), cy + math.sin(a) * .36 + r.uniform(-.14, .14), H * .8 + .2 + i * .40), (.50, .50, .40), PI)
        M.caja((cx, cy, zt - .02), (1.12, 1.12, .18), None, PI, .05); M.piedra((cx - .12, cy, zt + .14), (1.05, 1.0, .30), NI)
    for s in (-1, 1):  # buhardillas: rompen el tejado y se ven encendidas desde arriba
        nb = 2 if L > 7.4 else 1
        for q in range(nb):
            if r.random() < .12: continue
            yb = (q - (nb - 1) / 2) * L * .44 + r.uniform(-.15, .15); f = r.uniform(.26, .36); xb = s * (W / 2) * (1 - f) ; zb = H + ap * f; bw, bh = 1.35, 1.05; xf = xb + s * .75; R = np.stack([[0, s, 0], [s, 0, 0], [0, 0, 1]], 1).astype(float)
            if chim and abs(yb - cy) < 1.3 and s * cx > 0: continue
            M.caja((xf - s * .85, yb, zb + bh / 2 - .10), (1.70, bw, bh + .35), None, MA, .02); M.mete([(xf, yb - bw / 2, zb + bh), (xf, yb + bw / 2, zb + bh), (xf, yb, zb + bh + .85), (xf - s * 1.6, yb - bw / 2, zb + bh), (xf - s * 1.6, yb + bw / 2, zb + bh), (xf - s * 1.6, yb, zb + bh + .85)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)], MA)
            ventana(M, (xf + s * .03, yb, zb + bh * .52), .70, .78, ((0, s), (s, 0)), r, False)
            for w in (-1, 1): M.caja((xf - s * .75, yb + w * .44, zb + bh + .40), (2.1, 1.32, .10), rot(rx=-w * .90), VI, .02); M.caja((xf + s * .30, yb + w * .42, zb + bh + .42), (.12, 1.36, .24), rot(rx=-w * .90), PT, .03); g = (xf + s * .30, xf - s * 1.9); manto(M, (g[0], yb + w * .86, zb + bh - .08), (g[1], yb + w * .86, zb + bh - .08), (g[0], yb, zb + bh + 1.02), (g[1], yb, zb + bh + 1.02), .26, sem + 60 + q * 3 + s + w, 12, 9, .12)
    ventana(M, (0, L / 2 + .12, H + ap * .30), .60, .74, ((-1, 0), (0, 1)), r, False)
    pin = r.choice(("azul", "teja", "verde", "azul", "ocre")); o = M.objeto(nombre, [mt[k] for k in ("madera", "viga", "piedra", "nieve", "hierro", "hielo", pin)] + [cristal_mat(nombre, t_enc, r.random())], .022, seg=1, liso=[NI, CA]); return o, (Vector((cx, cy, zt)) if chim else None), Vector((x0, y - .30, ph * .85))
def humo_tarjeta(o, cam, sem):
    """penacho de humo: una tarjeta que mira a la cámara, con bordes que se deshacen"""
    m = bpy.data.materials.get("penacho")
    if not m:
        n = Nodos("penacho"); q = n("TexCoord").outputs[3]; x, _, z = n("SeparateXYZ", {0: q}).outputs[:3]; T = n("Value"); t = T.outputs[0]; anima(t, [(T0, 0.), (T1, T1 - T0)]); curva_lineal(n.a); ob = n("ObjectInfo").outputs[5]; d = n("TexNoise", {"Vector": n("CombineXYZ", {0: x, 1: n.mat_("MULTIPLY", ob, 40.), 2: n.mat_("SUBTRACT", z, n.mat_("MULTIPLY", t, .75))}), "Scale": .85, "Detail": 4.}).outputs[1]; nx, ny, nz = n("SeparateXYZ", {0: d}).outputs[:3]; h = n.mat_("DIVIDE", z, 6.)
        dx = n.mat_("SUBTRACT", x, n.mat_("ADD", n.mat_("MULTIPLY", n.mat_("SUBTRACT", nx, .5), n.mat_("MULTIPLY", h, 3.2)), n.mat_("MULTIPLY", n.mat_("POWER", h, 1.4), 1.9))); a = n.mat_("MULTIPLY", n.rango(n.mat_("ABSOLUTE", dx), n.mat_("ADD", .20, n.mat_("MULTIPLY", h, 1.05)), .0), n.mat_("MULTIPLY", n.rango(nz, .34, .60), n.mat_("MULTIPLY", n.rango(h, 1., .30), n.rango(h, .0, .05)))); c = n.color(n.rango(h, 0, .35), (.55, .32, .20), (.20, .29, .44)); ni = n("Group"); ni.node_tree = NIEBLA(); n.a.links.new(n("AddShader", {0: n("BsdfDiffuse", {0: (.45, .55, .7)}), 1: n("Emission", {0: c, 1: .38})}).outputs[0], ni.inputs[0]); m = n.fin(n("MixShader", {0: n.mat_("MULTIPLY", a, .62), 1: n("BsdfTransparent"), 2: ni}), niebla=False)  # niebla solo en el humo: si no, se ve el recuadro
    me = bpy.data.meshes.get("tarjeta")
    if not me: me = bpy.data.meshes.new("tarjeta"); me.from_pydata([(-2.6, 0, 0), (3.6, 0, 0), (3.6, 0, 6), (-2.6, 0, 6)], [], [(0, 1, 2, 3)])
    q = pon("humo", me, o); q.data.materials.clear() if not me.materials else None; me.materials.append(m) if not me.materials else None; q.visible_shadow = False; k = q.constraints.new("LOCKED_TRACK"); k.target = cam; k.track_axis = "TRACK_NEGATIVE_Y"; k.lock_axis = "LOCK_Z"
def farola(mt, lm):
    M = Malla(); M.torno((0, 0, -.2), [(.26, 0), (.24, .3), (.12, .42)], 7, 2); M.caja((0, 0, 1.6), (.17, .17, 3.2), None, 1, .05); M.cuerno([(0, 0, 3.0), (.30, 0, 3.35), (.72, 0, 3.36), (.95, 0, 3.18)], [.09, .08, .06, .03], 6, 1); M.caja((.86, 0, 2.98), (.05, .05, .26), None, 4, .02); M.torno((.86, 0, 2.36), [(.10, 0), (.17, .04), (.15, .42), (.20, .44), (.05, .60)], 6, 4); M.torno((.86, 0, 2.42), [(.155, 0), (.15, .32)], 6, 5); M.piedra((.42, 0, 3.46), (.9, .28, .18), 3)
    return M.objeto("farola", [mt["madera"], mt["viga"], mt["piedra"], mt["nieve"], mt["hierro"], lm], .012, seg=1)

def caserio(mt, r, en, pa, cam):
    # casas en corro alrededor de la plaza, con calles y sin estorbar a la cámara
    sitios = []; q = 0
    for rad, n, d0 in ((18.5, 7, .16), (31, 11, .0), (44, 14, .13), (57, 13, .3)):
        for k in range(n):
            a = (k + d0 + r.uniform(-.16, .16)) / n * 2 * math.pi; R = rad + r.uniform(-1.8, 1.8); x, z = CX + math.cos(a) * R, CZ + math.sin(a) * R; W = r.uniform(4.6, 6.0) * (1.10 if rad < 20 else 1); L = W * r.uniform(1.10, 1.55); H = r.uniform(2.5, 3.3)
            if min(math.hypot(x - p[0], z - p[1]) for p in pa[len(pa) // 2:]) < 10.5 or any(math.hypot(x - s[0], z - s[1]) < 9.6 for s in sitios): continue
            sitios.append((x, z)); mira = math.atan2(-(z - CZ), x - CX) - math.pi / 2 + r.uniform(-.5, .5) + (r.choice((0, 0, .9, -.9)) if rad > 20 else 0); o, ch, fa = casa(f"casa{q}", W, L, H, 500 + q, mt, en(r.random() ** .9), r.random() < .85); y = min(float(altura(x + dx, z + dz)) for dx in (-2, 0, 2) for dz in (-2, 0, 2)); o.location = B(x, y - .10, z); o.rotation_euler[2] = -(-mira) if 0 else mira
            Mw = Matrix.Translation(o.location) @ Matrix.Rotation(mira, 4, "Z")
            if ch and cam: humo_tarjeta(Mw @ (ch + Vector((0, 0, .15))), cam, q)
            t = en(r.random()); l = punto(Mw @ (fa + Vector((.75, -.35, .1))), (1., .46, .14), 0, .10, f"farol{q}"); [(setattr(l.data, "energy", w), l.data.keyframe_insert("energy", frame=F(s))) for s, w in ((T0, 0), (t, 0), (t + .25, 170))]
            q += 1
    return sitios
def monta(plano="pueblo"):
    limpia(); AIRE.update(lejos=640., bajo=26., densidad=.34, color=(.080, .175, .345), suelo=Hc - 4); cielo(2.3, (.105, .225, .44), (.010, .030, .105), 1.15); sol(4.6, (.50, .72, 1.), 1.); sol(.65, (.38, .60, 1.), 12., B(-.4, .6, .7).normalized()); nv = nieve_mat(); te = terreno_mat(); mt = mats(); r = random.Random(21); cam = camara("pueblo"); en = lambda k: -3. if k < .14 else 12.35 + (k - .14) / .86 * 3.45
    pa = [(c[1], c[3]) for c in DATOS["planos"]["pueblo"]["cam"]]; sitios = caserio(mt, r, en, pa, cam)
    # suelo: nieve fina con calles pisadas; alrededor, la montaña
    for n in ("pueblo", "grande"):
        cx, cz, l, k = GRID[n]; s = np.linspace(-.5, .5, k) * l; X, Z = np.meshgrid(cx + s, cz + s); H = cuadricula(n).astype(float).copy()
        if n == "pueblo":
            P = np.stack([X, Z, X * 0], -1); H += ruido(P * .45, 2) * .16 + ruido(P * 1.7, 4) * .045; pis = np.zeros_like(H); d = np.hypot(X - CX, Z - CZ); pis = np.maximum(pis, .55 * paso(12.5, 8.5, d) * np.clip(.65 + ruido(P * .8, 7), 0, 1)); H -= .22 * paso(13, 9, d) * (1 + .5 * ruido(P * 2.6, 7)); an = np.arctan2(Z - CZ, X - CX)
            for a0 in (.62, 2.3, 3.75, 5.3): da = np.abs((an - a0 + ruido(np.stack([d * .07, d * 0, d * 0 + a0], -1)) * .28 + math.pi) % (2 * math.pi) - math.pi) * d; H -= .30 * paso(2.0, .9, da) * paso(68, 50, d) * (1 + .6 * ruido(P * 2.9, 8)); pis = np.maximum(pis, .85 * paso(1.9, .9, da) * paso(68, 50, d) * np.clip(.7 + ruido(P * 1.1, 9), 0, 1))
            for x, z in sitios: D = np.hypot(X - x, Z - z); H += .42 * paso(6.2, 3.6, D) * (1 + ruido(P * .9, 5)) * .7
        og = malla_grid(f"t-{n}", X, -Z, H - (.2 if n == "grande" else 0), te if n == "grande" else (bpy.data.materials.get("suelo") or nieve_mat("suelo", roca=True)), (np.abs(X - cx0) < 93) & (np.abs(Z - cz0) < 93) if n == "grande" and (cx0 := GRID["pueblo"][0]) and (cz0 := GRID["pueblo"][1]) else None)
        if n == "pueblo": at = og.data.attributes.new("calle", "FLOAT", "POINT"); at.data.foreach_set("value", pis.astype(np.float32).ravel())
    plaza(mt, r); cohetes(r)
    lm = luz_mat("farolillo", (1., .48, .12), 0.); k = lm.node_tree.nodes["luz"].inputs[1]; anima(k, [(T0, .03), (12.9, .03), (13.2, 16.)]); fo = farola(mt, lm); fo.hide_render = True
    for i, (R, a) in enumerate([(11.2, k / 8 * 2 * math.pi + .1) for k in range(8)] + [(20, .62), (31, .55), (20, 2.36), (31, 2.32), (20, 3.8), (31, 3.7), (20, 5.36), (31, 5.25)]):
        x, z = CX + math.cos(a) * R, CZ + math.sin(a) * R; o = pon("farola", fo.data, B(x, float(altura(x, z)) - .1, z), -a + math.pi if i < 8 else r.uniform(0, 6)); o.modifiers.new("b", "BEVEL").width = .012; l = punto(o.location + Matrix.Rotation(o.rotation_euler[2], 3, "Z") @ Vector((.86, 0, 2.55)), (1., .48, .15), 0, .14); [(setattr(l.data, "energy", w), l.data.keyframe_insert("energy", frame=F(s))) for s, w in ((T0, 0), (12.9, 0), (13.25, 330))]
    ti = [abeto(s, 9., mats_abeto() if s == 0 else [bpy.data.materials["aguja"], bpy.data.materials["tronco"], nv]) for s in range(5)]; si = []; v = 0
    while len(si) < 1500 and v < 60000:
        v += 1; a, R = r.uniform(0, 6.28), 54 + 230 * r.random() ** 1.5; x, z = CX + math.cos(a) * R, CZ + math.sin(a) * R; h = float(altura(x, z)); g = max(abs(float(altura(x + 2, z)) - h), abs(float(altura(x, z + 2)) - h)) / 2
        if g > .85 or h > 88 or math.hypot(x, z) < 47 or min(math.hypot(x - p[0], z - p[1]) for p in pa[::20]) < 9: continue
        si.append((x, z, r.uniform(.6, 1.3)))
    for _ in range(26):
        a, R = r.uniform(0, 6.28), r.uniform(18, 52); x, z = CX + math.cos(a) * R, CZ + math.sin(a) * R
        if all(math.hypot(x - s[0], z - s[1]) > 7.0 for s in sitios) and min(math.hypot(x - p[0], z - p[1]) for p in pa) > 9: si.append((x, z, r.uniform(.35, .75)))
    bosque(ti, si); nevada(B(CX + 28, Hc + 22, CZ + 24), (130, 130, 75), 26000, (3.0, -1.4, -2.2), T0, T1, (.016, .050), .40)
    if os.environ.get("VECINOS"): import vecinos; vecinos.monta()  # los campeones del grupo, entre las casas
def plaza(mt, r):
    """el abeto grande con luces, estrella, y la vida de la plaza: leña, barriles, trineos, vallas y estandartes"""
    y = Hc - .15; g = abeto(77, 13.5, [bpy.data.materials.get("aguja") or mats_abeto()[0], bpy.data.materials["tronco"], bpy.data.materials["nieve"]], 9); g.hide_render = g.hide_viewport = False; g.location = B(CX, y, CZ); g.scale = (1.12, 1.12, 1); cs = [((1., .42, .07), 9), ((1., .03, .02), 9), ((.03, .22, 1.), 10), ((.03, 1., .18), 6)]; vueltas = 9
    for c, (col, f) in enumerate(cs):
        M = Malla(); ic = comun._ico(1); m = luz_mat(f"bombilla{c}", col, 0., False); k = m.node_tree.nodes["luz"].inputs[1]; h0 = c * .12; anima(k, [(T0, 0.), (13.2 + h0, 0.), (13.45 + h0, f), (14.4 + h0, f * .55), (15.1, f), (16., f * .6), (17.3, f)])
        for i in range(c, 330, 4): u = i / 330; h = 1.3 + u * 11.2; R = (1 - (h - 1.) / 13.2) ** .85 * 4.05 + .10; a = u * vueltas * 2 * math.pi; M.mete(ic[0] * .115 + np.array([math.cos(a) * R, math.sin(a) * R, h - .10 + math.sin(a * 5) * .14]), ic[1])
        M.objeto(f"luces{c}", [m], liso=True, pos=g.location)
    M = Malla(); v = [(0, -.16, 0), (0, .16, 0)]; v += [((.95 if k % 2 == 0 else .40) * math.sin(k * math.pi / 5), 0, (.95 if k % 2 == 0 else .40) * math.cos(k * math.pi / 5)) for k in range(10)]; M.mete(v, [(0, 2 + (k + 1) % 10, 2 + k) for k in range(10)] + [(1, 2 + k, 2 + (k + 1) % 10) for k in range(10)]); m = luz_mat("estrella", (1., .72, .28), 0., False); k = m.node_tree.nodes["luz"].inputs[1]; anima(k, [(T0, 0.), (15.1, 0.), (15.22, 40.), (15.6, 13.), (17.3, 14.)]); M.objeto("estrella", [m], pos=g.location + Vector((0, 0, 14.0)), giro=.75)
    for t, w, p, c in ((13.4, 420, (0, 0, 2.2), (1., .52, .20)), (15.2, 520, (0, 0, 14.6), (1., .70, .30))):
        l = punto(g.location + Vector(p), c, 0, 1.6 if p[2] < 9 else .5, "arbol"); [(setattr(l.data, "energy", e), l.data.keyframe_insert("energy", frame=F(s))) for s, e in ((T0, 0), (t, 0), (t + .3, w))]
    N = ["madera", "viga", "piedra", "nieve", "hierro"]; M = Malla()
    for _ in range(46):
        a, R = r.uniform(0, 6.28), r.choice((r.uniform(7, 10.5), r.uniform(17, 21), r.uniform(29, 32.5))); x, z = CX + math.cos(a) * R, CZ + math.sin(a) * R; b = B(x, float(altura(x, z)) - .15, z); q = r.random(); gi = r.uniform(0, 6.28); Rz = rot(rz=gi); o = lambda *p: np.array(b) + Rz @ np.array(p)
        if q < .30: [M.torno(o(k * .62, r.uniform(-.1, .1), 0), [(.24, 0), (.31, .28), (.31, .52), (.25, .80)], 9, 0) or M.torno(o(k * .62, 0, .22), [(.33, 0), (.33, .07)], 9, 4) or M.piedra(o(k * .62, 0, .84), (.55, .55, .16), 3) for k in range(r.randint(1, 3))]
        elif q < .62: [M.cuerno([o(-.55, (k - (4 - f) / 2) * .27, .16 + f * .23), o(.55, (k - (4 - f) / 2) * .27, .16 + f * .23)], [.125, .125], 7, 0) for f in range(4) for k in range(5 - f)]; M.piedra(o(0, 0, .98), (1.2, 1.0, .24), 3)
        elif q < .85: [M.caja(o(k * 1.25, 0, .45), (.13, .13, 1.1), Rz @ rot(ry=r.uniform(-.1, .1)), 1, .06) for k in range(4)]; [M.caja(o(1.9, .08, h), (4.0, .09, .15), Rz @ rot(ry=r.uniform(-.03, .03)), 0, .05) or M.caja(o(1.9, .08, h + .11), (3.9, .16, .09), Rz, 3, .06) for h in (.40, .82)]
        else: [M.cuerno([o(-.9, s * .32, .10), o(.7, s * .32, .08), o(1.05, s * .32, .22), o(1.15, s * .32, .50)], [.05, .05, .045, .03], 6, 1) for s in (-1, 1)]; [M.caja(o(k * .34 - .75, 0, .34), (.26, .80, .07), Rz, 0, .05) for k in range(5)]; M.piedra(o(-.2, 0, .52), (1.1, .7, .36), 3)
    M.objeto("trastos", [mt[k] for k in N], .015, seg=1)
def cohetes(r):
    cs = [(1., .40, .12), (.25, .52, 1.), (1., .74, .32), (1., .20, .34)]
    for k, (t, dx, dy, dz) in enumerate(((13.75, -30, 62, -70), (14.55, 26, 74, -95), (15.2, -8, 88, -120), (15.75, 48, 82, -110), (16.1, -46, 92, -130), (16.45, 10, 104, -150), (16.75, 60, 98, -140), (17.0, -20, 112, -160))):
        c = cs[k % 4]; M = Malla(); n = 150; m = luz_mat(f"cohete{k}", c, 0., False); s = m.node_tree.nodes["luz"].inputs[1]; anima(s, [(T0, 0.), (t, 0.), (t + .06, 90.), (t + .5, 34.), (t + 1.1, 9.), (t + 1.9, 0.)]); R = 15 + r.random() * 6
        for i in range(n): z = 1 - 2 * (i + .5) / n; a = i * 2.39996; d = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z]); q = r.uniform(.86, 1.05); M.cuerno([d * R * q * .62, d * R * q * .90, d * R * q], [.02, .10, .17], 4)
        p = B(CX + dx, Hc + dy, CZ + dz); o = M.objeto(f"cohete{k}", [m], pos=p)
        for u in np.linspace(0, 1, 8): e = 1 - math.exp(-u * 1.9 * 2.6); o.scale = [max(.01, e)] * 3; o.location = p - Vector((0, 0, 2.6 * (u * 1.9) ** 2)); o.keyframe_insert("scale", frame=F(t + u * 1.9)); o.keyframe_insert("location", frame=F(t + u * 1.9))
        for q, v in ((T0, True), (t, False), (t + 1.9, True)): o.hide_render = v; o.keyframe_insert("hide_render", frame=round(F(q)))
        l = punto(p, c, 0, 6., f"destello{k}"); [(setattr(l.data, "energy", w), l.data.keyframe_insert("energy", frame=F(s))) for s, w in ((T0, 0), (t, 0), (t + .08, 260000), (t + .5, 70000), (t + 1.3, 0))]
        S = Malla(); S.cuerno([(0, 0, -7), (0, 0, 0)], [.02, .16], 5); e = luz_mat(f"estela{k}", (1., .62, .28), 40., False); w = S.objeto("estela", [e], pos=p)
        for q, h in ((t - .85, -72), (t - .4, -22), (t, 0)): w.location = p + Vector((0, 0, h)); w.keyframe_insert("location", frame=F(q))
        for q, v in ((T0, True), (t - .85, False), (t, True)): w.hide_render = v; w.keyframe_insert("hide_render", frame=round(F(q)))
