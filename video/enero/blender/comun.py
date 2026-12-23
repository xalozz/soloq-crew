"""Piezas comunes de los planos en Blender: mallas hechas a mano, materiales pintados, cielo, relieve, abetos, nieve y cámara.
Ejes: el tráiler usa (x, y arriba, z); Blender, (x, y, z arriba). Aquí todo entra como en el tráiler y se pasa con B()."""
import json
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

AQUI = Path(__file__).resolve().parent; OUT = AQUI.parent.parent / "out" / "blender"; IMG = AQUI.parent / "img"; FPS = 30
DATOS = json.loads((OUT / "escena.json").read_text(encoding="utf-8"))
B = lambda x, y, z: Vector((x, -z, y))
mix = lambda a, b, k: a + (b - a) * k
paso = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
F = lambda t: t * FPS  # segundo del tráiler -> fotograma
# Retoques de encuadre sobre la cámara del tráiler: (segundo, grados hacia arriba, metros hacia atrás, metros de subida[, grados de más en el objetivo]). No cambian de lado nada de lo que suena
ENCUADRE = {"vuelo": ((3.4, 7.5, 0, 0), (10.8, 0, 0, 0)), "losas": ((24., 3.1, 0, 0), (28.1, 3.1, 0, 0)), "ocho": ((28.1, 3.4, 0, 0), (30.2, 0, 0, 0)), "grieta": ((33.5, 3.7, 0, 0), (36.8, 3.0, 0, 0), (39.4, 0, 0, 0)), "titulo": ((114.8, .5, 0, 24, 7), (119., .5, 0, 20, 7)), "cuesta": ((125.4, 0, 0, 0), (129.2, 2.6, 34, 6), (132., 2.6, 40, 7))}
def reencuadra():
    for p, cl in ENCUADRE.items():
        for c in DATOS["planos"][p]["cam"]:
            t = c[0] / FPS; a = cl[0][1:] if t <= cl[0][0] else cl[-1][1:]
            for x, y in zip(cl, cl[1:]):
                if x[0] <= t <= y[0]: k = float(paso(x[0], y[0], t)); a = [mix(m, n, k) for m, n in zip(x[1:], y[1:])]
            c[8] += a[3] if len(a) > 3 else 0; q = Quaternion((c[7], c[4], c[5], c[6])) @ Quaternion((1, 0, 0), math.radians(a[0])); v = q @ Vector((0, 0, a[1])); c[1] += v.x; c[2] += v.y + a[2]; c[3] += v.z; c[4:8] = [q.x, q.y, q.z, q.w]
reencuadra()

# ---------- relieve
GRID = {"grande": (0, -60, 1300, 1000), "pueblo": (175, 45, 190, 760), "lago": (0, 0, 150, 600)}
_h = {}
def cuadricula(n):
    if n not in _h: _h[n] = np.fromfile(OUT / f"relieve-{n}.f32", np.float32).reshape(GRID[n][3], GRID[n][3])
    return _h[n]
def altura(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    for n in ("pueblo", "lago", "grande"):
        cx, cz, l, k = GRID[n]; u, v = ((x - cx) / l + .5) * (k - 1), ((z - cz) / l + .5) * (k - 1)
        if n == "grande" or (np.all(u >= 0) and np.all(v >= 0) and np.all(u < k - 1) and np.all(v < k - 1)): break
    h = cuadricula(n); u, v = np.clip(u, 0, k - 1.001), np.clip(v, 0, k - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    return (h[j, i] * (1 - a) + h[j, i + 1] * a) * (1 - b) + (h[j + 1, i] * (1 - a) + h[j + 1, i + 1] * a) * b

def ruido(p, s=0):  # ruido suave en 3D, -1 a 1, para dar forma a las mallas
    p = np.asarray(p, float) + s * 17.13; i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    def h(q): n = (q[..., 0] * 374761393 + q[..., 1] * 668265263 + q[..., 2] * 2147483647) & 0xFFFFFFFF; n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF; return ((n ^ (n >> 16)) & 0xFFFF) / 65535 * 2 - 1
    for d in range(8): o = np.array([d & 1, d >> 1 & 1, d >> 2 & 1]); r = r + h(i + o) * np.prod(np.where(o, f, 1 - f), -1)
    return r

# ---------- mallas
class Malla:
    """Junta muchas piezas en un solo objeto. Cada pieza lleva su material y un tono al azar, como si se hubiera pintado una a una."""
    def __init__(s): s.v, s.f, s.m, s.t, s.n = [], [], [], [], 0
    def mete(s, v, f, m=0, tono=None):
        v = np.asarray(v, float); s.v.append(v); s.f += [tuple(int(i) + s.n for i in c) for c in f]; s.m += [m] * len(f); s.t += [random.random() if tono is None else tono] * len(v); s.n += len(v)
    def caja(s, c, t, rot=None, m=0, jit=.04, tono=None, cu=(1, 1)):
        """caja con las esquinas movidas a mano; cu = cuánto se estrecha arriba (x, y)"""
        q = np.array([[x, y, z] for z in (-.5, .5) for y in (-.5, .5) for x in (-.5, .5)]); q[4:, 0] *= cu[0]; q[4:, 1] *= cu[1]
        q = q * np.array(t) + (np.random.rand(8, 3) - .5) * jit * min(t) * 2
        if rot is not None: q = q @ np.array(rot).T
        s.mete(q + np.array(c), [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m, tono)
    def piedra(s, c, t, m=0, tono=None, sem=None):
        r = np.random.RandomState(sem if sem is not None else random.randrange(1 << 30)); ic = _ico(1); d = ic[0] * (1 + (r.rand(len(ic[0]), 1) - .5) * .35); d = np.sign(d) * np.abs(d) ** .8; a = r.rand() * 6.28
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); s.mete(d @ R.T * np.array(t) / 2 + np.array(c), ic[1], m, tono)
    def torno(s, c, perfil, n=10, m=0, giro=0, tono=None, tapa=True):
        p = np.array(perfil, float); a = np.arange(n) / n * 2 * math.pi + giro; v = np.concatenate([np.stack([np.cos(a) * r, np.sin(a) * r, np.full(n, z)], 1) for r, z in p]) + np.array(c)
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(p) - 1) for j in range(n)]
        if tapa: f += [tuple(range(n))[::-1], tuple(range((len(p) - 1) * n, len(p) * n))]
        s.mete(v, f, m, tono)
    def cuerno(s, pts, radios, n=7, m=0, tono=None):
        """tubo que sigue unos puntos y se afila: cuernos, vigas curvas, ramas"""
        P = np.array(pts, float); v = []
        for i, q in enumerate(P):
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); a = np.arange(n) / n * 2 * math.pi
            v.append(q + radios[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]
        s.mete(np.concatenate(v), f, m, tono)
    def objeto(s, nombre, mats, bisel=0, liso=False, col=None, pos=None, giro=0, seg=2):
        me = bpy.data.meshes.new(nombre); me.from_pydata(np.concatenate(s.v).tolist(), [], s.f); me.polygons.foreach_set("material_index", np.array(s.m, np.int32)); at = me.attributes.new("tono", "FLOAT", "POINT"); at.data.foreach_set("value", np.array(s.t, np.float32)); me.update()
        for m in mats: me.materials.append(m)
        if liso is not False: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool) if liso is True else np.isin(np.array(s.m), liso))
        return pon(nombre, me, pos, giro, bisel, seg, col)
def pon(nombre, me, pos=None, giro=0, bisel=0, seg=2, col=None):
    o = bpy.data.objects.new(nombre, me); (col or bpy.context.scene.collection).objects.link(o)
    if pos is not None: o.location = pos
    o.rotation_euler = (0, 0, giro)
    if bisel: b = o.modifiers.new("bisel", "BEVEL"); b.width = bisel; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(38); b.harden_normals = False
    return o
_i = {}
def _ico(n):
    if n not in _i:
        import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n + 1, radius=1); bm.verts.index_update(); _i[n] = (np.array([v.co[:] for v in bm.verts]), [tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
    return _i[n]
def rot(rx=0, ry=0, rz=0): return np.array((Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X")))
def malla_grid(nombre, X, Y, Z, mat, quita=None):
    n, k = X.shape; me = bpy.data.meshes.new(nombre); v = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32); i = np.arange(n * k).reshape(n, k); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    if quita is not None: q = q[~quita[:-1, :-1].reshape(-1)]
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); me.materials.append(mat); return pon(nombre, me)

# ---------- materiales
def manto(m, p, no):
    """dónde se agarra la nieve y dónde asoma la roca: en lo empinado se escurre ladera abajo en regueros"""
    n1 = m.ruido(.045, 6, .6, p, .5); n2 = m.ruido(.5, 4, .6, p); re = m.ruido(.30, 5, .62, m("VectorMath", {0: p, 1: (1., 1., .20)}, operation="MULTIPLY").outputs[0], .35); fi = m.ruido(1.5, 5, .66, p, .4)
    s = m.mat_("ADD", m.mat_("MULTIPLY", m.mat_("SUBTRACT", n1, .5), .34), m.mat_("ADD", m.mat_("MULTIPLY", m.mat_("SUBTRACT", re, .5), .46), m.mat_("MULTIPLY", m.mat_("SUBTRACT", fi, .5), .24)))
    return m.rango(m.mat_("ADD", no, s), .60, .70), n1, n2
class Nodos:
    """m = Nodos('nombre'); x = m('ShaderNodeTexNoise', {'Scale': 3}, noise_dimensions='4D'); las entradas aceptan valores o salidas de otros nodos"""
    def __init__(s, nombre=None, arbol=None):
        if arbol is None: s.mat = bpy.data.materials.new(nombre); s.mat.use_nodes = True; arbol = s.mat.node_tree
        s.a = arbol; s.a.nodes.clear()
    def __call__(s, tipo, ent=None, **pr):
        n = s.a.nodes.new("ShaderNode" + tipo if not tipo.startswith("Node") else tipo)
        for k, v in pr.items(): setattr(n, k, v)
        for k, v in (ent or {}).items():
            e = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.a.links.new(v, e)
            elif isinstance(v, bpy.types.Node): s.a.links.new(v.outputs[0], e)
            else: e.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and e.type == "RGBA" else v
        return n
    def mat_(s, op, a, b=0, c=None): return s("Math", {0: a, 1: b, **({2: c} if c is not None else {})}, operation=op).outputs[0]
    def rango(s, x, a, b, c=0, d=1, tipo="SMOOTHSTEP"): return s("MapRange", {0: x, 1: a, 2: b, 3: c, 4: d}, interpolation_type=tipo).outputs[0]
    def color(s, k, a, b, modo="MIX"): return s("Mix", {0: k, 6: a, 7: b}, data_type="RGBA", blend_type=modo).outputs[2]
    def rampa(s, x, *pts):
        n = s("ValToRGB", {0: x}); r = n.color_ramp
        while len(r.elements) < len(pts): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, pts): e.position = p; e.color = (*c, 1) if len(c) == 3 else c
        return n.outputs[0]
    def ruido(s, esc, det=3, rug=.55, vec=None, dist=0, w=None):
        e = {"Scale": esc, "Detail": det, "Roughness": rug, "Distortion": dist}
        if vec is not None: e["Vector"] = vec
        if w is not None: e["W"] = w
        return s("TexNoise", e, noise_dimensions="4D" if w is not None else "3D").outputs[0]
    def fin(s, sup, vol=None, niebla=True):
        """salida con niebla: lo lejano y lo bajo se funde con el color del aire (solo lo que ve la cámara)"""
        if niebla:
            g = s("Group"); g.node_tree = NIEBLA(); s.a.links.new(sup if isinstance(sup, bpy.types.NodeSocket) else sup.outputs[0], g.inputs[0]); sup = g.outputs[0]
        o = s("OutputMaterial"); s.a.links.new(sup if isinstance(sup, bpy.types.NodeSocket) else sup.outputs[0], o.inputs[0])
        if vol is not None: s.a.links.new(vol if isinstance(vol, bpy.types.NodeSocket) else vol.outputs[0], o.inputs[1])
        return s.mat
def tiempos(plano): return DATOS["planos"][plano]["t"]
AIRE = {"lejos": 520., "bajo": 14., "densidad": .55, "color": (.055, .115, .235), "calido": (.0, .0, .0), "suelo": 0.}
def NIEBLA():
    g = bpy.data.node_groups.get("Niebla")
    if g: return g
    g = bpy.data.node_groups.new("Niebla", "ShaderNodeTree"); g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader"); g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    m = Nodos(arbol=g); e, o = m("NodeGroupInput"), m("NodeGroupOutput"); d = m("CameraData").outputs[2]; z = m("SeparateXYZ", {0: m("NewGeometry").outputs[0]}).outputs[2]
    lejos = m.mat_("SUBTRACT", 1, m("Math", {0: 2.71828, 1: m.mat_("DIVIDE", d, -AIRE["lejos"])}, operation="POWER")); bajo = m.mat_("MULTIPLY", m.rango(z, AIRE["suelo"] + AIRE["bajo"], AIRE["suelo"], tipo="SMOOTHSTEP"), m.rango(d, 25, 170, 0, AIRE["densidad"]))
    k = m.mat_("MULTIPLY", m.mat_("MAXIMUM", lejos, bajo), m("LightPath").outputs[0]); em = m("Emission", {0: AIRE["color"], 1: 1.0}); g.links.new(m("MixShader", {0: k, 1: e.outputs[0], 2: em}).outputs[0], o.inputs[0]); return g

def nieve_mat(nombre="nieve", tinte=(.80, .87, .97), brillo=True, relieve=1., roca=False):
    m = Nodos(nombre); p = m("NewGeometry").outputs[0]; g = m.ruido(.35, 3, vec=p); f = m.ruido(5.5, 4, vec=p); t = m.color(m.rango(g, .35, .7), (.60, .72, .92), tinte)
    t = m.color(m("Attribute", attribute_name="calle").outputs[2], t, (.20, .25, .36)); w = 0.
    if roca:  # en lo empinado asoma la misma roca que en la montaña, para que no se note dónde acaba el terreno fino
        k, n1, n2 = manto(m, p, m("SeparateXYZ", {0: m("NewGeometry").outputs[1]}).outputs[2]); t = m.color(k, m.rampa(m.mat_("ADD", m.mat_("MULTIPLY", n1, .6), m.mat_("MULTIPLY", n2, .4)), (.32, (.030, .042, .075)), (.52, (.070, .092, .145)), (.70, (.150, .185, .26))), t); w = m.mat_("MULTIPLY", .25, k)
    b = m("Bump", {"Strength": .22 * relieve, "Distance": .12, "Height": m.mat_("ADD", m.mat_("MULTIPLY", g, .8), m.mat_("MULTIPLY", f, .25))}); s = m("BsdfPrincipled", {"Base Color": t, "Roughness": .62, "Normal": b, "Subsurface Weight": w if roca else .25, "Subsurface Radius": (.25, .45, .8), "Subsurface Scale": .25, "Sheen Weight": .25, "Sheen Roughness": .4})
    if brillo:  # destellos de los cristales
        c = m("TexVoronoi", {"Vector": p, "Scale": 26.}).outputs[1]; k = m.mat_("GREATER_THAN", m("SeparateColor", {0: c}).outputs[0], .965); m.a.links.new(m.mat_("SUBTRACT", .62, m.mat_("MULTIPLY", k, .5)), s.inputs["Roughness"])
    return m.fin(s)
def roca_mat(nombre="roca", a=(.050, .062, .090), b=(.150, .175, .225), nieve=.55):
    """roca pintada: tres tonos, planos grandes y nieve en todo lo que mira hacia arriba"""
    m = Nodos(nombre); ge = m("NewGeometry"); p = ge.outputs[0]; v = m("TexVoronoi", {"Vector": p, "Scale": .55}, feature="F1"); n = m.ruido(1.3, 5, .6, p, .6); c = m.rampa(m.mat_("ADD", m.mat_("MULTIPLY", n, .75), m.mat_("MULTIPLY", v.outputs[0], .25)), (.30, a), (.52, tuple(mix(x, y, .45) for x, y in zip(a, b))), (.72, b))
    h = m("Bump", {"Strength": .55, "Distance": .5, "Height": n}); up = m("SeparateXYZ", {0: h.outputs[0]}).outputs[2]; k = m.rango(m.mat_("ADD", up, m.mat_("MULTIPLY", m.mat_("SUBTRACT", m.ruido(.8, 4, vec=p), .5), .55)), nieve, nieve + .12)
    s = m("BsdfPrincipled", {"Base Color": m.color(k, c, (.80, .87, .97)), "Roughness": m.rango(k, 0, 1, .72, .6), "Normal": h}); return m.fin(s)
def terreno_mat(nombre="terreno"):
    m = Nodos(nombre); ge = m("NewGeometry"); p = ge.outputs[0]; no = m("SeparateXYZ", {0: ge.outputs[1]}).outputs[2]; ve = m("TexVoronoi", {"Vector": p, "Scale": .07}, feature="F1").outputs[0]
    k, n1, n2 = manto(m, p, no); r = m.rampa(m.mat_("ADD", m.mat_("MULTIPLY", n1, .6), m.mat_("MULTIPLY", n2, .4)), (.32, (.030, .042, .075)), (.52, (.070, .092, .145)), (.70, (.150, .185, .26)))
    s = m.color(m.rango(m.ruido(.12, 4, vec=p), .35, .68), (.56, .69, .92), (.84, .90, .98)); b = m("Bump", {"Strength": m.rango(k, 0, 1, .75, .28), "Distance": m.rango(k, 0, 1, 2.2, .35), "Height": m.mat_("ADD", m.mat_("MULTIPLY", n1, .6), m.mat_("ADD", m.mat_("MULTIPLY", n2, .3), m.mat_("MULTIPLY", ve, .35)))})
    return m.fin(m("BsdfPrincipled", {"Base Color": m.color(k, r, s), "Roughness": .7, "Normal": b, "Sheen Weight": .15}))
def pintado(nombre, tonos, rug=.7, veta=(1, 1, 1), esc=2.2, metal=0, desgaste=None, relieve=.35):
    """material pintado a mano: 3 tonos, veta estirada, cada pieza con su tono y los cantos aclarados"""
    m = Nodos(nombre); t = m("Attribute", attribute_name="tono").outputs[2]; q = m("TexCoord").outputs[3]; q = m("VectorMath", {0: q, 1: veta}, operation="MULTIPLY").outputs[0]; q = m("VectorMath", {0: q, 1: m("CombineXYZ", {0: m.mat_("MULTIPLY", t, 37.), 1: m.mat_("MULTIPLY", t, 11.), 2: m.mat_("MULTIPLY", t, 23.)})}, operation="ADD").outputs[0]
    n = m.ruido(esc, 4, .6, q, .8); c = m.rampa(m.mat_("ADD", m.mat_("MULTIPLY", n, .72), m.mat_("MULTIPLY", t, .28)), (.28, tonos[0]), (.50, tonos[1]), (.74, tonos[2]))
    gt = m.rango(m.ruido(esc * 3.1, 3, .6, q), .64, .80, 0, .45); c = m.color(gt, c, desgaste or tuple(min(1, x * 1.9 + .03) for x in tonos[2]))
    return m.fin(m("BsdfPrincipled", {"Base Color": c, "Roughness": rug, "Metallic": metal, "Normal": m("Bump", {"Strength": relieve, "Distance": .03, "Height": n})}))
def luz_mat(nombre, color, fuerza, niebla=True):
    m = Nodos(nombre); e = m("Emission", {0: color, 1: fuerza}); e.name = "luz"; return m.fin(e, niebla=niebla)
def anima(sock, claves, interp="LINEAR"):
    """claves = [(segundo, valor)]"""
    for t, v in claves: sock.default_value = v; sock.keyframe_insert("default_value", frame=F(t))
def curva_lineal(id_):
    ac = id_.animation_data and id_.animation_data.action
    if not ac: return
    for l in ac.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = "LINEAR"

# ---------- cielo, luna y estrellas
LUNA = B(.52, .40, -.76).normalized()
def cielo(aurora=1., horizonte=(.060, .125, .26), cenit=(.0045, .011, .040), fuerza=1., giro=0.):
    w = bpy.data.worlds.new("cielo"); bpy.context.scene.world = w; w.use_nodes = True; m = Nodos(arbol=w.node_tree); d = m("TexCoord").outputs[0]; d = m("VectorMath", {0: d}, operation="NORMALIZE").outputs[0]; x, y, z = m("SeparateXYZ", {0: d}).outputs[:3]
    c = m.rampa(m.mat_("MAXIMUM", z, 0), (0, horizonte), (.16, tuple(mix(a, b, .52) for a, b in zip(horizonte, cenit))), (.55, cenit))
    # aurora: cortinas verticales que se ondulan, verdes abajo y violetas arriba
    AU = m("Value"); AU.name = "aurora"; AU.outputs[0].default_value = aurora; u = m.mat_("ADD", m.mat_("ARCTAN2", x, y), giro); on = m.ruido(2.2, 3, vec=m("CombineXYZ", {0: u, 1: 0., 2: 3.1}), w=0.); alt = m.mat_("ADD", z, m.mat_("MULTIPLY", m.mat_("SUBTRACT", on, .5), .42)); ra = m.ruido(26, 2, vec=m("CombineXYZ", {0: m.mat_("ADD", u, m.mat_("MULTIPLY", on, .5)), 1: m.mat_("MULTIPLY", z, .05), 2: 0.}))
    k = m.mat_("MULTIPLY", m.mat_("MULTIPLY", m.rango(alt, .10, .22), m.rango(alt, .62, .20)), m.mat_("MULTIPLY", m.rango(ra, .30, .80, .25, 1), m.rango(m.ruido(1.1, 2, vec=m("CombineXYZ", {0: u, 1: 5., 2: 0.})), .42, .66))); au = m.rampa(alt, (.14, (.05, .95, .55)), (.30, (.08, .62, .78)), (.52, (.42, .18, .85)))
    # estrellas y halo de la luna
    vo = m("TexVoronoi", {"Vector": d, "Scale": 150.}); es = m.mat_("MULTIPLY", m.rango(vo.outputs[0], .10, .02), m.mat_("MULTIPLY", m.mat_("GREATER_THAN", m("SeparateColor", {0: vo.outputs[1]}).outputs[0], .62), m.rango(z, .03, .25)))
    l = m("VectorMath", {0: d, 1: tuple(LUNA)}, operation="DOT_PRODUCT").outputs[1]; ha = m.mat_("ADD", m.mat_("MULTIPLY", m.mat_("POWER", m.mat_("MAXIMUM", l, 0), 40.), .16), m.mat_("MULTIPLY", m.mat_("POWER", m.mat_("MAXIMUM", l, 0), 700.), .5)); di = m.rango(l, .99935, .9996, 0, 14)
    cam = m("LightPath").outputs[0]; s = m("AddShader", {0: m("Background", {0: c, 1: fuerza}), 1: m("Background", {0: au, 1: m.mat_("MULTIPLY", k, m.mat_("MULTIPLY", AU.outputs[0], .55))})}); s = m("AddShader", {0: s, 1: m("Background", {0: (.75, .86, 1.), 1: m.mat_("ADD", m.mat_("MULTIPLY", m.mat_("ADD", es, di), cam), ha)})}); m.a.links.new(s.outputs[0], m("OutputWorld").inputs[0]); w["aurora"] = aurora; return w
def sol(fuerza=2.2, color=(.60, .77, 1.), angulo=1.2, dir_=None):
    l = bpy.data.lights.new("luna", "SUN"); l.energy = fuerza; l.color = color; l.angle = math.radians(angulo); o = pon("luna", l); o.rotation_euler = (dir_ or LUNA).to_track_quat("Z", "Y").to_euler(); return o
def punto(pos, color, w, radio=.3, nombre="punto"):
    l = bpy.data.lights.new(nombre, "POINT"); l.energy = w; l.color = color; l.shadow_soft_size = radio; o = pon(nombre, l, pos); return o

# ---------- abetos con nieve
def abeto(sem=0, alto=9., mats=None, pisos=None):
    r = random.Random(sem); np.random.seed(sem); M = Malla(); k = pisos or r.randint(6, 8); R = alto * r.uniform(.25, .30); M.torno((0, 0, 0), [(alto * .035, -.6), (alto * .028, alto * .3), (alto * .008, alto * .95)], 7, 1)
    for i in range(k):
        a = i / k; z0 = alto * mix(.13, .90, a ** .92); re = R * (1 - a) ** .85 + alto * .018; h = alto * mix(.24, .15, a); n = 2 * max(7, int(13 - a * 5)); g = r.random() * 6; an = np.arange(n) / n * 2 * math.pi + g; pu = np.where(np.arange(n) % 2, .70, 1.) * (1 + (np.random.rand(n) - .5) * .22)
        for q, (me, su, enc) in enumerate(((0, 0, 1.), (2, alto * .020, .86))):  # rama y, encima, su nieve
            f0 = np.stack([np.cos(an) * re * pu * enc, np.sin(an) * re * pu * enc, z0 - re * .26 * pu * (1 if not q else .82) + su + (np.random.rand(n) - .5) * .08], 1); f1 = np.stack([np.cos(an) * re * .52 * enc, np.sin(an) * re * .52 * enc, np.full(n, z0 + h * .28 + su * 1.5)], 1); f2 = np.stack([np.cos(an) * re * .13, np.sin(an) * re * .13, np.full(n, z0 + h * .92 + su)], 1); ba = np.stack([np.cos(an) * re * .3, np.sin(an) * re * .3, np.full(n, z0 - re * .02 + su * .5)], 1)
            M.mete(np.concatenate([ba, f0, f1, f2, [[0, 0, z0 + h * 1.15 + su]]]), [(i0 * n + j, i0 * n + (j + 1) % n, (i0 + 1) * n + (j + 1) % n, (i0 + 1) * n + j) for i0 in range(3) for j in range(n)] + [(3 * n + j, 3 * n + (j + 1) % n, 4 * n) for j in range(n)], me, r.random())
    o = M.objeto(f"abeto{sem}", mats); o.hide_render = o.hide_viewport = True; return o
def mats_abeto(): return [pintado("aguja", ((.006, .020, .022), (.014, .046, .044), (.035, .085, .070)), .75, esc=1.6), pintado("tronco", ((.020, .013, .012), (.045, .030, .026), (.085, .060, .050)), .85, (6, 6, 1)), bpy.data.materials.get("nieve") or nieve_mat()]
def bosque(tipos, sitios, col=None):
    for i, (x, z, e) in enumerate(sitios):
        q = random.Random(i * 7 + 1); o = pon(f"b{i}", tipos[q.randrange(len(tipos))].data, B(x, float(altura(x, z)) - .25, z), q.random() * 6.28, col=col); o.scale = (e * q.uniform(.9, 1.1), e * q.uniform(.9, 1.1), e * q.uniform(.9, 1.15)); o.rotation_euler[0] = q.uniform(-.05, .05); o.rotation_euler[1] = q.uniform(-.05, .05)

# ---------- nieve que cae: esferas instanciadas desde una malla de puntos
def puntos(nombre, P, radios, mat):
    me = bpy.data.meshes.new(nombre); me.from_pydata(np.asarray(P).tolist(), [], []); a = me.attributes.new("radio", "FLOAT", "POINT"); a.data.foreach_set("value", np.asarray(radios, np.float32)); o = pon(nombre, me); g = bpy.data.node_groups.new(nombre, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = g.nodes; e, s = n.new("NodeGroupInput"), n.new("NodeGroupOutput"); mp = n.new("GeometryNodeMeshToPoints"); at = n.new("GeometryNodeInputNamedAttribute"); at.data_type = "FLOAT"; at.inputs[0].default_value = "radio"; sm = n.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat
    L = g.links.new; L(e.outputs[0], mp.inputs["Mesh"]); L(at.outputs[0], mp.inputs["Radius"]); L(mp.outputs[0], sm.inputs[0]); L(sm.outputs[0], s.inputs[0]); mo = o.modifiers.new("puntos", "NODES"); mo.node_group = g; me.materials.append(mat); return o
def nevada(centro, caja, n, vel, t0, t1, radio=(.010, .030), fuerza=.5, capas=3, sem=5):
    m = Nodos("copo"); mat = m.fin(m("AddShader", {0: m("BsdfDiffuse", {0: (.9, .95, 1.)}), 1: m("Emission", {0: (.55, .72, 1.), 1: fuerza})}), niebla=False)
    for c in range(capas):
        r = np.random.RandomState(sem + c); P = (r.rand(n // capas, 3) - .5) * np.array(caja); ra = radio[0] + (radio[1] - radio[0]) * r.rand(len(P)) ** 2.2; o = puntos(f"copos{c}", P, ra, mat); o.visible_shadow = False; v = np.array(vel) * mix(.75, 1.3, c / max(1, capas - 1)); q = Vector(centro)
        for t in (t0 - .5, t1 + .5): o.location = q + Vector(v * (t - (t0 + t1) / 2)); o.keyframe_insert("location", frame=F(t))
        curva_lineal(o)

# ---------- cámara: la misma del tráiler, fotograma a fotograma
def camara(plano, foco=None, apertura=2.8):
    cd = bpy.data.cameras.new("cam"); c = pon("cam", cd); bpy.context.scene.camera = c; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24; cd.clip_end = 4000; c.rotation_mode = "QUATERNION"; X = Quaternion((1, 0, 0), math.pi / 2); ant = None
    for f, x, y, z, qx, qy, qz, qw, fov in DATOS["planos"][plano]["cam"]:
        q = X @ Quaternion((qw, qx, qy, qz)); q = -q if ant is not None and q.dot(ant) < 0 else q; ant = q; c.location = B(x, y, z); c.rotation_quaternion = q; cd.lens = 12 / math.tan(math.radians(fov) / 2)
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
    curva_lineal(c); curva_lineal(cd)
    if foco is not None: cd.dof.use_dof = True; cd.dof.aperture_fstop = apertura; cd.dof.focus_object = foco
    return c
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(7); np.random.seed(7)

# ---------- piezas de los demás planos
def emblema(rango, ancho, grosor=.09, emite=.35, vida=None):
    """emblema con volumen: cara en relieve, canto y espalda, con el metal y el cristal pintados con su propia imagen"""
    z = np.load(OUT / f"relieve-{rango}.npz"); h, k, al = z["alto"], z["masc"], float(z["al"]); ny, nx = h.shape; X, Z = np.meshgrid((np.linspace(0, 1, nx) - .5) * ancho, (.5 - np.linspace(0, 1, ny)) * ancho * al); g = ancho * grosor; dentro = k > .5; i = np.arange(ny * nx).reshape(ny, nx); c = dentro[:-1, :-1] & dentro[1:, :-1] & dentro[1:, 1:] & dentro[:-1, 1:]
    V = np.concatenate([np.stack([X, -h * g, Z], -1).reshape(-1, 3), np.stack([X, np.full_like(X, g * .55), Z], -1).reshape(-1, 3)]); N = ny * nx; q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1)[c]; fr = q; tr = q[:, ::-1] + N; lados = []
    cc = np.pad(c, 1)
    for (dy, dx), (a, b) in {(-1, 0): (3, 0), (1, 0): (1, 2), (0, -1): (0, 1), (0, 1): (2, 3)}.items(): bo = c & ~cc[1 + dy:1 + dy + c.shape[0], 1 + dx:1 + dx + c.shape[1]]; e = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1)[bo]; lados.append(np.stack([e[:, b], e[:, a], e[:, a] + N, e[:, b] + N], -1))
    F_ = np.concatenate([fr, tr] + lados); us, inv = np.unique(F_, return_inverse=True); V = V[us]; F_ = inv.reshape(F_.shape); me = bpy.data.meshes.new(f"emblema-{rango}"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F_.size); me.loops.foreach_set("vertex_index", F_.ravel().astype(np.int32)); me.polygons.add(len(F_)); me.polygons.foreach_set("loop_start", np.arange(0, F_.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F_), bool))
    m = Nodos(f"emblema-{rango}"); p = m("TexCoord").outputs[3]; x, _, zz = m("SeparateXYZ", {0: p}).outputs[:3]; uv = m("CombineXYZ", {0: m.mat_("ADD", m.mat_("DIVIDE", x, ancho), .5), 1: m.mat_("ADD", m.mat_("DIVIDE", zz, ancho * al), .5)}); t = m("TexImage", {"Vector": uv}, interpolation="Cubic", extension="EXTEND"); t.image = bpy.data.images.load(str(OUT / f"emblema-{rango}.png"), check_existing=True); v = m("Value"); v.name = "vida"; v.outputs[0].default_value = emite
    s = m("BsdfPrincipled", {"Base Color": m.color(.35, t.outputs[0], (1., 1., 1.), "SOFT_LIGHT"), "Metallic": .55, "Roughness": .24, "Coat Weight": .6, "Coat Roughness": .08, "Emission Color": t.outputs[0], "Emission Strength": v.outputs[0]}); me.materials.append(m.fin(s)); o = pon(f"emblema-{rango}", me); return o, v.outputs[0]
def trocea(me, n, sem, centro=(0, 0, 0), densidad=1.):
    """rompe una pieza convexa en n trozos convexos (Voronoi); devuelve mallas centradas y su sitio"""
    import bmesh
    r = np.random.RandomState(sem); v = np.array([q.co[:] for q in me.vertices]); a, b = v.min(0), v.max(0); P = a + (b - a) * r.rand(n, 3); c = np.array(centro); P = np.where(r.rand(n, 1) < .5 * densidad, c + (P - c) * .5, P); out = []
    for i in range(n):
        bm = bmesh.new(); bm.from_mesh(me)
        for j in np.argsort(((P - P[i]) ** 2).sum(1))[1:26]:
            d = P[j] - P[i]; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(P[i] + P[j]) / 2, plane_no=d, clear_outer=True); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
            if not bm.verts: break
        if len(bm.verts) > 3:
            w = np.mean([q.co[:] for q in bm.verts], 0); bmesh.ops.translate(bm, vec=-Vector(w), verts=bm.verts); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); m = bpy.data.meshes.new("trozo"); bm.to_mesh(m); out.append((m, Vector(w)))
        bm.free()
    return out
def haz(nombre, pts, color, radio, claves, fuerza=30., nucleo=(1., 1., 1.), rayos=True, t0=0, t1=1, funda=3.2, antes=(), cola=.42, aura=1.):
    """haz de energía inestable: hilo blanco que tiembla, resplandor que se deshace hacia fuera, filamentos que se retuercen a su alrededor y rayos cerca de la punta.
    claves = [(segundo, fracción recorrida)]; antes = puntos que ya están encendidos al empezar"""
    n0 = len(pts) - 1; P = np.array([B(*p)[:] for p in list(antes) + list(pts)]); n = len(P); u = (np.arange(n) - len(antes)) / n0; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; up = np.array([0, 0, 1.]); N1 = np.cross(T, up); N1 /= np.linalg.norm(N1, axis=1, keepdims=True) + 1e-9; N2 = np.cross(T, N1); k = 16; an = np.arange(k) / k * 2 * math.pi
    def tubo(R, nom, mat):
        V = (P[:, None] + R * (np.cos(an)[None, :, None] * N1[:, None] + np.sin(an)[None, :, None] * N2[:, None])).reshape(-1, 3); i = np.arange(n * k).reshape(n, k); q = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], q.tolist()); a = me.attributes.new("u", "FLOAT", "POINT"); a.data.foreach_set("value", np.repeat(u, k).astype(np.float32)); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); me.materials.append(mat); o = pon(nom, me); o.visible_shadow = False; return o
    def mat(nom, fun):
        """fun devuelve la fuerza de la luz: siempre se suma a lo que hay detrás, nunca lo tapa"""
        m = Nodos(nom); K, Tm = m("Value"), m("Value"); at = m("Attribute", attribute_name="u").outputs[2]; anima(K.outputs[0], claves); anima(Tm.outputs[0], [(t0 - 1, 0.), (t1 + 1, t1 - t0 + 2)]); curva_lineal(m.a); d = m.mat_("SUBTRACT", K.outputs[0], at); vis = m.mat_("MULTIPLY", m.mat_("GREATER_THAN", d, 0.), m.rango(at, float(u[0]), float(u[0]) + .012) if len(antes) else 1.)
        e = lambda x: m.mat_("POWER", 2.71828, m.mat_("MULTIPLY", m.mat_("MAXIMUM", d, 0.), x)); pu = e(-26.); ce = m.mat_("ADD", cola, m.mat_("MULTIPLY", e(-6.), 1 - cola)); f, c = fun(m, pu, at, Tm.outputs[0]); return m.fin(m("AddShader", {0: m("BsdfTransparent"), 1: m("Emission", {0: c, 1: m.mat_("MULTIPLY", vis, m.mat_("MULTIPLY", ce, f))})}), niebla=False)
    flujo = lambda m, t, e, v: m.ruido(e, 3, .62, vec=m("NewGeometry").outputs[0], w=m.mat_("MULTIPLY", t, v), dist=.6)
    tubo(radio * .27, nombre + "-nucleo", mat(nombre + "-n", lambda m, pu, at, t: (m.mat_("MULTIPLY", m.mat_("ADD", m.rango(flujo(m, t, .55 / radio, 5.), .32, .68, .45, 1.3), m.mat_("MULTIPLY", pu, 1.4)), fuerza * .85), m.color(m.mat_("MULTIPLY", pu, .6), tuple(mix(a, b, .72) for a, b in zip(nucleo, color)), nucleo))))
    def funda_(m, pu, at, t):
        c = m.mat_("SUBTRACT", 1., m("LayerWeight", {0: .5}).outputs[1]); r = m.rango(flujo(m, t, .22 / radio, 3.4), .34, .72, .22, 1.25); return m.mat_("MULTIPLY", m.mat_("MULTIPLY", m.mat_("POWER", c, m.mat_("SUBTRACT", 9., m.mat_("MULTIPLY", pu, 4.))), r), m.mat_("ADD", fuerza * .085 * aura, m.mat_("MULTIPLY", pu, fuerza * .07 * aura))), color
    o = tubo(radio * funda, nombre + "-funda", mat(nombre + "-f", funda_)); o.visible_diffuse = False
    if rayos:
        r = np.random.RandomState(5); cl = tuple(mix(a, b, .35) for a, b in zip(color, nucleo)); mr = mat(nombre + "-r", lambda m, pu, at, t: (m.mat_("MULTIPLY", m.mat_("GREATER_THAN", pu, .05), fuerza * .8), cl)); mf = mat(nombre + "-h", lambda m, pu, at, t: (m.mat_("MULTIPLY", m.rango(flujo(m, t, .30 / radio, 8.), .46, .60), fuerza * .55), cl)); fr = list(range(round(t0 * FPS) - 1, round(t1 * FPS) + 2)); C = 10; paso_ = max(1e-6, float(np.median(np.linalg.norm(np.diff(P, axis=0), axis=1)))); sal = max(1, round(radio * .55 / paso_))
        for c in range(C):  # diez dibujos que se turnan cada dos fotogramas
            M = Malla(); us = []; H = Malla(); uh = []
            for q in range(150):
                a = r.randint(0, n - 12); L = r.randint(4, 11); w = r.rand() * 6.28; pt, ra = [], []
                for j in range(L): e = math.sin(j / (L - 1) * math.pi); w += r.uniform(-.7, .7); b = a + j; pt.append(P[b] + (N1[b] * math.cos(w) + N2[b] * math.sin(w)) * radio * (.3 + e * r.uniform(1.2, 3.6)) + T[b] * r.uniform(-.4, .4) * radio); ra.append(radio * (.018 + .042 * e))
                M.cuerno(pt, ra, 4); us += [u[a]] * (L * 4)
            for q in range(3):  # filamentos de punta a punta
                I = np.arange(0, n, sal); w = np.cumsum(r.uniform(-1.0, 1.0, len(I))) + q * 2.1; R = radio * (.18 + .62 * r.rand(len(I)) ** 1.5); pt = P[I] + (N1[I] * np.cos(w)[:, None] + N2[I] * np.sin(w)[:, None]) * R[:, None]; H.cuerno(list(pt), [radio * .040] * len(I), 4); uh += np.repeat(u[I], 4).tolist()
            for X, nom, mm, uu in ((M, "rayo", mr, us), (H, "hilo", mf, uh)):
                o = X.objeto(f"{nombre}-{nom}{c}", [mm]); at = o.data.attributes.new("u", "FLOAT", "POINT"); at.data.foreach_set("value", np.array(uu, np.float32)); o.visible_shadow = o.visible_diffuse = False; ant = None
                for f in fr:
                    v = (f // 2 * 7 + f // 2) % C != c
                    if v != ant: o.hide_render = v; o.keyframe_insert("hide_render", frame=f); ant = v
def nubes(sitios, luz=(.20, .31, .56), sombra=(.022, .050, .145), foco=None, brillo=(.35, .70, 1.6), denso=.85, sem=3, vida=None):
    """nubes pintadas en tarjetas que miran a la cámara: bordes que se deshacen, sombra azul abajo y luz arriba. sitios = [(x, y, z, tamaño)]; vida = cómo se deshacen, [(segundo, 0 a 1)]"""
    m = Nodos("nube"); q = m("TexCoord").outputs[3]; x, _, z = m("SeparateXYZ", {0: q}).outputs[:3]; al = m("ObjectInfo").outputs[5]; T = m("CombineXYZ", {0: m.mat_("ADD", x, m.mat_("MULTIPLY", al, 57.)), 1: m.mat_("MULTIPLY", al, 31.), 2: z}); d = m("TexNoise", {"Vector": T, "Scale": 1.1, "Detail": 3.}).outputs[1]; dx, _, dz = m("SeparateXYZ", {0: d}).outputs[:3]; X, Z = m.mat_("ADD", x, m.mat_("MULTIPLY", m.mat_("SUBTRACT", dx, .5), .75)), m.mat_("ADD", z, m.mat_("MULTIPLY", m.mat_("SUBTRACT", dz, .5), .75)); r = m.mat_("SQRT", m.mat_("ADD", m.mat_("POWER", X, 2.), m.mat_("POWER", m.mat_("MULTIPLY", Z, 1.45), 2.))); n = m.ruido(2.3, 5, .6, T, .4); k = m.mat_("MULTIPLY", m.mat_("MULTIPLY", m.rango(r, 1.0, .05), m.rango(m.mat_("MAXIMUM", m.mat_("DIVIDE", m.mat_("ABSOLUTE", x), 1.3), m.mat_("ABSOLUTE", z)), .98, .70)), m.rango(m.mat_("ADD", n, m.mat_("MULTIPLY", m.mat_("SUBTRACT", .55, r), .55)), .34, .72)); h = m.rango(m.mat_("ADD", m.mat_("MULTIPLY", Z, .8), m.mat_("MULTIPLY", m.mat_("SUBTRACT", n, .5), 1.7)), -.55, .75); c = m.color(h, sombra, luz)
    if foco is not None: di = m("VectorMath", {0: m("NewGeometry").outputs[0], 1: tuple(foco)}, operation="DISTANCE").outputs[1]; g = m.mat_("MULTIPLY", m("Math", {0: 2.71828, 1: m.mat_("DIVIDE", di, -78.)}, operation="POWER"), m.rango(h, 0, 1, .35, 1.)); c = m.color(1., c, m.color(g, (0., 0., 0.), brillo), "ADD")
    if vida: V = m("Value"); anima(V.outputs[0], vida); k = m.mat_("MULTIPLY", k, V.outputs[0])
    ni = m("Group"); ni.node_tree = NIEBLA(); m.a.links.new(m("Emission", {0: c, 1: 1.}).outputs[0], ni.inputs[0]); mat = m.fin(m("MixShader", {0: m.mat_("MULTIPLY", k, denso), 1: m("BsdfTransparent"), 2: ni}), niebla=False);  # la niebla, solo sobre la nube: si no, se ve el recuadro de la tarjeta
    me = bpy.data.meshes.new("nube"); me.from_pydata([(-1.3, 0, -1.), (1.3, 0, -1.), (1.3, 0, 1.), (-1.3, 0, 1.)], [], [(0, 1, 2, 3)]); me.materials.append(mat); r_ = random.Random(sem); bpy.context.scene["capas"] = 200; hechas = []
    for x, y, z, e in sitios: o = pon("nube", me, B(x, y, z)); o.scale = (e * r_.uniform(1.1, 1.7) * r_.choice((-1, 1)), 1, e * r_.uniform(.7, 1.0)); o.visible_shadow = o.visible_diffuse = False; o["nube"] = 1; hechas.append(o)
    return hechas
def nubes_a_camara(cam):
    """todas paralelas a la pantalla: si cada una mirase a la cámara se cortarían entre sí y se vería la raya"""
    e = pon("pantalla", None); e.parent = cam; e.rotation_euler = (-math.pi / 2, 0, 0)
    for o in bpy.context.scene.objects:
        if o.get("nube"): k = o.constraints.new("COPY_ROTATION"); k.target = e
    return cam
