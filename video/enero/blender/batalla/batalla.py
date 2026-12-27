"""Nashor sale del lago, calidad final. blender -b -P foto.py -- <salida> <escala%> <muestras>"""
import sys,os,math,random,pickle,time
R="D:/Almacenamiento/General/codigos/soloq-crew/video/enero/blender"; sys.path[:0]=[os.getcwd(),R]
import bpy,bmesh,numpy as np
from mathutils import Vector,Matrix,Quaternion,noise
from comun import *
import lago,acabado
from bat import *
AR=sys.argv[sys.argv.index("--")+1:]; SAL,ESCA,MU=AR[:3]; FR=[int(x) for x in AR[3:]]; os.makedirs(SAL,exist_ok=True); FR=[f for f in FR if not os.path.exists(f"{SAL}/{f}.png")]; PL=os.environ["PLANO"]; GOL=["vaca","arcane","tresh","fizzv","heimer","abeja","diana","cho"]; LIM=dict(ojos=(101.24,102.24),tiembla=(102.24,103.24),espaldas=(103.24,104.24),sale=(104.24,105.2),ruge=(105.2,106.22),corren=(106.22,107.2)); LIM.update({m_:(C3[2+i_],C3[3+i_]) for i_,m_ in enumerate(GOL)}); TA,TB=LIM[PL]; ENTERO=PL in("ojos","tiembla","espaldas"); GOLPE=PL in GOL; T0,T1=TA-.2,TB+.2; lago.T0,lago.T1=T0,T1; limpia(); S=bpy.context.scene; r=random.Random(7); S.render.fps=30
if not FR: sys.exit(0)
import comun; H_=cuadricula('grande'); j_=np.unravel_index(np.argmax(H_),H_.shape); g_=GRID['grande']; q_=np.linspace(-.5,.5,g_[3])*g_[2]; u_=Vector((g_[0]+q_[j_[1]],-(g_[1]+q_[j_[0]]),0)).normalized(); AZ,EL=[math.radians(float(v)) for v in os.environ.get("LUNA","19,29").split(",")]; comun.LUNA=((u_*math.cos(AZ)+Vector((u_.y,-u_.x,0))*math.sin(AZ))*math.cos(EL)+Vector((0,0,math.sin(EL)))).normalized()
AIRE.update(lejos=430.,bajo=34.,densidad=.42,color=(.075,.170,.330),suelo=0.); cielo(float(os.environ.get('AUR','.9')),(.085,.190,.360),(.008,.024,.090),1.1,float(os.environ.get("GIRO","1.6"))); sol(8.0,(.58,.78,1.),.6,comun.LUNA); sol(.22,(.55,.70,1.),25.,Vector((-.6,-.5,.6)).normalized())

for q_ in S.world.node_tree.nodes: # luna mas pequeña y menos quemada
    if q_.bl_idname=='ShaderNodeMapRange' and abs(q_.inputs[1].default_value-.99935)<1e-5: q_.inputs[1].default_value=.99962; q_.inputs[2].default_value=.99974; q_.inputs[4].default_value=5.
nv=nieve_mat(); te=terreno_mat(); hi=lago.hielo_mat()
H0=cuadricula("grande"); cx,cz,l,k=GRID["grande"]; j=np.unravel_index(np.argmax(H0),H0.shape); s=np.linspace(-.5,.5,k)*l; PX,PZ=cx+s[j[1]],cz+s[j[0]]; print("cima",PX,PZ,H0.max()); U=Vector((PX,-PZ,0)).normalized(); LAT=Vector((U.y,-U.x,0)) # U: del lago a la cima
for n in ("lago","grande"):
    cx,cz,l,k=GRID[n]; s=np.linspace(-.5,.5,k)*l; X,Z=np.meshgrid(cx+s,cz+s); H=cuadricula(n).astype(float).copy(); q=None
    if n=="lago": H[np.hypot(X,Z)<36]=-.6
    if n=="grande": H-=.2; q=(np.abs(X)<73)&(np.abs(Z)<73)
    malla_grid(f"t-{n}",X,-Z,H,te if n=="grande" else nieve_mat("suelo",roca=True),q)
lago.lago(); W=lambda a,b,z=0: LAT*a+U*b+Vector((0,0,z)); GZ=math.degrees(math.atan2(U.y,U.x))-90 # giro para mirar hacia la cámara (-U)
CEN=W(0,2)
# agujero: el disco del lago con un hueco irregular, agua negra debajo
la=bpy.data.objects["lago"]; me=la.data; mt=me.materials[0]; nb=140; bi=[6.6+1.7*noise.noise(Vector((math.cos(6.2832*i/nb)*2.2,math.sin(6.2832*i/nb)*2.2,3))) +r.uniform(-.25,.25) for i in range(nb)]; v=[];f=[]
for i in range(nb): a=6.2832*i/nb; d=Vector((math.cos(a),math.sin(a),0)); p=CEN+d*bi[i]; v+=[tuple(p+Vector((0,0,.02))),(math.cos(a)*43,math.sin(a)*43,.02),tuple(p+Vector((0,0,-.9)))]
for i in range(nb): n_=(i+1)%nb; f+=[(3*i,3*i+1,3*n_+1,3*n_),(3*i+2,3*i,3*n_,3*n_+2)]
m2=bpy.data.meshes.new("lago2"); m2.from_pydata(v,[],f); m2.materials.append(mt); la.data=m2 if not ENTERO else me
# las losas de nieve
def losa(rad,gr,sem,cu=0):
    q=random.Random(sem); bm=bmesh.new(); n=q.randint(5,8); vs=[bm.verts.new((math.cos(6.2832*i/n+q.uniform(-.3,.3))*rad*q.uniform(.65,1.1),math.sin(6.2832*i/n+q.uniform(-.3,.3))*rad*q.uniform(.65,1.1),0)) for i in range(n)]; fa=bm.faces.new(vs); g=bmesh.ops.extrude_face_region(bm,geom=[fa]); [setattr(x,"co",x.co*(q.uniform(.25,1.0) if cu else 1.0)+Vector((q.uniform(-.1,.1),q.uniform(-.1,.1),gr))) for x in g["geom"] if isinstance(x,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new("losa"); bm.to_mesh(me); bm.free(); me.materials.append(hi); return me
for i in range(0 if ENTERO else 46): # levantadas alrededor
    a=r.uniform(0,6.2832); R_=r.uniform(6.2,9.2); d=Vector((math.cos(a),math.sin(a),0)); o=pon("losa",losa(r.uniform(.9,2.3),r.uniform(.45,.85),i),CEN+d*R_+Vector((0,0,r.uniform(-.1,.9)))); o.rotation_mode="QUATERNION"; o.rotation_quaternion=Vector((0,0,1)).rotation_difference((Vector((0,0,1))-d*r.uniform(.3,1.5)).normalized()); m=o.modifiers.new("b","BEVEL"); m.width=.05
G_=26.; TS,TL=dict(sale=(104.20,104.42),ruge=(104.55,104.9),corren=(999.,999.)).get(PL,(999.,999.) if ENTERO else (TA-.50,TA+.13)) # nacen la salpicadura grande y la de la embestida
TRO=[]
for i in range(170):
    a=r.uniform(0,6.2832); d=Vector((math.cos(a),math.sin(a),0)); seg=i>=95
    if seg: a=-math.pi/2+r.gauss(0,.75); d=LAT*math.cos(a)+U*math.sin(a)
    o=pon("trozo",losa(r.uniform(.10,.55)*(1.5 if i%9==0 else 1),r.uniform(.10,.40),200+i,1),CEN); m_=o.modifiers.new("b","BEVEL"); m_.width=.03; TRO.append((o,CEN+d*r.uniform(5,7.5),d*r.uniform(2,9)+Vector((0,0,r.uniform(9,24) if not seg else r.uniform(5,14))),Vector([r.uniform(-7,7) for _ in range(3)]),[r.uniform(0,6.28) for _ in range(3)],(TL if seg else TS)+r.uniform(0,.10)))
vo=bpy.data.materials.new("vaho"); vo.use_nodes=True; n=vo.node_tree.nodes; L=vo.node_tree.links; n.remove(n["Principled BSDF"]); pv=n.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value=(.75,.82,1,1); pv.inputs["Anisotropy"].default_value=.3; tc=n.new("ShaderNodeTexCoord"); nz=n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=2.6; nz.inputs["Detail"].default_value=7; L.new(tc.outputs["Object"],nz.inputs["Vector"]); ln=n.new("ShaderNodeVectorMath"); ln.operation="LENGTH"; L.new(tc.outputs["Object"],ln.inputs[0]); mr=n.new("ShaderNodeMapRange"); mr.inputs[1].default_value=1; mr.inputs[2].default_value=.35; mr.inputs[4].default_value=1; L.new(ln.outputs["Value"],mr.inputs[0]); m1=n.new("ShaderNodeMapRange"); m1.inputs[1].default_value=.47; m1.inputs[2].default_value=.72; L.new(nz.outputs[0],m1.inputs[0]); mu=n.new("ShaderNodeMath"); mu.operation="MULTIPLY"; L.new(mr.outputs[0],mu.inputs[0]); L.new(m1.outputs[0],mu.inputs[1]); m3=n.new("ShaderNodeMath"); m3.operation="MULTIPLY"; m3.inputs[1].default_value=.10; L.new(mu.outputs[0],m3.inputs[0]); L.new(m3.outputs[0],pv.inputs["Density"]); L.new(pv.outputs[0],n["Material Output"].inputs["Volume"])
bpy.ops.mesh.primitive_uv_sphere_add(radius=1); o=bpy.context.object; o.location=CEN+Vector((0,0,1.5)); o.scale=(17,17,9); o.data.materials.append(vo)
nb=bpy.data.materials.new("bruma"); nb.use_nodes=True; n=nb.node_tree.nodes; L=nb.node_tree.links; n.remove(n["Principled BSDF"]); pv=n.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value=(.62,.80,1,1); pv.inputs["Anisotropy"].default_value=.4; ge=n.new("ShaderNodeNewGeometry"); sx=n.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Position"],sx.inputs[0]); ex=n.new("ShaderNodeMath"); ex.operation="MULTIPLY"; ex.inputs[1].default_value=-1/9.; L.new(sx.outputs[2],ex.inputs[0]); e2=n.new("ShaderNodeMath"); e2.operation="EXPONENT"; L.new(ex.outputs[0],e2.inputs[0]); nz=n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=.045; nz.inputs["Detail"].default_value=4; L.new(ge.outputs["Position"],nz.inputs["Vector"]); mr=n.new("ShaderNodeMapRange"); mr.inputs[1].default_value=.36; mr.inputs[2].default_value=.66; mr.inputs[3].default_value=.25; mr.inputs[4].default_value=1.5; L.new(nz.outputs[0],mr.inputs[0]); mu=n.new("ShaderNodeMath"); mu.operation="MULTIPLY"; L.new(e2.outputs[0],mu.inputs[0]); L.new(mr.outputs[0],mu.inputs[1]); m3=n.new("ShaderNodeMath"); m3.operation="MULTIPLY_ADD"; m3.inputs[1].default_value=float(os.environ.get("BRU",".011")); m3.inputs[2].default_value=.00025; L.new(mu.outputs[0],m3.inputs[0]); L.new(m3.outputs[0],pv.inputs["Density"]); L.new(pv.outputs[0],n["Material Output"].inputs["Volume"])
bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.location=W(0,60,32); o.rotation_euler=(0,0,math.atan2(U.y,U.x)); o.scale=(230,260,66); o.data.materials.append(nb)
# agua que salta: chorros balisticos convertidos en una sola masa
q=np.random.default_rng(3); ag=bpy.data.materials.new("agua"); ag.use_nodes=True; n=ag.node_tree.nodes; L=ag.node_tree.links; b=n["Principled BSDF"]; at=n.new("ShaderNodeAttribute"); at.attribute_name="espuma"; mx=n.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[6].default_value=(.30,.52,.66,1); mx.inputs[7].default_value=(.86,.92,.97,1); tc=n.new("ShaderNodeNewGeometry"); nz=n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=2.4; nz.inputs["Detail"].default_value=9; L.new(tc.outputs["Position"],nz.inputs["Vector"]); su=n.new("ShaderNodeMath"); su.operation="ADD"; L.new(at.outputs[2],su.inputs[0]); L.new(nz.outputs[0],su.inputs[1]); mr=n.new("ShaderNodeMapRange"); mr.inputs[1].default_value=.72; mr.inputs[2].default_value=1.15; L.new(su.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],mx.inputs[0]); L.new(mx.outputs[2],b.inputs["Base Color"]); r2=n.new("ShaderNodeMapRange"); r2.inputs[3].default_value=.04; r2.inputs[4].default_value=.55; L.new(mr.outputs[0],r2.inputs[0]); L.new(r2.outputs[0],b.inputs["Roughness"]); t2=n.new("ShaderNodeMapRange"); t2.inputs[3].default_value=.96; t2.inputs[4].default_value=.10; L.new(mr.outputs[0],t2.inputs[0]); L.new(t2.outputs[0],b.inputs["Transmission Weight"]); b.inputs["IOR"].default_value=1.33; bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.6; bu.inputs["Distance"].default_value=.12; L.new(nz.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"])
def corona(sem,r0,alto,abre,NA=1500,NH=110): # lámina que sube, se abre y se desgarra en dedos
    q=np.random.default_rng(sem); a=np.arange(NA)/NA*6.2832; on=lambda fs,s: sum(np.random.default_rng(s+k).normal()*np.sin(k*a+np.random.default_rng(s+k+99).uniform(0,6.28))/k**.55 for k in fs); lo=on(range(2,9),sem); me=on(range(11,34),sem+200); fi=on(range(40,150,3),sem+400); H=alto*np.clip(.62+.20*lo+.20*me+.07*fi,.12,1.5); h=np.linspace(0,1,NH)[:,None]; R_=r0+.35*lo+abre*h**1.7*(1+.25*me)+.10*fi*h; Z_=-.35+H*(1.55*h-.62*h**2.4); fa=a+.05*np.sin(h*9+lo*3)+.03*me*h; X=np.stack([R_*np.cos(fa),R_*np.sin(fa),np.broadcast_to(Z_,R_.shape)],-1)
    for k in range(3): fr=(1.2,2.9,6.5)[k]; X=X+np.sin(X[...,[1,2,0]]*fr+q.uniform(0,6.28,3))*np.sin(X[...,[2,0,1]]*fr*.8+q.uniform(0,6.28,3))*(.16,.08,.035)[k]*(.3+h[...,None])
    ag_=np.sin(a*53+lo*4)[None]*.5+np.sin(a*121+me*3+h*7)*.5; vivo=(h<.42+.30*ag_*1.0+.16*me)|(np.abs(ag_)<.16*(1.25-h)); I=np.arange(NA*NH).reshape(NH,NA); J=np.roll(I,-1,1); f=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1); f=f[vivo[:-1]&vivo[1:]]; m=bpy.data.meshes.new("corona"); m.from_pydata((X.reshape(-1,3)+np.array(CEN)).tolist(),[],f.tolist()); e=m.attributes.new("espuma","FLOAT","POINT"); e.data.foreach_set("value",np.broadcast_to(.08+.62*h**.8,(NH,NA)).astype(np.float32).ravel().copy()); m.materials.append(ag); m.shade_smooth(); o=pon("corona",m); so=o.modifiers.new("s","SOLIDIFY"); so.thickness=.045; bo=np.argwhere(vivo[:-1]&~vivo[1:]); return X[bo[:,0],bo[:,1]]
ga=bpy.data.materials.new("gota"); ga.use_nodes=True; b=ga.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(.82,.91,.97,1); b.inputs["Transmission Weight"].default_value=.6; b.inputs["Roughness"].default_value=.05; b.inputs["IOR"].default_value=1.33
q=np.random.default_rng(9); NG=150000; ag2=q.uniform(0,6.2832,NG); de=q.random(NG)<.38; Ux,La=np.array(U),np.array(LAT); a2=np.where(de,-np.pi/2+q.normal(0,.8,NG),ag2); dr=np.cos(a2)[:,None]*La+np.sin(a2)[:,None]*Ux; ra0=6.3+q.normal(0,.5,NG); lob=.62+.38*np.sin(a2*5+1.3)*np.sin(a2*11+.4); vz=np.where(de,q.uniform(3,13,NG),q.uniform(5,25,NG))*(.55+.6*lob); vr=np.where(de,q.uniform(2,10,NG),q.uniform(.5,6.5,NG)); na=np.where(de,TL,TS)+q.random(NG)**2*.35; V0=dr*vr[:,None]+np.array([0,0,1.])*vz[:,None]+q.normal(0,.7,(NG,3)); P0=np.array(CEN)+dr*ra0[:,None]; GR=np.minimum(.045,.0045*(1+q.pareto(1.9,NG)))
def gotea(t):
    u=(t-na)[:,None]; X=P0+V0*u; X[:,2]-=.5*G_*u[:,0]**2; v=V0.copy(); v[:,2]-=G_*u[:,0]; X[(u[:,0]<0)|(X[:,2]<-.3)]=(0,0,-60); return X.astype(np.float32),v.astype(np.float32)
GO=puntos("gotas",P0,GR,ga); GO.data.attributes.new("velocity","FLOAT_VECTOR","POINT")
def aguas(t):
    for o in [o for o in bpy.data.objects if o.name.startswith("corona")]: m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    par=lambda u,T: max(0.,1-((u-T)/T)**2) if u>0 else 0.
    u=t-TS; h=par(u,.80)
    if h>.02: corona(1,6.3,8.*h,2.2+4.2*u,1100,80); corona(2,5.4,11.*h,1.2+2.4*u,1100,80)
    u=t-TL; h=par(u,.55)
    if h>.02: corona(5,6.8,5.*h,2.+8.*u,1100,80)
    X,v=gotea(t); GO.data.vertices.foreach_set("co",X.ravel()); GO.data.attributes["velocity"].data.foreach_set("vector",v.ravel()); GO.data.update()
# placas de hielo sueltas, casi planas
for i in range(0 if ENTERO else 60):
    a=r.uniform(0,6.2832); R_=r.uniform(7.5,15); d=Vector((math.cos(a),math.sin(a),0)); o=pon("placa",losa(r.uniform(.5,2.0),r.uniform(.18,.4),900+i),CEN+d*R_+Vector((0,0,r.uniform(-.05,.18)))); o.rotation_euler=(r.uniform(-.28,.28),r.uniform(-.28,.28),r.uniform(0,6)); o.modifiers.new("b","BEVEL").width=.03
# los modelos
D=pickle.load(open("pl/bat.pkl","rb"))
def modelo(nm,serie,i,pos,giro,esc):
    d=D[nm]
    if 1:
        import viste; o=getattr(viste,nm)(d[serie][i],d['idle'][0],d['F'],d['uv']) if nm in('vaca','baron') else viste.general(nm,d[serie][i],d['idle'][0],d['F'],d['uv'],d['M'],pelos=260000); o.location=pos; o.rotation_euler=(0,0,math.radians(giro)); o.scale=(esc,)*3; return o
    me=bpy.data.meshes.new(nm); me.from_pydata(d[serie][i].astype(float).tolist(),[],d["F"].tolist()); me.polygons.foreach_set("material_index",d["M"]); li=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",li); uv=d["uv"][li].copy(); uv[:,1]=1-uv[:,1]; me.uv_layers.new().data.foreach_set("uv",uv.ravel().astype(np.float32)); me.shade_smooth(); ba=nm=="baron"
    for t in range(d["nt"]):
        m=bpy.data.materials.new(nm); m.use_nodes=True; n=m.node_tree.nodes; L=m.node_tree.links; b=n["Principled BSDF"]; c=n.new("ShaderNodeTexImage"); fc=f"pl/{nm}-c{t}.png"; fc=fc if os.path.exists(fc) else f"pl/bat-{nm}-{t}.png"; c.image=bpy.data.images.load(os.path.abspath(fc)); c.interpolation="Cubic"; hs=n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=1.12; hs.inputs["Value"].default_value=1.0; L.new(c.outputs[0],hs.inputs["Color"]); L.new(hs.outputs[0],b.inputs["Base Color"]); g=f"pl/{nm}-g{t}.png"
        if os.path.exists(g): q=n.new("ShaderNodeTexImage"); q.image=bpy.data.images.load(os.path.abspath(g)); q.image.colorspace_settings.name="Non-Color"; x=n.new("ShaderNodeMath"); x.operation="MULTIPLY"; x.inputs[1].default_value=2.; L.new(q.outputs[0],x.inputs[0]); L.new(hs.outputs[0],b.inputs["Emission Color"]); L.new(x.outputs[0],b.inputs["Emission Strength"])
        b.inputs["Roughness"].default_value=.42
        if ba: # piel mojada: relieve de su textura y poros, venas que brillan
            b.inputs["Roughness"].default_value=.30; b.inputs["Coat Weight"].default_value=.35; b.inputs["Coat Roughness"].default_value=.22; tc=n.new("ShaderNodeTexCoord"); vz=n.new("ShaderNodeTexVoronoi"); vz.inputs["Scale"].default_value=9; L.new(tc.outputs["Object"],vz.inputs["Vector"]); no=n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=5; no.inputs["Detail"].default_value=9; L.new(tc.outputs["Object"],no.inputs["Vector"]); bw=n.new("ShaderNodeRGBToBW"); L.new(c.outputs[0],bw.inputs[0]); s1=n.new("ShaderNodeMath"); s1.operation="MULTIPLY_ADD"; s1.inputs[1].default_value=.18; L.new(vz.outputs[0],s1.inputs[0]); L.new(bw.outputs[0],s1.inputs[2]); s2=n.new("ShaderNodeMath"); s2.operation="MULTIPLY_ADD"; s2.inputs[1].default_value=.30; L.new(no.outputs[0],s2.inputs[0]); L.new(s1.outputs[0],s2.inputs[2]); bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.55; bu.inputs["Distance"].default_value=.22; L.new(s2.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"]); L.new(bu.outputs[0],b.inputs["Coat Normal"])
            se=n.new("ShaderNodeSeparateColor"); L.new(c.outputs[0],se.inputs[0]); su=n.new("ShaderNodeMath"); su.operation="SUBTRACT"; L.new(se.outputs[2],su.inputs[0]); L.new(se.outputs[1],su.inputs[1]); mr=n.new("ShaderNodeMapRange"); mr.inputs[1].default_value=.16; mr.inputs[2].default_value=.45; mr.inputs[4].default_value=float(os.environ.get("VENAS","0.7")); L.new(su.outputs[0],mr.inputs[0]); b.inputs["Emission Color"].default_value=(.42,.08,1,1); L.new(mr.outputs[0],b.inputs["Emission Strength"])
        me.materials.append(m)
    o=bpy.data.objects.new(nm,me); S.collection.objects.link(o); o.location=pos; o.rotation_euler=(0,0,math.radians(giro)); o.scale=(esc,)*3; w=o.modifiers.new("w","WELD"); w.merge_threshold=.0004; q=o.modifiers.new("s","SUBSURF"); q.render_levels=2 if ba or len(me.polygons)<14000 else 1; return o
import viste; K=.56; DY=-2.8; cl=lambda x:min(1,max(0,x)); ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(cl((x-a)/(b-a))); EB=7.2*K; CAB=pickle.load(open("pl/cab.pkl","rb"))
def V_(nm,serie,i): X=D[nm][serie]; n=len(X); i=i%n if serie in("idle","run") else min(max(i,0),n-1); a=int(i); b=(a+1)%n if serie in("idle","run") else min(a+1,n-1); return X[a]*(1-(i-a))+X[b]*(i-a)
Pq=lambda x,y,z=0,dy=DY: W(x*K,y*K+dy,z*K)
def fila_(serie,n,dy=0,base=DY): return {m:(V_(m,serie,n+7*j),Pq(x*1.35,y+dy,1.8 if m=="heimer" else 0,base),180,ESC[m]*K) for j,(m,(x,y)) in enumerate(FILA.items())}
OJ=["fizzv","vaca","arcane","abeja"]
AL=dict(fizzv=(2.6,1.6),heimer=(3.2,-.6),diana=(1.9,1.0),abeja=(1.5,.9)); BI=None
def bmat(p,g,yaw): return Matrix.Translation(p)@Matrix.Rotation(math.radians(GZ+yaw),4,"Z")@Matrix.Rotation(math.radians(g),4,"X")@Matrix.Scale(EB,4)
def estado(t): # baron (V,pos,inclina,giro), campeones, camara (desde,hacia,lente,giro,temblor)
    k=(t-TA)/(TB-TA); n=(t-TA)*30; B=None; C={}
    if PL=="ojos":
        j=OJN; u=(t-TA)/.25-j; m=OJ[j]; i=j*7+u*6; c=CAB[m][int(i)%60]*ESC[m]*K; h=c[2]+.12*ESC[m]/2.5*K; C[m]=(V_(m,"idle",i),W(0,-20,0),0,ESC[m]*K); X,Y=c[0],c[1]; q=lambda a,b,z:W(0,-20)+LAT*a+U*b+Vector((0,0,z)); return B,C,(q(X+(.6-.3*u)*K,Y-(4.2-.5*u)*K,h),q(X,Y,h),50,0,0),(q(X,Y,h),q(X+1.6*K,Y-3.2*K,h+.5*K),math.exp(-abs(u-.35)*3.2))
    if PL=="tiembla": return B,fila_("idle",n*.7),(Pq(-19+5*k,-52+2*k,12.5-2.5*k),Pq(1.5,-23,.4+.6*k),22,.05,.05+.30*k),None
    if PL=="espaldas": return B,fila_("idle",20+n*.7),(Pq(6-6*k,-58+2.5*k,11-6.5*k),Pq(1-k,-10,1+11*ss(0,1,k)),18,0,.10+.2*k),None
    if PL=="sale": B=(V_("baron","sale",k*29),W(0,4,-1.5*(1-ss(0,.4,k))),0,0); return B,fila_("idle",40+n*.7),(Pq(2.5,-55+2.5*k,1.9),Pq(0,-2,10+10*ss(0,.8,k)),17,.03,1.1*math.exp(-k*2.4)+.15),None
    if PL=="ruge": B=(V_("baron","ruge",4+k*22),W(0,4,0),12+16*ss(0,.6,k),-6+8*k); return B,C,(W(6.5-3.*k,-34+4*k,8.5+1.5*k),W(0,-5.5-2*k,18.-1.5*k),24,-.05,.4),None
    if PL=="corren": return B,fila_("run",n,11*k,-6.5),(Pq(3-6*k,-14+9.8*k,2.0,-6.5),Pq(0,-34+11*k,2.9,-6.5),27,.05,.3),None
    m=PL; s_=1 if GOL.index(m)%2 else -1; u=t-TA; IM=.13; re=max(0,u-IM); g=(49 if m in AL else 57)+4*u/IM*(u<IM)+(4-13*ss(0,.26,re))*(u>=IM)
    B=(V_("baron","ruge",17-3*u/IM*(u<IM)-3*(u>=IM)+7*ss(0,.28,re)),W(-2.6*s_-.8*s_*ss(0,.26,re),5.4+.5*ss(0,.26,re),3.0 if m in AL else .3),g,14*s_-9*s_*ss(0,.26,re))
    if not DI: return B,C,(W(0,-30,2),W(0,0,2),20,0,0),None
    T,F,fin=DI["T"],DI["F"],DI["fin"]; a0,a1=AL.get(m,(0,0)); lej=.6 if m in("arcane","tresh") else 1.5 if m in("vaca","cho") else 3.6; av=ss(0,IM*1.15,u); p=fin-F*lej*(1-av)+Vector((0,0,(.9*math.sin(av*3.14) if m in AL else 0)-1.6*max(0,re)**2*(m in AL)-0)); C[m]=(V_(m,"ata",2+u*32),p,-118*s_,ESC[m]*K*1.12)
    mid=(T+fin)/2; al=fin.z+ESC[m]*K*.8; q=W(0,0); pc=mid-U*((5.4 if m=='vaca' else 8.2 if m=='cho' else 6.6)-.6*k)-LAT*s_*((3.6 if m=='vaca' else 2.6)-.7*k); pc.z=1.0+.42*fin.z; mi=mid+LAT*(-.7*s_); mi.z=al+.55
    return B,C,(pc,mi,20,.06*s_,.5*math.exp(-re*6) if u>IM else .08),None
DI={}
if GOLPE: # diana del golpe: el punto de la cabeza que da a su lado; el campeon llega justo hasta alcanzarlo con el arma
    b_=estado(TA+.13)[0]; s_=1 if GOL.index(PL)%2 else -1; M_=np.array(bmat(b_[1],b_[2],b_[3])); X_=b_[0]@M_[:3,:3].T+M_[:3,3]; z0=AL.get(PL,(0,0))[0]+1.3; qp=np.array(W((2.6 if PL=='vaca' else 1.6)*s_,-23.5 if PL=='vaca' else -22.5,z0)); T_=Vector(X_[((X_-qp)**2).sum(1).argmin()]); F_=(LAT*-.86*s_+U*.51).normalized(); fin_=T_-F_*dict(arcane=4.6,tresh=4.6,heimer=2.6,cho=2.7,vaca=2.3,fizzv=1.9,diana=1.9).get(PL,1.8); fin_.z=max(0,T_.z-1.5) if PL in AL else 0.; DI.update(T=T_,F=F_,fin=fin_); print("contacto",[round(v,1) for v in(T_.dot(LAT),T_.dot(U),T_.z)])
OJN=min(3,int((FR[0]/30-TA)/.25+.02)) if PL=="ojos" else 0; tm=FR[len(FR)//2]/30; B_,C_,_,_=estado(tm); OBS={}
if B_: NAS=modelo("baron","embiste",26,B_[1],GZ,EB); bpy.data.objects['agua-cae'].hide_render=True; bpy.data.objects['baba'].hide_render=GOLPE
else: NAS=bpy.data.objects.new("nada",bpy.data.meshes.new("nada")); S.collection.objects.link(NAS)
for m_,(v_,p_,g_,e_) in C_.items(): OBS[m_]=modelo(m_,"idle",0,p_,GZ+g_,e_)
CON=None; COL=dict(vaca=(.75,.88,1.),arcane=(1.,.38,.12),tresh=(.35,1.,.75),fizzv=(.35,.75,1.),heimer=(.3,.65,1.),abeja=(1.,.62,.12),diana=(1.,.22,.18),cho=(.75,.35,1.)).get(PL,(1,1,1))
if GOLPE: # el punto de contacto: lo mas cercano de la cabeza al pecho del campeon en el instante del golpe
    CON=DI['T']-DI['F']*.12
    lz=bpy.data.lights.new("golpe","POINT"); lz.color=COL; lz.shadow_soft_size=.5; LZ=pon("golpe",lz,CON)
    ch=bpy.data.materials.new("chispa"); ch.use_nodes=True; b=ch.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(0,0,0,1); b.inputs["Emission Color"].default_value=(*[.10+.90*v**1.4 for v in COL],1); b.inputs["Emission Strength"].default_value=9.
    q=np.random.default_rng(GOL.index(PL)+50); NC=1500; dv=q.normal(size=(NC,3)); dv/=np.linalg.norm(dv,axis=1,keepdims=True); dv=dv*.9-np.array(DI['F'])*.35+np.array(-U)*.3+np.array([0,0,.35]); VC=dv*(q.uniform(3,24,(NC,1))*q.random((NC,1))**.5); RC=.007+.030*q.random(NC)**5; CHI=puntos("chispas",np.zeros((NC,3)),RC,ch); CHI.data.attributes.new("velocity","FLOAT_VECTOR","POINT")
    fu=bpy.data.materials.new("fogon"); fu.use_nodes=True; n=fu.node_tree.nodes; L=fu.node_tree.links; n.remove(n["Principled BSDF"]); pv=n.new("ShaderNodeVolumePrincipled"); tc=n.new("ShaderNodeTexCoord"); nz=n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=2.1; nz.inputs["Detail"].default_value=8; nz.inputs["Distortion"].default_value=.6; L.new(tc.outputs["Object"],nz.inputs["Vector"]); ln=n.new("ShaderNodeVectorMath"); ln.operation="LENGTH"; L.new(tc.outputs["Object"],ln.inputs[0]); m1=n.new("ShaderNodeMath"); m1.operation="MULTIPLY_ADD"; m1.inputs[1].default_value=-.62; L.new(ln.outputs["Value"],m1.inputs[0]); L.new(nz.outputs[0],m1.inputs[2]); mr=n.new("ShaderNodeMapRange"); mr.inputs[1].default_value=.0; mr.inputs[2].default_value=.30; L.new(m1.outputs[0],mr.inputs[0]); DEN=n.new("ShaderNodeMath"); DEN.operation="MULTIPLY"; L.new(mr.outputs[0],DEN.inputs[0]); L.new(DEN.outputs[0],pv.inputs["Density"]); EMI=n.new("ShaderNodeMath"); EMI.operation="MULTIPLY"; pw=n.new("ShaderNodeMath"); pw.operation="POWER"; pw.inputs[1].default_value=2.; L.new(mr.outputs[0],pw.inputs[0]); L.new(pw.outputs[0],EMI.inputs[0]); L.new(EMI.outputs[0],pv.inputs["Emission Strength"]); pv.inputs["Emission Color"].default_value=(*COL,1); pv.inputs["Color"].default_value=(.35,.38,.48,1); L.new(pv.outputs[0],n["Material Output"].inputs["Volume"]); bpy.ops.mesh.primitive_uv_sphere_add(radius=1); FO=bpy.context.object; FO.data.materials.append(fu); FO.location=CON; FO.rotation_euler=(GOL.index(PL),2,1)
    CAD=[]
    if PL=="tresh": # la cadena del gancho
        me_=bpy.data.meshes.new("eslabon"); bm=bmesh.new(); import itertools
        a_=[(math.cos(i/14*6.2832)*(.27),math.sin(i/14*6.2832)*(.15)) for i in range(14)]; vs=[[bm.verts.new((x*(1+.28*math.cos(j/7*6.2832)),y*(1+.45*math.cos(j/7*6.2832)),.05*math.sin(j/7*6.2832))) for j in range(7)] for x,y in a_]
        for i,j in itertools.product(range(14),range(7)): bm.faces.new((vs[i][j],vs[(i+1)%14][j],vs[(i+1)%14][(j+1)%7],vs[i][(j+1)%7]))
        bm.to_mesh(me_); bm.free(); me_.shade_smooth(); mc=bpy.data.materials.new("cadena"); mc.use_nodes=True; b=mc.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(.62,.66,.70,1); b.inputs["Metallic"].default_value=.9; b.inputs["Roughness"].default_value=.25; b.inputs["Emission Color"].default_value=(.2,1.,.7,1); b.inputs["Emission Strength"].default_value=.03; me_.materials.append(mc); CAD=[pon("eslabon",me_) for _ in range(17)]
    if PL=="arcane": bpy.ops.mesh.primitive_uv_sphere_add(radius=1); COH=bpy.context.object; COH.data.materials.append(ch)
GRI=[]
if ENTERO and PL!="ojos": # grietas que corren desde el centro, con la luz de lo que viene debajo
    q=random.Random(21); em=bpy.data.materials.new("grieta"); em.use_nodes=True; b=em.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(.02,.02,.04,1); b.inputs["Emission Color"].default_value=(.50,.14,1.,1); EG=b.inputs["Emission Strength"]
    def rama(p,a,d0,la,an,pr):
        X=[(p.copy(),an,d0)]
        while la>0:
            pa=q.uniform(.25,.7); a+=q.gauss(0,.34); p=p+Vector((math.cos(a),math.sin(a),0))*pa; d0+=pa; la-=pa; X.append((p.copy(),an*max(.12,la/(la+3)),d0))
            if pr<3 and q.random()<.16: rama(p,a+q.choice((-1,1))*q.uniform(.5,1.1),d0,la*q.uniform(.25,.6),an*.6,pr+1)
        GRI.append(X)
    for i in range(17): rama(CEN.copy(),i/17*6.2832+q.uniform(-.15,.15),0,q.uniform(17,34),.13,0)
def grietas(fr):
    for o in [o for o in bpy.data.objects if o.name.startswith("grieta")]: m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    v=[];f=[]
    for X in GRI:
        X=[x for x in X if x[2]<fr]
        for i in range(len(X)-1):
            (a,wa,da),(b,wb,db)=X[i],X[i+1]; d=(b-a).normalized(); l=Vector((-d.y,d.x,0)); g=lambda w,dd: w*(.35+.65*cl((fr-dd)/6)); n_=len(v); v+=[a+l*g(wa,da),a-l*g(wa,da),b-l*g(wb,db),b+l*g(wb,db)]; f.append((n_,n_+1,n_+2,n_+3))
    m=bpy.data.meshes.new("grieta"); m.from_pydata([(p.x,p.y,.035) for p in v],[],f); m.materials.append(em); pon("grieta",m)
def posa(t):
    B,C,_,oj=estado(t)
    if B: g=(Matrix.Rotation(math.radians(GZ+B[3]),3,"Z")@Matrix.Rotation(math.radians(B[2]),3,"X")).inverted()@Vector((0,0,-1)); viste.mueve("baron",B[0],tuple(g))
    for m,(v,_,_,_) in C.items(): viste.mueve(m,v)
    if GRI: k=(t-102.24)/2.; grietas(4+36*k**1.4); EG.default_value=2.2+6.5*k*(1+.35*math.sin(t*47))
    if GOLPE:
        u=t-TA-.13; X=np.full((NC,3),(0,0,-60.)); v=np.zeros((NC,3))
        if u>=0: a=(1-np.exp(-3.2*u))/3.2; X=np.array(CON)+VC*a; X[:,2]-=.5*9*u*u; v=VC*math.exp(-3.2*u)
        CHI.data.vertices.foreach_set("co",X.astype(np.float32).ravel()); CHI.data.attributes["velocity"].data.foreach_set("vector",v.astype(np.float32).ravel()); CHI.data.attributes["radio"].data.foreach_set("value",(RC*max(.0,1-u/.45)).astype(np.float32)); CHI.data.update()
        if CAD:
            c=C["tresh"]; o0=c[1]+Vector((0,0,c[3]*1.15))+DI['F']*.9; k=ss(0,.13,t-TA); fin=o0.lerp(CON,k); d=fin-o0; 
            for i,o in enumerate(CAD):
                f=i/16; o.hide_render=f*(CON-o0).length>d.length+.01 and i>0; p=o0+(CON-o0)*min(f,1)+Vector((0,0,-.5*math.sin(f*math.pi)*(1-k)))+LAT*.12*math.sin(f*14+t*60)*(1-k); o.location=p; o.rotation_euler=((CON-o0).to_track_quat("X","Z")@Quaternion((1,0,0),(i%2)*1.5708)).to_euler(); o.scale=(1.0,)*3
sb=bpy.data.collections.new("sinluna"); [sb.objects.link(o_) for o_ in [NAS,*NAS.children]] # la luna de refilon quemaba su piel mojada: para el, la misma luz pero sin reflejo
for c_ in sb.collection_objects: c_.light_linking.link_state="EXCLUDE"
sb2=bpy.data.collections.new("suluna"); [sb2.objects.link(o_) for o_ in [NAS,*NAS.children]]
lu=max((o_ for o_ in bpy.data.objects if o_.type=="LIGHT" and o_.data.type=="SUN"),key=lambda o_:o_.data.energy); lu.light_linking.receiver_collection=sb; l2=lu.copy(); l2.data=lu.data.copy(); S.collection.objects.link(l2); l2.data.energy=3.2; l2.data.angle=math.radians(12); l2.data.specular_factor=0.; l2.light_linking.receiver_collection=sb2
# luces: el violeta de abajo, un contra frío, y un relleno que dibuja a los ocho
def area(p,ob,e,c,t):
    x=bpy.data.lights.new("a","AREA"); x.energy=e; x.color=c; x.size=t; o=bpy.data.objects.new("a",x); o.location=p; o.rotation_euler=(Vector(ob)-Vector(p)).to_track_quat("-Z","Y").to_euler(); S.collection.objects.link(o); o.visible_camera=False; o.visible_glossy=False; return o
cn=bpy.data.collections.new('solo'); cn.objects.link(NAS); [cn.objects.link(h) for h in NAS.children]
def solo(o): o.light_linking.receiver_collection=cn; o.visible_glossy=True
solo(area(W(-19,-20,15),W(0,1,15),6500,(.55,.80,1.),15)); solo(area(W(16,-14,8),W(0,1,14),2600,(.62,.34,1.),5)); solo(area(W(6,34,36),W(0,2,16),9000,(.74,.88,1.),6))
for a in range(5): q=6.2832*a/5; punto(CEN+Vector((math.cos(q)*6.4,math.sin(q)*6.4,-.5)),(.46,.16,1.),float(os.environ.get('VIO','300')),1.2)
area(W(-20,-20,24),W(0,0,15),1500,(.60,.76,1.),8); area(W(20,14,26),W(0,0,17),2500,(.62,.44,1.),7); area(W(3,-9,1.5),W(0,1,15),60 if GOLPE else 1500,(.55,.20,1.),4); area(W(12,-36,10),W(0,-21,1.6),9500,(1.,.80,.60),5); area(W(-12,-6,5),W(0,-18,1),500,(.6,.4,1.),5)
FL=area(W(-5,-31,7),W(0,-14,11),1,(.72,.86,1.),5); solo(FL); F2=area(W(9,-28,3),W(0,-14,9),1,(.75,.30,1.),4); solo(F2); area(W(-14,-36,9),W(-3,-21,1.6),4200,(.62,.80,1.),5)
# bosque
import pino,types; pm=pino.mats(); ti=[types.SimpleNamespace(data=pino.pino(s_,pm,nieve=(.50,.22,.70,.08,.38,.0)[s_])) for s_ in range(6)]; bo=[]; v_=0
while len(bo)<4300 and v_<90000:
    v_+=1; q=W(r.uniform(-230,230),r.uniform(30,430)); x,z=q.x,-q.y; h=float(altura(x,z)); g=max(abs(float(altura(x+2,z))-h),abs(float(altura(x,z+2))-h))/2
    if g>.9 or h>86 or math.hypot(x,z)<47 or r.random()<h/150: continue
    bo.append((x,z,r.choice((r.uniform(.45,.9),r.uniform(.8,1.4),r.uniform(1.2,2.0)))))
bosque(ti,bo); nevada(W(0,-14,10),(60,66,28),14000,(3.,-1.4,-2.4),T0,T1,(.004,.013),.12)
cd=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cd); S.collection.objects.link(co); S.camera=co; cd.lens=17; cd.clip_end=3000
FOC=area(W(0,-25,3),W(0,-20,2),1,(1.,.86,.72),.45); VI=[o for o in bpy.data.objects if o.name.startswith("punto")]; EV=[o.data.energy for o in VI]
if PL=="ojos":
    for o in bpy.data.objects:
        if o.type=="LIGHT" and o!=FOC: o.data.energy*=.05
    os.environ["EXPO"]="1.0"
    for n_ in S.world.node_tree.nodes:
        if n_.bl_idname=="ShaderNodeBackground":
            i_=n_.inputs["Strength"]
            if i_.is_linked: q_=i_.links[0].from_socket; mu_=S.world.node_tree.nodes.new("ShaderNodeMath"); mu_.operation="MULTIPLY"; mu_.inputs[1].default_value=.05; S.world.node_tree.links.new(q_,mu_.inputs[0]); S.world.node_tree.links.new(mu_.outputs[0],i_)
            else: i_.default_value*=.05
if PL=="corren": # de cara a la luna el lago parece de dia: menos luna y mas foco sobre ellos
    lu.data.energy*=.28 if PL=="corren" else .38; os.environ["EXPO"]="1.0" if PL=="corren" else "1.08"
if PL=="corren": area(W(-7,-5,7),W(0,-22,2),5200,(.60,.78,1.),5); area(W(8,-7,5),W(0,-22,2),3000,(.75,.42,1.),4)
if GOLPE: s_=1 if GOL.index(PL)%2 else -1; mm=DI['fin']+Vector((0,0,1.2)); area(mm-U*6-LAT*s_*1.5+Vector((0,0,3)),mm,1500*(.35 if PL=='tresh' else 1),(1.,.90,.80),3); area(mm-U*3+LAT*s_*5+Vector((0,0,3)),mm,1100*(.35 if PL=='tresh' else 1),(.55,.75,1.),3); solo(area(W(-6*s_,-31,8),W(-2*s_,-19,6),3000,(.72,.86,1.),6))
if PL in('tiembla','espaldas'): lu.data.specular_factor=.12
if PL in('tiembla','espaldas'):
    for o_ in bpy.data.objects:
        if o_.type=='LIGHT' and o_.data.type=='AREA' and round(o_.data.energy) in(4200,9500): o_.data.energy*=.22
if GOLPE: lu.data.specular_factor=.4
co.rotation_mode="QUATERNION"; ant=None
for f in range(min(FR)-2,max(FR)+3):
    t=f/30; B,C,(p,q_,le,gi,sh),oj=estado(t); p=p+Vector((noise.noise((t*9,1,0)),noise.noise((t*9,5,0)),noise.noise((t*9,9,0))*.6))*sh*K; q=(q_-p).to_track_quat("-Z","Y")@Quaternion((0,0,1),gi); cd.lens=le
    if ant and ant.dot(q)<0: q=-q
    ant=q; co.location=p; co.rotation_quaternion=q; co.keyframe_insert("location",frame=f); co.keyframe_insert("rotation_quaternion",frame=f)
    if B: NAS.location=B[1]; NAS.rotation_euler=(math.radians(B[2]),0,math.radians(GZ+B[3])); NAS.keyframe_insert("location",frame=f); NAS.keyframe_insert("rotation_euler",frame=f)
    for m,(v,p_,g_,e_) in C.items(): OBS[m].location=p_; OBS[m].keyframe_insert("location",frame=f)
    e_=1.; k=(t-TA)/(TB-TA)
    for o_ in(FL,F2): o_.data.energy=1.
    if PL=="ruge" or GOLPE: FL.data.energy,F2.data.energy=(500,900) if GOLPE else (5200,2600); FL.location=W(-5,-31,7) if GOLPE else W(-9,-24,14); FL.rotation_euler=(W(0,-7,17)-W(-9,-24,14)).to_track_quat("-Z","Y").to_euler() if not GOLPE else FL.rotation_euler
    if PL in("tiembla","espaldas"): e_=.08+.9*((t-102.24)/2)**2
    if PL=="sale": e_=1+5*math.exp(-k*4)
    if PL=="corren": e_=1.6
    if GOLPE: e_=.08
    for o_,w_ in zip(VI,EV): o_.data.energy=w_*e_*(0 if PL=="ojos" else 1); o_.data.keyframe_insert("energy",frame=f)
    if oj: FOC.location=oj[1]; FOC.rotation_euler=(oj[0]-oj[1]).to_track_quat("-Z","Y").to_euler(); FOC.data.energy=95*oj[2]; FOC.data.keyframe_insert("energy",frame=f); FOC.keyframe_insert("location",frame=f); FOC.keyframe_insert("rotation_euler",frame=f)
    else: FOC.data.energy=0
    if GOLPE:
        u=t-TA-.13; lz.energy=0 if u<0 else 900*math.exp(-u*12); lz.keyframe_insert("energy",frame=f); FO.scale=(max(.001,0.30+1.5*max(0,u)**.5) if u>=0 else .001,)*3; FO.keyframe_insert("scale",frame=f); EMI.inputs[1].default_value=0 if u<0 else 1.3*math.exp(-u*10); EMI.inputs[1].keyframe_insert("default_value",frame=f); DEN.inputs[1].default_value=0 if u<0 else 1.1*math.exp(-u*3); DEN.inputs[1].keyframe_insert("default_value",frame=f)
        if PL=="arcane": c=C["arcane"][1]+Vector((0,0,.9))+DI['F']*1.6; COH.location=c.lerp(CON,cl((t-TA)/.13)); COH.scale=((.16,)*3 if u<0 else (.0001,)*3); COH.keyframe_insert("location",frame=f); COH.keyframe_insert("scale",frame=f)
    for o,p0,v0,w0,r0,n0 in TRO: u=max(0,t-n0); o.location=(p0+v0*u-Vector((0,0,.5*G_*u*u))) if u>0 else Vector((0,0,-50)); o.rotation_euler=[r0[c_]+w0[c_]*u for c_ in range(3)]; o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_euler",frame=f)

# specular_factor no hace nada en Cycles: el brillo de la luna se quita con visible_glossy
if PL in("tiembla","espaldas"): lu.visible_glossy=False
if PL=="sale": l2.visible_glossy=False
def lejos_(rad=5.0): # fuera los copos que pasan pegados a la camara: con el desenfoque parecen palos
    for o_ in [o_ for o_ in bpy.data.objects if o_.name.startswith("copos")]:
        n_=len(o_.data.vertices); X_=np.empty(n_*3,np.float32); o_.data.vertices.foreach_get("co",X_); X_=X_.reshape(-1,3); m_=np.zeros(n_,bool)
        for f_ in range(min(FR)-1,max(FR)+2):
            for s_ in (-.25,0,.25):
                S.frame_set(f_,subframe=s_ if s_>=0 else 0); m_|=((X_+np.array(o_.matrix_world.translation)-np.array(co.matrix_world.translation))**2).sum(1)<rad*rad
        X_[m_]=(0,0,-500); o_.data.vertices.foreach_set("co",X_.ravel()); o_.data.update(); print("render copos",o_.name,int(m_.sum()),n_,flush=True)
lejos_(float(os.environ.get("LEJOS","5")))
S.cycles_curves.shape='RIBBONS'; x=S.render; x.engine="CYCLES"; c=S.cycles; c.samples=int(MU); c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=10; c.transmission_bounces=8; c.transparent_max_bounces=24; c.volume_bounces=2; c.sample_clamp_indirect=6; c.caustics_reflective=c.caustics_refractive=False; CPU=os.environ.get("CPU")
if CPU: c.device="CPU"; c.denoising_use_gpu=False; x.threads_mode="FIXED"; x.threads=int(CPU)
else:
    pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in pr.devices]; c.device="GPU"; c.denoising_use_gpu=True
x.resolution_x,x.resolution_y,x.resolution_percentage=1920,816,int(ESCA); x.image_settings.file_format="OPEN_EXR"; x.image_settings.color_depth="16"; x.use_motion_blur=os.environ.get("MB","1")=="1"; x.motion_blur_shutter=.26 if GOLPE else .45
import OpenImageIO as oiio
for f in FR:
    t=time.time(); posa(f/30); aguas(f/30); S.frame_set(f); x.filepath=os.path.abspath(f"{SAL}/{f}.exr"); bpy.ops.render.render(write_still=True)
    b=oiio.ImageBuf(x.filepath); y=acabado.revela(b.get_pixels(oiio.FLOAT),sem=f,vin=.30,grano=.014,sat=float(os.environ.get('SAT','1.2')),contraste=1.22,exp=float(os.environ.get('EXPO','1.25'))); e=oiio.ImageBuf(oiio.ImageSpec(y.shape[1],y.shape[0],3,oiio.UINT8)); e.set_pixels(oiio.ROI(),y); e.write(os.path.abspath(f"{SAL}/_{f}.png")); os.replace(f"{SAL}/_{f}.png",f"{SAL}/{f}.png"); print("render",f,round(time.time()-t),"s",flush=True)
