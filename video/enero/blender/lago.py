"""El lago helado: ocho monolitos de hielo y ocho braseros. Sirve para seis planos: lago (se apagan los fuegos), losas (de cerca), ocho (todas),
grieta (la de Nacho se rompe por dentro), hilo (estalla y sale el haz) y golpe (el emblema de Platino clavado en el hielo)."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from comun import *

T0, T1 = 17.3, 24.0
COLOR = {"emerald": (.06, 1., .42), "platinum": (.05, .85, .90), "diamond": (.22, .42, 1.), "master": (.62, .16, 1.)}

def hielo_mat(trozo=False):
    """hielo de cuento: macizo y limpio, cantos que brillan, un resplandor azul en el corazón y escarcha solo abajo y arriba"""
    m = Nodos("hielo"); ge = m("NewGeometry"); p = ge.outputs[0]; q = m("Attribute", attribute_name="sitio").outputs[1] if trozo else m("TexCoord").outputs[3]; z = m("SeparateXYZ", {0: q}).outputs[2]; n = m.ruido(.55, 3, .5, q, .9); f = m.ruido(5., 3, .6, q); b = m("Bump", {"Strength": .16, "Distance": .12, "Height": n}); be = m("Bevel", {0: .16}, samples=4); pt = m.mat_("SUBTRACT", 1, m("VectorMath", {0: be, 1: ge.outputs[3]}, operation="DOT_PRODUCT").outputs[1])
    v = m("TexVoronoi", {"Vector": m("VectorMath", {0: q, 1: m("VectorMath", {0: m("TexNoise", {"Vector": q, "Scale": .8}).outputs[1], 1: (1.6, 1.6, 1.6)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0], "Scale": .34}, feature="DISTANCE_TO_EDGE").outputs[0]; grieta = m.mat_("MULTIPLY", m.rango(v, .016, .0), m.rango(n, .42, .60))
    ice = m("BsdfPrincipled", {"Base Color": (.80, .93, 1.), "Transmission Weight": 1., "Roughness": m.rango(n, .35, .75, .04, .22), "IOR": 1.28, "Normal": b}); fr = m("LayerWeight", {0: .35, 1: b}).outputs[1]
    luz = m.rampa(n, (.30, (.001, .010, .026)), (.55, (.004, .044, .085)), (.78, (.022, .150, .235))); e = m("AddShader", {0: m("Emission", {0: luz, 1: .85}), 1: m("Emission", {0: (.30, .68, 1.), 1: m.mat_("ADD", m.mat_("MULTIPLY", m.mat_("POWER", fr, 2.6), .42), m.mat_("ADD", m.mat_("MULTIPLY", m.rango(pt, .015, .16), m("SeparateColor", {0: m("ObjectInfo").outputs[1]}).outputs[0] if trozo else 1.0), m.mat_("MULTIPLY", grieta, .55)))})})
    s = m("AddShader", {0: ice, 1: e}); esc = m.rango(m.mat_("ADD", m.mat_("MULTIPLY", f, .55), m.mat_("MAXIMUM", m.rango(z, 1.5, -.2, 0, .62, "LINEAR"), m.rango(z, 6.2, 8.4, 0, .50, "LINEAR"))), .62, .84); up = m("SeparateXYZ", {0: b.outputs[0]}).outputs[2]; k = m.mat_("MAXIMUM", m.mat_("MULTIPLY", esc, .85), m.rango(m.mat_("ADD", up, m.mat_("MULTIPLY", m.mat_("SUBTRACT", f, .5), .35)), .40, .50))
    return m.fin(m("MixShader", {0: k, 1: s, 2: m("BsdfPrincipled", {"Base Color": (.72, .86, .98), "Roughness": .6})}), m("VolumeAbsorption", {0: (.11, .52, .84), 1: .46}))
def cristal(ancho, fondo, alto, sem, plano=True):
    r = random.Random(sem); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(ancho, fondo, alto + .9), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, 0, alto / 2 - .45), verts=bm.verts)
    def corta(co, no): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=Vector(no).normalized(), clear_outer=True); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    for sx in (-1, 1):  # cantos tallados
        for sy in (-1, 1): a = r.uniform(.7, 1.5); corta((sx * ancho * r.uniform(.36, .43), sy * fondo * .5, 0), (sx, sy * a, r.uniform(-.03, .08))); corta((sx * ancho * .5, sy * fondo * r.uniform(.22, .32), alto * .3), (sx, sy * r.uniform(.25, .5), r.uniform(-.04, .10)))
        corta((sx * ancho * r.uniform(.40, .46), 0, alto * .72), (sx, 0, r.uniform(.12, .34)))
    lado = r.choice((-1, 1)); corta((lado * ancho * .12, 0, alto), (lado * r.uniform(.9, 1.5), r.uniform(-.25, .1), 1)); corta((-lado * ancho * .22, 0, alto * r.uniform(.95, .99)), (-lado * r.uniform(1.3, 2.4), r.uniform(-.2, .2), 1)); corta((0, fondo * .1, alto * .97), (r.uniform(-.2, .2), r.uniform(.6, 1.1), 1))
    if plano: corta((0, -fondo * .36, alto * .92), (r.uniform(-.15, .15), -1, r.uniform(.45, .7)))
    me = bpy.data.meshes.new("cristal"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return me
def cartel(img, ancho, pos, color, nombre, padre, giro=0, fuerza=4., tinte=.0, mezcla=1.):
    im = bpy.data.images.load(str(img), check_existing=True); al = im.size[1] / im.size[0]; me = bpy.data.meshes.new(nombre); a, h = ancho / 2, ancho * al / 2; me.from_pydata([(-a, 0, -h), (a, 0, -h), (a, 0, h), (-a, 0, h)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    m = Nodos(nombre); t = m("TexImage", interpolation="Cubic"); t.image = im; c = m.color(tinte, t.outputs[0], color); v = m("Value"); v.name = "vida"; v.outputs[0].default_value = 1.; e = m("Emission", {0: c, 1: m.mat_("MULTIPLY", v.outputs[0], fuerza)}); s = m("MixShader", {0: m.mat_("MULTIPLY", t.outputs[1], m.mat_("MULTIPLY", m.mat_("MINIMUM", v.outputs[0], 1.), mezcla)), 1: m("BsdfTransparent"), 2: e}); me.materials.append(m.fin(s))
    o = pon(nombre, me, pos, giro); o.parent = padre; o.visible_shadow = False; return o, v
def fuego_mat(i, ta):
    """llama de animación: tres capas de color con el borde recortado, que suben, se tumban con la racha y se consumen"""
    m = Nodos(f"fuego{i}"); q = m("TexCoord").outputs[3]; x, y, z = m("SeparateXYZ", {0: q}).outputs[:3]; T, V, W = m("Value"), m("Value"), m("Value"); T.name, V.name, W.name = "tiempo", "vida", "racha"; t, v, w = T.outputs[0], V.outputs[0], W.outputs[0]
    h = m.mat_("DIVIDE", z, m.mat_("MAXIMUM", m.mat_("MULTIPLY", v, 2.25), .02)); sube = m("CombineXYZ", {0: x, 1: y, 2: m.mat_("SUBTRACT", z, m.mat_("MULTIPLY", t, 2.1))}).outputs[0]; n = m("TexNoise", {"Vector": m("VectorMath", {0: sube, 1: (i * 5.3, i * 2.1, 0)}, operation="ADD").outputs[0], "Scale": 1.35, "Detail": 2.}).outputs[1]; nx, ny, _ = m("SeparateXYZ", {0: n}).outputs[:3]
    hc = m.mat_("MAXIMUM", h, 0); dx = m.mat_("SUBTRACT", x, m.mat_("ADD", m.mat_("MULTIPLY", m.mat_("SUBTRACT", nx, .5), m.mat_("MULTIPLY", hc, 1.15)), m.mat_("MULTIPLY", w, m.mat_("POWER", hc, 1.6)))); dy = m.mat_("SUBTRACT", y, m.mat_("MULTIPLY", m.mat_("SUBTRACT", ny, .5), m.mat_("MULTIPLY", hc, 1.15)))
    r = m.mat_("SQRT", m.mat_("ADD", m.mat_("POWER", dx, 2.), m.mat_("POWER", dy, 2.))); R = m.mat_("MULTIPLY", m.mat_("POWER", m.mat_("MAXIMUM", m.mat_("SUBTRACT", 1, hc), 0), .80), m.rango(hc, -.05, .22, .30, .50)); lam = m.ruido(2.6, 2, .5, m("CombineXYZ", {0: x, 1: y, 2: m.mat_("SUBTRACT", m.mat_("MULTIPLY", z, .55), m.mat_("MULTIPLY", t, 2.6))}).outputs[0])
    k = m.mat_("SUBTRACT", m.mat_("SUBTRACT", 1, m.mat_("DIVIDE", r, m.mat_("MAXIMUM", R, .001))), m.mat_("MULTIPLY", m.rango(lam, .40, .66), m.mat_("MULTIPLY", hc, 1.25))); den = m.mat_("MULTIPLY", m.rango(k, .0, .10), m.mat_("MULTIPLY", m.mat_("GREATER_THAN", z, 0.), m.mat_("GREATER_THAN", v, .03)))
    c = m.rampa(m.mat_("ADD", k, m.mat_("MULTIPLY", m.mat_("SUBTRACT", .45, hc), .35)), (.04, (1., .085, .008)), (.24, (1., .25, .02)), (.46, (1., .52, .10)), (.78, (1., .84, .45))); m.a.links.new(m("VolumePrincipled", {"Density": 0., "Emission Color": c, "Emission Strength": m.mat_("MULTIPLY", den, 13.)}).outputs[0], m("OutputMaterial").inputs[1])
    anima(t, [(T0 - 1, 0 + i * 3.7), (T1 + 1, T1 - T0 + 2 + i * 3.7)]); anima(v, [(T0 - 1, 1.), (ta - .10, 1.), (ta + .02, 1.18), (ta + .16, .45), (ta + .30, 0.)]); anima(w, [(ta - 1.1, .06), (ta - .25, .55), (ta + .05, 1.5)]); curva_lineal(m.a); return m.mat
def humo_mat(i, ta):
    m = Nodos(f"humo{i}"); q = m("TexCoord").outputs[3]; x, y, z = m("SeparateXYZ", {0: q}).outputs[:3]; T, V = m("Value"), m("Value"); t, v = T.outputs[0], V.outputs[0]; n = m("TexNoise", {"Vector": m("CombineXYZ", {0: x, 1: m.mat_("ADD", y, i * 3.), 2: m.mat_("SUBTRACT", z, m.mat_("MULTIPLY", t, 1.5))}), "Scale": 1.1, "Detail": 3.}).outputs[1]; nx, ny, nz = m("SeparateXYZ", {0: n}).outputs[:3]; h = m.mat_("DIVIDE", z, 3.4)
    dx = m.mat_("SUBTRACT", x, m.mat_("ADD", m.mat_("MULTIPLY", m.mat_("SUBTRACT", nx, .42), m.mat_("MULTIPLY", h, 2.2)), m.mat_("MULTIPLY", h, .55))); dy = m.mat_("SUBTRACT", y, m.mat_("MULTIPLY", m.mat_("SUBTRACT", ny, .5), m.mat_("MULTIPLY", h, 2.2))); r = m.mat_("SQRT", m.mat_("ADD", m.mat_("POWER", dx, 2.), m.mat_("POWER", dy, 2.)))
    d = m.mat_("MULTIPLY", m.rango(r, m.mat_("ADD", .10, m.mat_("MULTIPLY", h, .42)), .0), m.mat_("MULTIPLY", m.rango(nz, .40, .62), m.mat_("MULTIPLY", m.rango(h, 1., .35), m.mat_("MULTIPLY", v, m.mat_("GREATER_THAN", z, 0))))); m.a.links.new(m("VolumePrincipled", {"Color": (.55, .66, .85), "Density": m.mat_("MULTIPLY", d, 5.5)}).outputs[0], m("OutputMaterial").inputs[1])
    anima(t, [(T0, 0.), (T1 + 1, T1 + 1 - T0)]); anima(v, [(ta + .10, 0.), (ta + .35, 1.), (ta + 1.3, .55), (ta + 2.6, 0.)]); curva_lineal(m.a); return m.mat
def brasero():
    """hierro y cuernos, al estilo de Freljord: pie de piedra, copa de ocho lados con remaches y cuatro cuernos que la abrazan"""
    M = Malla(); M.torno((0, 0, -.1), [(.62, 0), (.60, .16), (.46, .22), (.44, .36), (.30, .42)], 8, 1, .2); M.torno((0, 0, .28), [(.20, 0), (.10, .12), (.085, .40), (.13, .46), (.085, .52), (.10, .64)], 8, 0); M.torno((0, 0, .90), [(.12, 0), (.34, .08), (.56, .26), (.66, .46), (.72, .47), (.72, .54), (.58, .54), (.44, .34), (.1, .26)], 8, 0, .39, tapa=False)
    for k in range(8): a = k * math.pi / 4 + .39; M.piedra((math.cos(a) * .70, math.sin(a) * .70, 1.405), (.09, .09, .09), 3, sem=k)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4; c, s = math.cos(a), math.sin(a); M.cuerno([(c * d, s * d, z) for d, z in ((.18, .52), (.52, .66), (.86, 1.02), (.98, 1.46), (.90, 1.86), (.72, 2.10))], [.075, .10, .10, .080, .048, .008], 7, 2); M.torno((c * .80, s * .80, .90), [(.125, 0), (.135, .05), (.115, .10)], 8, 3)
    return M

def monta(plano="lago"):
    global T0, T1
    T0, T1 = tiempos(plano); fuego_vivo = plano == "lago"; limpia(); AIRE.update(lejos=520., bajo=11., densidad=.55, color=(.085, .185, .36), suelo=-1.); cielo(1.7, (.105, .225, .44), (.010, .030, .105), 1.25); sol(4.9, (.50, .72, 1.), 1.2).visible_glossy = False; sol(.3, (.50, .72, 1.), 1.2); sol(.75, (.38, .60, 1.), 12., B(-.75, .5, .55).normalized()); nv = nieve_mat(); te = terreno_mat(); ro = roca_mat(); hi = hielo_mat()
    relieves(te, nv); lago()
    # monolitos
    for i, d in enumerate(DATOS["losas"]):
        r = random.Random(40 + i); alto = 8.0 + r.uniform(-.5, 1.1) + (.9 if d["r"] in ("master", "diamond") else 0); base = pon(f"losa{i}", cristal(4.3, 2.4, alto, 11 + i), B(d["x"], 0, d["z"]), d["rot"][1] * 1., .035, 2); base.data.materials.append(hi); base.rotation_euler[0], base.rotation_euler[1] = r.uniform(-.03, .03), r.uniform(-.035, .035)
        e, ve = cartel(OUT / f"emblema-{d['r']}.png", 2.95, (0, -1.245, 4.45), COLOR[d["r"]], f"emb{i}", base, 0, 3.0, .10); n, vn = cartel(OUT / f"nombre-{i}.png", 3.75, (0, -1.22, 2.02), (.74, .91, 1.), f"nom{i}", base, 0, 4.2, 1.); ta = d["apaga"]
        l = punto(B(d["x"], 4.1, d["z"]), COLOR[d["r"]], 0, .5, f"alma{i}"); l.visible_camera = l.visible_transmission = l.visible_glossy = False; cam_ = {round(c[0]): c for c in DATOS["planos"][plano]["cam"]}
        if plano == "lago": ce, cn, cl_ = [(T0, .55), (ta, .55), (ta + .45, 1.25), (ta + 1.1, 1.)], [(T0, 0.), (ta + .10, 0.), (ta + .55, 1.)], [(T0, 14.), (ta, 14.), (ta + .6, 60.)]
        elif plano == "losas":  # se encienden cuando la cámara pasa por delante
            pa = [(f / FPS, math.exp(-((c[1] + mix(-2.6, 2.2, (f / FPS - T0) / (T1 - T0)) - d["x"]) / 4.2) ** 2)) for f, c in cam_.items() if f % 3 == 0]; ce, cn, cl_ = [(t, .55 + .75 * p) for t, p in pa], [(t, .42 + .58 * p) for t, p in pa], [(t, 30 + 120 * p) for t, p in pa]
        elif plano == "ocho": q = 28.5 + abs(i - 3.5) * .5; ce, cn, cl_ = [(T0, .45), (q, .45), (q + .25, 1.35), (q + .7, 1.05)], [(T0, .35), (q, .35), (q + .4, 1.)], [(T0, 14.), (q, 14.), (q + .25, 190.), (q + .8, 90.)]
        else: ce, cn, cl_ = [(T0, .45)], [(T0, .5 if plano == "grieta" else .28)], [(T0, 22.)]
        if i == 3 and plano == "grieta": ce, cn, cl_ = [(T0, .9), (37.6, 1.), (39.6, 2.2), (40.6, 5.)], [(T0, 1.), (40.6, 1.6)], [(T0, 60.), (37.55, 70.), (37.65, 190.), (38.5, 130.), (38.6, 380.), (39.2, 300.), (39.3, 900.), (39.6, 800.), (39.7, 1900.), (40.0, 1900.), (40.1, 5000.), (40.6, 16000.)]
        anima(ve.outputs[0], ce); anima(vn.outputs[0], cn)
        for t, w in cl_: l.data.energy = w; l.data.keyframe_insert("energy", frame=F(t))
        if i == 3 and plano in ("grieta", "hilo", "golpe"): rota(base, hi, plano, ro)
        if i == 3 and plano in ("hilo", "golpe"): e.hide_render = n.hide_render = True; l.data.energy = 0; l.data.animation_data_clear(); continue
        for k in range(r.randint(3, 5)):  # astillas a los pies
            a = r.uniform(0, 6.28); s = pon("astilla", cristal(r.uniform(.5, 1.1), r.uniform(.4, .8), r.uniform(1.0, 2.6), 100 + i * 9 + k, False), base.location + Vector((math.cos(a) * 2.0, abs(math.sin(a)) * 1.3 - .1, -.1)), a, .02); s.data.materials.append(hi); s.rotation_euler[1] = r.uniform(.15, .5); s.rotation_euler[2] = a
        M = Malla(); ic = _ico_(3); v = ic[0] * np.array([3.1, 2.1, .62]); v = v * (1 + ruido(ic[0] * 1.7, i + 3)[:, None] * .20); M.mete(v + np.array([0, .15, -.18]), ic[1]); M.objeto(f"monton{i}", [nv], liso=True, pos=base.location)
    # braseros, llamas, humo y su luz
    me = brasero().objeto("brasero", [pintado("hierro", ((.010, .012, .018), (.030, .034, .046), (.085, .090, .110)), .42, metal=.85, esc=4, desgaste=(.34, .36, .42)), roca_mat("pie", nieve=.72), pintado("cuerno", ((.10, .075, .055), (.34, .27, .20), (.62, .53, .42)), .5, (2, 2, .6), esc=3, desgaste=(.85, .78, .66)), pintado("laton", ((.10, .050, .012), (.32, .17, .045), (.62, .38, .12)), .35, metal=.9)], .012); me.hide_render = me.hide_viewport = True
    asc = luz_mat("ascua", (1., .20, .025), 6.); caja = bpy.data.meshes.new("caja"); caja.from_pydata([(x * 1.5, y * 1.0, z * 2.9) for z in (0, 1) for y in (-1, 1) for x in (-.62, 1)], [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
    for i, d in enumerate(DATOS["losas"]):
        c = B(d["x"], 0, d["z"] + 4.6); ta = d["apaga"]; r = random.Random(i); q = pon(f"brasero{i}", me.data, c, r.uniform(-.4, .4)); eb = .66 if plano in ("losas", "ocho", "grieta") else 1.; q.scale = (eb,) * 3;  # de cerca, más bajos: que los cuernos no tapen los nombres
        q.modifiers.new("b", "BEVEL").width = .012
        A = Malla(); [A.piedra((r.uniform(-.38, .38), r.uniform(-.38, .38), 1.28 + r.uniform(0, .10)), (.22, .2, .16), 0) for _ in range(16)]; ma = asc.copy(); A.objeto("ascuas", [ma], pos=c).scale = (eb,) * 3; em = ma.node_tree.nodes["luz"].inputs[1]; anima(em, [(T0, 7.), (ta, 7.), (ta + .5, 2.2), (ta + 2.5, .35)] if fuego_vivo else [(T0, .9 if plano == "losas" else .45)])
        if not fuego_vivo: continue
        f = pon(f"llama{i}", caja.copy(), c + Vector((0, 0, 1.30))); f.data.materials.append(fuego_mat(i, ta)); h = pon(f"humo{i}", caja.copy(), c + Vector((0, 0, 1.35))); h.scale = (1.2, 1.2, 1.35); h.data.materials.append(humo_mat(i, ta)); f.visible_shadow = h.visible_shadow = False
        for t, v in ((T0, True), (ta + .06, False), (ta + 2.7, True)): h.hide_render = v; h.keyframe_insert("hide_render", frame=round(F(t)))
        for t, v in ((T0, False), (ta + .34, True)): f.hide_render = v; f.keyframe_insert("hide_render", frame=round(F(t)))
        l = punto(c + Vector((0, 0, 2.15)), (1., .40, .10), 0, .28, f"fuego{i}"); l.visible_glossy = False  # en el hielo se refleja la llama, no el foco
        for k in range(int(F(T0)) - 1, int(F(T1)) + 2, 2): t = k / FPS; v = 1 if t < ta else max(0, 1 - (t - ta) / .26); l.data.energy = 560 * v * (.86 + .14 * math.sin(t * 11 + i * 5) * math.sin(t * 7.3 + i)); l.data.keyframe_insert("energy", frame=k)
        chispas(i, c, ta, r)
    orilla(ro, hi, nv);  cs = DATOS["planos"][plano]["cam"]; me_ = cs[len(cs) // 2]; nevada(B(me_[1] + (8 if plano == "lago" else 0), 9, me_[3] - (8 if plano == "lago" else 14)), (95, 80, 34), 15000, (2.2, -.6, -1.9), T0, T1, (.010, .034 if plano in ("lago", "ocho") else .022), .35)
    extra(plano, hi, nv, ro)
    foco = pon("foco", None); x3 = DATOS["losas"][3]
    for t, p in {"lago": ((17.3, B(-22, 2, 2)), (20.0, B(-21, 2.5, 2)), (24.0, B(-2, 3, 4))), "losas": [(c[0] / FPS, B(c[1] - .3, 2.9, -.012 * c[1] ** 2 + 4.2)) for c in DATOS["planos"]["losas"]["cam"][::6]], "ocho": ((28.1, B(0, 3, 3.5)), (33.5, B(0, 4, 2))), "grieta": ((T0, B(x3["x"], 3.5, x3["z"] + 1.2)),), "hilo": ((T0, B(-3.5, 3, 6)),), "golpe": ((T0, B(0, 2, 17)),)}[plano]: foco.location = p; foco.keyframe_insert("location", frame=F(t))
    nubes_a_camara(camara(plano, foco, {"lago": 1.2, "losas": .55, "ocho": 2., "grieta": .5, "hilo": 1.1, "golpe": .5}[plano]))
def rota(base, hi, plano, ro):
    """la losa de Nacho: primero se abre por dentro y luego estalla. Los trozos son los mismos en los dos planos"""
    ht = hielo_mat(True); piezas = trocea(base.data, 64, 9, (0, -.3, 4.3)); bpy.context.scene["rebotes"] = 26; base.hide_render = True; r = random.Random(4); Mw = base.matrix_basis if 0 else __import__("mathutils").Matrix.LocRotScale(base.location, base.rotation_euler, None); nu = Vector((0, -.2, 4.3))
    if plano == "grieta":  # corazón de luz que asoma por las grietas
        n = Malla(); ic = _ico_(2); n.mete(ic[0] * np.array([1.15, .55, 2.5]) + np.array(nu), ic[1]); w = Nodos("corazon"); fz = w("Value"); anima(fz.outputs[0], [(T0, 0.), (37.58, 0.), (37.63, .9), (38.5, .5), (38.6, 1.9), (39.2, 1.3), (39.3, 4.2), (39.6, 3.2), (39.7, 8.5), (40.0, 8.), (40.1, 24.), (40.25, 26.), (40.32, 60.), (40.6, 170.)]); m = w.fin(w("AddShader", {0: w("BsdfTransparent"), 1: w("Emission", {0: (.20, .60, 1.), 1: w.mat_("MULTIPLY", fz.outputs[0], w.mat_("POWER", w.mat_("SUBTRACT", 1., w("LayerWeight", {0: .5}).outputs[1]), 3.))})}), niebla=False); o = n.objeto("corazon", [m], liso=True); o.matrix_world = Mw; o.visible_shadow = False
        for t, v in ((T0, False), (37.6, True)): base.hide_render = v; base.keyframe_insert("hide_render", frame=round(F(t)))
    CRUJE = (37.6, 38.55, 39.25, 39.65, 40.05, 40.28); golpe = Vector((-.7, -1.2, 2.9)); orden = sorted(range(len(piezas)), key=lambda q: (piezas[q][1] - golpe).length + r.uniform(0, .9)); parte = {q: CRUJE[next(j for j, f in enumerate((.09, .24, .42, .62, .84, 1.)) if (n_ + 1) / len(piezas) <= f + 1e-9)] for n_, q in enumerate(orden)}  # cada crujido del sonido abre su tanda de trozos
    for k, (me, c) in enumerate(piezas):
        at = me.attributes.new("sitio", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.array([tuple(q.co + c) for q in me.vertices], np.float32).ravel()); me.materials.append(ht); o = pon("pieza", me); o.modifiers.new("b", "BEVEL").width = .02; d = c - nu; di = d.normalized() if d.length > .05 else Vector((0, -1, 0)); gi = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
        if plano == "grieta":
            ini = parte[k]
            for t, v in ((T0, True), (37.6, False)): o.hide_render = v; o.keyframe_insert("hide_render", frame=round(F(t)))
            for t, v in ((T0, .06), (ini - 1 / FPS, .06), (ini, 1.8), (ini + .35, 1.)): o.color = (v, v, v, 1); o.keyframe_insert("color", frame=F(t))
            for t in sorted([T0, 37.5, ini - .02, ini + .05, ini + .10] + [37.6 + q * .1 for q in range(31)]):
                a = max(0, t - ini); ab = min(1, a / .08) * .045 + a ** 1.7 * .045; te = max(0, t - 38.6) ** 2 * .008; o.location = Mw @ (c + di * ab + Vector((r.uniform(-te, te), r.uniform(-te, te), r.uniform(-te, te)))); e = base.rotation_euler.copy(); o.rotation_euler = (e[0] + gi.x * ab * .16, e[1] + gi.y * ab * .16, e[2] + gi.z * ab * .16); o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
        else:  # vuelan a cámara lenta, caen al hielo y resbalan
            v = (Mw.to_3x3() @ di) * r.uniform(5, 15) + Vector((r.uniform(-2, 2), r.uniform(-4, 1), r.uniform(2, 9))); v = v + Vector((0, 5, 0)) if plano == "golpe" else v; p = Mw @ c; ro_ = Vector(base.rotation_euler); dt = 1 / 30; mi = min(me.dimensions) if hasattr(me, "dimensions") else .3; ini = 40.6 if plano == "hilo" else 40.6
            fin = T1 if plano == "hilo" else 47.
            for q in range(int((fin - ini) * 30) + 2):
                if plano == "hilo" and q % 3 == 0 or (plano == "golpe" and q == int((fin - ini) * 30)): o.location = p; o.rotation_euler = ro_; o.keyframe_insert("location", frame=F(ini) + q); o.keyframe_insert("rotation_euler", frame=F(ini) + q)
                h = dt * (.55 if plano == "hilo" else 1.2); v = v + Vector((0, 0, -9.8)) * h; p = p + v * h; ro_ = ro_ + gi * h * 4 * min(1, v.length / 6)
                if p.z < .16: p.z = .16; v = Vector((v.x * .62, v.y * .62, abs(v.z) * .22)) if abs(v.z) > .6 else Vector((v.x * .95, v.y * .95, 0)); gi = gi * .6
        curva_lineal(o)
def polvo(pos, n, fuerza, t, dur, sem, color=(.85, .92, 1.), arriba=.35, tam=(.02, .07), brillo=.5, cae=False):
    """nube de cristales que sale despedida: puntos que se abren desde un sitio"""
    r = np.random.RandomState(sem); m = Nodos(f"polvo{sem}"); mat = m.fin(m("AddShader", {0: m("BsdfDiffuse", {0: color}), 1: m("Emission", {0: color, 1: brillo})}), niebla=False)
    for c in range(4):
        d = r.normal(size=(n // 4, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = d[:, 2] * .8 if cae else np.abs(d[:, 2]) * arriba + .04; P = d * (r.rand(len(d), 1) ** .6); o = puntos(f"polvo{sem}-{c}", P, (tam[0] + (tam[1] - tam[0]) * r.rand(len(P)) ** 3) / (fuerza * mix(.6, 1.2, c / 3)), mat); o.location = pos; o.visible_shadow = False
        for q in np.linspace(0, 1, 16):
            if cae: z = q * dur * .55; o.location = Vector(pos) + Vector((0, 0, max(-pos[2] + .1, 3.2 * z - 2.6 * z * z))); o.keyframe_insert("location", frame=F(t + q * dur))
            e = fuerza * mix(.6, 1.2, c / 3) * (1 - math.exp(-q * 3.2)) + .01; o.scale = (e, e, max(.01, e * (1 - q * .75))); o.keyframe_insert("scale", frame=F(t + q * dur))
        o.hide_render = True; o.keyframe_insert("hide_render", frame=round(F(t)) - 1); o.hide_render = False; o.keyframe_insert("hide_render", frame=round(F(t)))
def bruma(pos, t, dur, n=22, sem=4):
    """el hielo hecho polvo: una nube que se hincha, rueda sobre el lago y se deshace"""
    r = random.Random(sem); d = [Vector((r.gauss(0, 1), r.gauss(0, .5), abs(r.gauss(0, .45)) + .05)).normalized() for _ in range(n)]
    for o, v in zip(nubes([(0, 0, 0, 1)] * n, (.42, .66, 1.), (.045, .11, .26), denso=.55, sem=sem, vida=[(t - .05, 0.), (t, 1.), (t + dur * .22, .8), (t + dur * .8, .12), (t + dur, .02)]), d):
        g = r.uniform(5, 11); e0 = r.uniform(.8, 1.4)
        for q in range(13): u = q / 12; k = 1 - math.exp(-u * 3.4); o.location = pos + Vector((v.x * g * 1.3 * k, v.y * g * k, v.z * g * .55 * k * (1 - .45 * u))); o.scale = (e0 * mix(1., 5.6, k), 1, e0 * mix(.9, 3.0, k)); o.keyframe_insert("location", frame=F(t + u * dur)); o.keyframe_insert("scale", frame=F(t + u * dur))
def extra(plano, hi, nv, ro):
    if plano == "hilo":
        pu = [p for p in DATOS["punta"] if p[1] == 0 and T0 - .05 <= p[0] / FPS <= T1 + .05]; haz("subida", DATOS["subida"][:700], (.16, .52, 1.), .16, [(p[0] / FPS, p[2] / .5) for p in pu], 13., (.80, .93, 1.), True, T0, T1, 4.2); l = punto((0, 0, 0), (.30, .62, 1.), 0, .5, "punta")
        for p in pu[::2]: f = p[0]; l.location = B(*p[3:6]) + Vector((0, 0, .4)); l.data.energy = mix(5200, 9000, (f / FPS - T0) / (T1 - T0)) * (.85 + .15 * math.sin(f * 2.1) * math.sin(f * .9)); l.keyframe_insert("location", frame=f); l.data.keyframe_insert("energy", frame=f)
        l.visible_glossy = False; polvo(B(-3.5, 3.6, 3.4), 9000, 13, 40.6, 4.4, 1, cae=True); bruma(Vector(B(-3.5, 1.6, 4.2)), 40.6, 4.4)
    if plano == "golpe":
        o, v = emblema("platinum", 5.6, .030, .5); o.location = B(-.2, 2.15, 17); o.rotation_euler = (-.24, .20, -.22); anima(v, [(T0, 2.4), (65.5, 1.3), (67.0, .55), (69.1, .22)]); r = random.Random(8)
        for k in range(34):  # corona de hielo levantado por el golpe
            a = k * 2.399 + r.uniform(-.3, .3); d = r.uniform(1.5, 4.4); al = r.uniform(.5, 1.9) * (1.25 - d / 6); c = pon("corona", cristal(al * .55, al * .34, al, 700 + k, False), B(math.cos(a) * d, -.15, 17 + math.sin(a) * d * .75), 0, .015); c.data.materials.append(hi); di = Vector((math.cos(a), -math.sin(a) * .8, 1.1)).normalized(); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = di.to_track_quat("Z", "Y")
        gr = Malla()
        for k in range(22):  # grietas encendidas que corren por el hielo y se apagan
            a = k / 22 * 6.28 + r.uniform(-.15, .15); p = np.array([math.cos(a) * .8, -17 + math.sin(a) * .8, .018]); pt = [p]
            for q in range(r.randint(12, 24)): b = a + r.uniform(-1.05, 1.05); p = p + np.array([math.cos(b), math.sin(b), 0]) * r.uniform(.18, .62); pt.append(p)
            gr.cuerno(pt, [mix(.030, .003, j / (len(pt) - 1)) * r.uniform(.6, 1.3) for j in range(len(pt))], 4)
        m = luz_mat("grieta-roja", (1., .20, .06), 0.); anima(m.node_tree.nodes["luz"].inputs[1], [(T0, 34.), (65.5, 15.), (66.6, 5.), (69.1, 1.)]); gr.objeto("grietas", [m]); l = punto(B(0, .9, 17.6), (1., .26, .09), 0, .7, "brasa")
        for t, w in ((T0, 9000), (65.4, 2600), (66.6, 700), (69.1, 160)): l.data.energy = w; l.data.keyframe_insert("energy", frame=F(t))
        l = punto(B(0, 2.4, 19.5), (.25, .85, .95), 240, .8, "propia"); polvo(B(0, .3, 16.6), 4200, 8, T0 - .05, 4.2, 2, tam=(.012, .045)); polvo(B(0, .5, 17), 500, 7, T0 - .03, 3.4, 3, (1., .34, .08), .8, (.012, .03), 24.)
def relieves(te, nv, pueblo=None):
    """el fino junto al lago y el grande alrededor"""
    for n in ("lago", "grande"):
        cx, cz, l, k = GRID[n]; s = np.linspace(-.5, .5, k) * l; X, Z = np.meshgrid(cx + s, cz + s); H = cuadricula(n).astype(float).copy()
        if n == "lago": R = np.hypot(X, Z); H += paso(37, 46, R) * (ruido(np.stack([X * .35, Z * .35, X * 0], -1)) * .35 + .25); H[R < 36] = -.6
        malla_grid(f"t-{n}", X, -Z, H - (.15 if n == "grande" else 0), te if n == "grande" else (bpy.data.materials.get("suelo") or nieve_mat("suelo", roca=True)), (np.abs(X - GRID["lago"][0]) < 73) & (np.abs(Z - GRID["lago"][1]) < 73) if n == "grande" else None)
def _ico_(n):
    import comun; return comun._ico(n)
def chispas(i, c, ta, r):
    m = bpy.data.materials.get("chispa") or luz_mat("chispa", (1., .36, .06), 26., False); me = bpy.data.meshes.get("chispa")
    if not me: ic = _ico_(0); me = bpy.data.meshes.new("chispa"); me.from_pydata((ic[0] * .017).tolist(), [], ic[1]); me.materials.append(m)
    for k in range(13):
        t = T0 - r.uniform(0, 1.5)
        if k >= 9: t = ta - .02  # al apagarse suelta un puñado
        while t < min(ta + .02, T1):
            o = pon("ch", me); d = r.uniform(.9, 1.7); g = r.uniform(.9, 1.6) if k >= 9 else r.uniform(.1, .6); a = Vector((r.uniform(-.25, .25), r.uniform(-.25, .25), 1.5)); z = Vector((a.x + g + r.uniform(-.3, .4), a.y + r.uniform(-.5, .5), r.uniform(3.2, 5.6)))
            for q in range(6): u = q / 5; o.location = c + a.lerp(z, u) + Vector((math.sin(u * 7 + k) * .16, math.cos(u * 6 + k * 2) * .16, 0)); o.scale = [max(.001, (1 - u) ** .6 * r.uniform(.7, 1.3))] * 3; o.keyframe_insert("location", frame=F(t + u * d)); o.keyframe_insert("scale", frame=F(t + u * d))
            for q, v in ((t - .05, True), (t, False), (t + d, True)): o.hide_render = v; o.keyframe_insert("hide_render", frame=round(F(q)))
            t += d + r.uniform(.0, .5)
            if k >= 9: break
def lago():
    m = Nodos("lago"); ge = m("NewGeometry"); p = ge.outputs[0]; inc = m("SeparateXYZ", {0: ge.outputs[4]}); di = m("TexNoise", {"Vector": p, "Scale": .35, "Detail": 3.}).outputs[1]
    def dentro(pr):  # lo que está a cierta profundidad se desplaza con la mirada
        z = m.mat_("MAXIMUM", inc.outputs[2], .12); return m("CombineXYZ", {0: m.mat_("SUBTRACT", m("SeparateXYZ", {0: p}).outputs[0], m.mat_("MULTIPLY", m.mat_("DIVIDE", inc.outputs[0], z), pr)), 1: m.mat_("SUBTRACT", m("SeparateXYZ", {0: p}).outputs[1], m.mat_("MULTIPLY", m.mat_("DIVIDE", inc.outputs[1], z), pr)), 2: 0.}).outputs[0]
    def placas(v, esc, an, dis=2.6): return m.rango(m("TexVoronoi", {"Vector": m("VectorMath", {0: v, 1: m("VectorMath", {0: di, 1: (dis, dis, 0.)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0], "Scale": esc}, feature="DISTANCE_TO_EDGE").outputs[0], an, .0)
    g1, g2, g3 = placas(p, .13, .010), placas(p, .42, .013, 1.4), placas(dentro(.35), .13, .045); g4 = placas(dentro(.8), .24, .050, 1.8); zo = m.rango(m.ruido(.11, 4, .6, p, .6), .48, .66); g = m.mat_("MAXIMUM", g1, m.mat_("MULTIPLY", g2, m.mat_("MULTIPLY", zo, .8))); le = m.rango(m.ruido(.55, 5, .62, dentro(.5), .8), .50, .80)
    c = m.color(le, (.004, .016, .034), (.045, .120, .185)); c = m.color(m.mat_("MULTIPLY", g4, .20), c, (.18, .42, .58)); c = m.color(m.mat_("MULTIPLY", g3, .34), c, (.26, .52, .68)); c = m.color(m.mat_("MULTIPLY", g, .85), c, (.66, .84, .96))
    h = m.mat_("SUBTRACT", m.mat_("MULTIPLY", m.ruido(.8, 3, vec=p), .25), m.mat_("MULTIPLY", g, .25)); ice = m("BsdfPrincipled", {"Base Color": c, "Roughness": m.mat_("ADD", m.rango(m.ruido(1.4, 4, vec=p), .35, .75, .035, .17), m.mat_("MULTIPLY", g, .3)), "IOR": 1.45, "Specular IOR Level": .75, "Normal": m("Bump", {"Strength": .10, "Distance": .06, "Height": h})})
    ra = m("VectorMath", {0: p}, operation="LENGTH").outputs[1]; n = m.mat_("ADD", m.mat_("MULTIPLY", m.ruido(.10, 5, .62, p, 1.1), .78), m.mat_("MULTIPLY", m.ruido(.9, 4, vec=p), .22)); k = m.mat_("MAXIMUM", m.rango(n, .555, .635), m.rango(m.mat_("ADD", ra, m.mat_("MULTIPLY", n, 9.)), 37.5, 42.)); f = m.ruido(3.2, 4, vec=p)
    nv = m("BsdfPrincipled", {"Base Color": m.color(m.rango(n, .5, .75), (.52, .67, .90), (.82, .89, .98)), "Roughness": .62, "Subsurface Weight": .2, "Subsurface Scale": .15, "Normal": m("Bump", {"Strength": .5, "Distance": .16, "Height": m.mat_("ADD", m.mat_("MULTIPLY", k, .8), m.mat_("MULTIPLY", f, .22))})}); mat = m.fin(m("MixShader", {0: k, 1: ice, 2: nv}))
    a = np.arange(160) / 160 * 2 * math.pi; me = bpy.data.meshes.new("lago"); me.from_pydata([(math.cos(q) * 43, math.sin(q) * 43, .02) for q in a], [], [tuple(range(160))]); me.materials.append(mat); pon("lago", me)
def orilla(ro, hi, nv):
    r = random.Random(3); M = Malla()
    for k in range(150):
        a = r.uniform(0, 6.28); d = r.uniform(41, 56); x, z = math.cos(a) * d, math.sin(a) * d; t = r.uniform(.6, 1.6) if r.random() < .75 else r.uniform(2., 4.6); M.piedra(B(x, float(altura(x, z)) + t * .12, z), (t * r.uniform(.9, 1.5), t * r.uniform(.8, 1.2), t * r.uniform(.7, 1.15)), 0, sem=k)
    M.objeto("rocas", [ro], .05)
    for k in range(34):
        a = r.uniform(0, 6.28); d = r.uniform(38.5, 41.5); al = r.uniform(1.2, 4.6); o = pon("pincho", cristal(al * .34, al * .26, al, 300 + k, False), B(math.cos(a) * d, -.35, math.sin(a) * d), a + r.uniform(-.6, .6), .02); o.data.materials.append(hi); o.rotation_euler[0], o.rotation_euler[1] = r.uniform(-.4, .4), r.uniform(-.45, .45)
    ti = [abeto(s, 9., mats_abeto() if s == 0 else [bpy.data.materials["aguja"], bpy.data.materials["tronco"], nv]) for s in range(5)]; si = []
    while len(si) < 900:
        x, z = r.uniform(-170, 190), r.uniform(-215, 40); d = math.hypot(x, z)
        if d < 50 or (math.hypot(x + 35, z - 14) < 24) or (d < 62 and r.random() < .5): continue
        h = float(altura(x, z)); g = max(abs(float(altura(x + 2, z)) - h), abs(float(altura(x, z + 2)) - h)) / 2
        if g > .75 or h > 74 or r.random() < h / 95: continue
        si.append((x, z, r.uniform(.55, 1.25)))
    bosque(ti, si)
