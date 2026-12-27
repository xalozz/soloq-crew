"""Campeones rehechos sobre la malla del juego: pelo suelto, escamas, hueso, cuero, metal. Lo que nace de la piel sale de coordenadas en reposo, así que no baila al animar."""
import bpy,os,numpy as np
import OpenImageIO as oiio
def tex(nm,t): return np.asarray(oiio.ImageBuf(f"pl/bat-{nm}-{t}.png").get_pixels(oiio.FLOAT),np.float32)[...,:3]
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def lee(T,uv): h,w=T.shape[:2]; return T[np.clip((uv[:,1]%1*h).astype(int),0,h-1),np.clip((uv[:,0]%1*w).astype(int),0,w-1)]
def normales(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); _,u=np.unique(np.round(V,4),axis=0,return_inverse=True); u=u.ravel(); a=np.zeros((u.max()+1,3))
    for k in range(3): np.add.at(a,u[F[:,k]],n)
    a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9; return a[u]
def malla(nm,V,F,uv,R,sub):
    me=bpy.data.meshes.new(nm); me.from_pydata(V.astype(float).tolist(),[],F.tolist()); li=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",li); q=uv[li].copy(); q[:,1]=1-q[:,1]; me.uv_layers.new(name="UVMap").data.foreach_set("uv",q.ravel().astype(np.float32)); a=me.attributes.new("reposo","FLOAT_VECTOR","POINT"); a.data.foreach_set("vector",R.astype(np.float32).ravel()); me.shade_smooth(); o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); w=o.modifiers.new("w","WELD"); w.merge_threshold=.0004; s=o.modifiers.new("s","SUBSURF"); s.levels=0; s.render_levels=sub; ACT[nm]=[lambda V_,g_: (me.vertices.foreach_set('co',V_.astype(np.float32).ravel()),me.update())]; return o
ACT={}
def mueve(nm,V,abajo=None):
    for f in ACT[nm]: f(V,abajo)
class N: # nodos cortos
    def __init__(s,nm): s.m=bpy.data.materials.new(nm); s.m.use_nodes=True; s.n=s.m.node_tree.nodes; s.l=s.m.node_tree.links; s.b=s.n["Principled BSDF"]
    def __call__(s,t,e={},**k):
        x=s.n.new(t if t.startswith("Shader") else "ShaderNode"+t); [setattr(x,a,v) for a,v in k.items()]
        for a,v in e.items():
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,x.inputs[a])
            else: x.inputs[a].default_value=v
        return x
    def mat(s,op,a,b=0,c=0): return s("Math",{0:a,1:b,2:c},operation=op).outputs[0]
    def ran(s,v,a,b,c=0,d=1): return s("MapRange",{0:v,1:a,2:b,3:c,4:d},interpolation_type="SMOOTHSTEP").outputs[0]
    def mez(s,k,a,b): x=s("Mix",{0:k,6:a if isinstance(a,bpy.types.NodeSocket) else (*a,1),7:b if isinstance(b,bpy.types.NodeSocket) else (*b,1)},data_type="RGBA"); return x.outputs[2]
    def pon(s,**k):
        for a,v in k.items():
            i=s.b.inputs[a.replace("_"," ")]
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,i)
            else: i.default_value=v if not isinstance(v,tuple) or len(v)==4 else ((*v,1) if i.type=="RGBA" else v)
    def img(s,arr,nom,nc=True):
        h,w=arr.shape[:2]; im=bpy.data.images.new(nom,w,h,alpha=False,float_buffer=nc); im.colorspace_settings.name="Non-Color" if nc else "sRGB"; a=np.ones((h,w,4),np.float32); a[...,:3]=arr if arr.ndim==3 else arr[...,None]; im.pixels.foreach_set(a[::-1].ravel()); im.pack(); return s("TexImage",image=im,interpolation="Cubic").outputs[0]
def blur(a,r):
    k=np.arange(-int(3*r+1),int(3*r+1)+1); g=np.exp(-k**2/(2*r*r)); g/=g.sum(); p=len(k)//2; a=np.asarray(a,np.float32)
    for x in(0,1): q=np.pad(a,[(p,p) if y==x else (0,0) for y in range(a.ndim)],"edge"); a=sum(w*np.take(q,np.arange(i_,i_+a.shape[x]),x) for i_,w in enumerate(g))
    return a.astype(np.float32)
def onda(P,f,s): r=np.random.default_rng(s); K=r.normal(size=(7,3))*f; A=r.normal(size=(7,3)); return np.sin(P@K.T+r.uniform(0,6.28,7))@A/2.6
def pelo(nm,V,F,uv,R,n,color,largo,sem=1,radio=.0005,caida=.35,padre=None,rug=.38,liso=0):
    """n pelos sembrados por la superficie; color y largo son funciones de la uv -> (n,3) y (n,)"""
    r=np.random.default_rng(sem); A=np.linalg.norm(np.cross(R[F[:,1]]-R[F[:,0]],R[F[:,2]]-R[F[:,0]]),axis=1); f=r.choice(len(F),n,p=A/A.sum()); a,b=r.random((2,n)); k=a+b>1; a[k],b[k]=1-a[k],1-b[k]; w=np.stack([1-a-b,a,b],1); I=F[f]; q=lambda X:(X[I]*w[...,None]).sum(1); u=q(uv); L=largo(u); s=L>0; I,w,u,L=I[s],w[s],u[s],L[s]; n=len(L); RR=q(R); c=color(u)*r.uniform(.72,1.18,(n,1)); L=L*r.uniform(.55,1.15,n); az=r.normal(size=(n,3))*.16
    base_=(onda(RR,38,sem)*.55+onda(RR,130,sem+1)*.40)*(1. if not liso else .5)+az
    def forma(V_,g_=None):
        P,NN=q(V_),q(normales(V_,F)); NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; me=base_-NN*(base_*NN).sum(1,keepdims=True); t=np.linspace(0,1,5)[None,:,None]
        if not liso: g=np.array([0,0,-1.])-NN*(-NN[:,2:3]); d=NN*.62+me*.55+g*caida; l=L
        else: # melena peinada: pegada al volumen, hacia atras y abajo; donde no hay caida, mas corta
            g0=np.array([0,.55,-.84]); g=g0-NN*(NN@g0)[:,None]; k=np.linalg.norm(g,axis=1); g/=k[:,None]+1e-6; l=L*np.clip(k*1.5,.35,1.); d=NN*.05+me*.16+g
        d/=np.linalg.norm(d,axis=1,keepdims=True); return P[:,None]+d[:,None]*l[:,None,None]*t+((g*caida*.8+me*.35) if not liso else (me*.22-NN*.05))[:,None]*l[:,None,None]*t**2.2-NN[:,None]*.0008
    X=forma(V)
    cd=bpy.data.hair_curves.new(nm); cd.add_curves([5]*n); cd.attributes["position"].data.foreach_set("vector",X.astype(np.float32).ravel()); ra=cd.attributes.get("radius") or cd.attributes.new("radius","FLOAT","POINT"); ra.data.foreach_set("value",(np.tile(np.array([1,.95,.8,.55,.12]),n)*radio).astype(np.float32)); ca=cd.attributes.new("tinte","FLOAT_COLOR","CURVE"); ca.data.foreach_set("color",np.concatenate([np.clip(c,0,1),np.ones((n,1))],1).astype(np.float32).ravel())
    m=N(nm+"-pelo"); h=m("BsdfHairPrincipled",{"Color":m("Attribute",attribute_name="tinte").outputs[0],"Roughness":rug,"Radial Roughness":.55}); m.l.new(h.outputs[0],m.n["Material Output"].inputs["Surface"]); cd.materials.append(m.m); ACT[padre.name.split('.')[0]].append(lambda V_,g_: (cd.attributes['position'].data.foreach_set('vector',forma(V_).astype(np.float32).ravel()),cd.update_tag())); o=bpy.data.objects.new(nm+"-pelo",cd); bpy.context.scene.collection.objects.link(o)
    if padre: o.parent=padre
    return o
def zonas_vaca():
    T=tex("vaca",0); h,w=T.shape[:2]; y,x=np.mgrid[0:h,0:w]/np.array([h,w])[:,None,None]; mx,mn=T.max(-1),T.min(-1); cr=mx-mn; r,g,b=T[...,0],T[...,1],T[...,2]
    traje=((x<.285)&(y>.17)|(x>.29)&(x<.56)&(y>.13)&(y<.80)|(x>.29)&(y>.60))&(cr<.24)&~((r>g+.10)&(r>.3))&~((r>b+.025)&(mx<.40))&~((x>.055)&(x<.245)&(y>.85)&(y<.935))&~((x>.475)&(x<.575)&(y>.655)&(y<.745)); cara=(x<.255)&(y<.245); roja=cara&(r>.55)&(g<.3); cresta=(b>.45)&(b>r+.22)&(x>.5)&(y<.64); rosa=(r>.45)&(r>g+.16)&(r>b+.05)&~cresta; oro=(r>.42)&(g>.28)&(b<.42)&(r>b+.16)&~rosa; cuero=(r>b+.03)&(mx<.45)&~traje&~oro; ge=(r>.35)&(b>.35)&(g<.28)&(x>.45)
    return T,dict(traje=traje,cara=cara,roja=roja,cresta=cresta,rosa=rosa,oro=oro,cuero=cuero,gema=ge,aro=(x>.055)&(x<.245)&(y>.85)&(y<.935))
def vaca(V,R,F,uv,pelos=900000,sub=2):
    T,Z=zonas_vaca(); f=lambda k,r=1.2:blur(Z[k].astype(np.float32),r); L=T@np.array([.3,.59,.11],np.float32); blanco=blur((blur(L,2)>.31).astype(np.float32),1.6)[...,None]; su=np.array([.80,.77,.72])*blanco+np.array([.020,.018,.020])*(1-blanco); o=malla("vaca",V,F,uv,R,sub); m=N("vaca-base"); tr=m.img(f("traje"),"v-tr"); C=lin(T); c=np.where(Z["traje"][...,None],su*.55,C); ro=np.full(L.shape,.62); ro[Z["rosa"]]=.38; ro[Z["oro"]]=.30; ro[Z["cuero"]]=.50; ro[Z["cresta"]]=.06; ro[Z["gema"]]=.08; c=np.where(Z["oro"][...,None],np.array([.78,.50,.17])*(.35+1.1*L[...,None]),c); c=np.where(Z['aro'][...,None],np.array([.70,.66,.60]),c); ro[Z['aro']]=.22; at=m("Attribute",attribute_name="reposo").outputs[1]
    cc=m.img(np.clip(c,0,1),"v-c"); no=m("TexNoise",{"Vector":at,"Scale":46.,"Detail":8.}).outputs[0]; fi=m("TexNoise",{"Vector":at,"Scale":260.,"Detail":3.}).outputs[0]; al=m.img(L,"v-l"); hh=m.mat("ADD",m.mat("MULTIPLY",al,.7),m.mat("ADD",m.mat("MULTIPLY",no,.45),m.mat("MULTIPLY",fi,.22))); bu=m("Bump",{"Strength":.55,"Distance":.012,"Height":hh}); m.pon(Base_Color=cc,Roughness=m.mat("ADD",m.img(ro,"v-ro"),m.mat("MULTIPLY",m.mat("SUBTRACT",no,.5),.35)),Metallic=m.img(np.maximum(f("oro"),f("aro")),"v-me"),Normal=bu.outputs[0],Subsurface_Weight=m.mat("MULTIPLY",m.img(f("rosa"),"v-ss"),.35),Subsurface_Radius=(1.,.35,.2),Subsurface_Scale=.03,Transmission_Weight=m.mat('MULTIPLY',m.img(f('cresta'),'v-t'),.72),IOR=1.5,Emission_Color=(1.,.06,.02),Emission_Strength=m.mat("MULTIPLY",m.img(f("roja",.8),"v-e"),9.)); o.data.materials.append(m.m)
    ztr,zca,zcr=Z["traje"],Z["cara"]&~Z["roja"],Z["cresta"]; col=np.where(ztr[...,None],su,np.where(zcr[...,None],C*1.25,C*1.5)); lg=np.where(ztr,.020,np.where(zca,.012,np.where(zcr,0,0))).astype(np.float32); pelo("vaca",V,F,uv,R,pelos,lambda u:lee(col,u),lambda u:lee(lg,u),radio=.00062,padre=o); return o
def zonas_baron():
    T=tex("baron",0); r,g,b=T[...,0],T[...,1],T[...,2]; L=T@np.array([.3,.59,.11],np.float32); return T,L,dict(hueso=(r>b+.07)&(g>b+.01)&(L>.20),ojo=(r>.62)&(b>.40)&(g<.45),carne=(r>g+.10)&(r>b-.02)&(L<.34)&~((g>b+.01)&(L>.2)),vena=(b>.42)&(g<.22)&(r<.62),claro=(g>r+.05)&(L>.30))
def hilos(nm,V,F,uv,R,n,mask,largo,radio,sem=5,padre=None,puentes=.0):
    """baba y agua: hilos que cuelgan con curva y se afinan hasta la gota, y puentes flojos entre dos puntos cercanos"""
    r=np.random.default_rng(sem); fn=normales(V,F)[F].mean(1)[:,2]; A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)*(fn<-.25)*lee(mask.astype(np.float32),uv[F].mean(1)); C0=V[F].mean(1); A*=np.clip(onda(C0,4.,sem+3)[:,0],0,None)**2+.02 # en racimos
    f=r.choice(len(F),n,p=A/A.sum()); w=r.dirichlet((1,1,1),n); L=largo*(r.random(n)**3.2+.04); q=lambda X_,f_,w_:(X_[F[f_]]*w_[...,None]).sum(1); P0=q(V,f,w); np_=int(n*puentes); D2=((P0[:np_,None]-P0[None])**2).sum(-1); D2[(D2<.05**2)|(D2>(.55*largo)**2)]=9e9; pa=D2.argmin(1) if np_ else np.zeros(0,int); ok=np.zeros(n,bool); ok[:np_]=D2.min(1)<9e8 if np_ else False; f2,w2=f.copy(),w.copy(); f2[:np_],w2[:np_]=f[pa],w[pa]; K=12; t=np.linspace(0,1,K); fa=r.uniform(0,6.28,(n,3)); am=r.uniform(.02,.11,(n,1)); fl=r.uniform(.15,.6,n)*largo*.45
    def forma(V_,g_=None):
        g=np.array([0,0,-1.]) if g_ is None else np.asarray(g_,float); P,Q=q(V_,f,w),q(V_,f2,w2); e1=np.cross(g,[1.,.2,0]); e1/=np.linalg.norm(e1); e2=np.cross(g,e1); s1=np.sin(fa[:,:1]+t*2.6)-np.sin(fa[:,:1]); s2=np.sin(fa[:,1:2]+t*3.7)-np.sin(fa[:,1:2]); X=P[:,None]+(L[:,None]*t)[...,None]*g+(am*L[:,None]*s1*1.4)[...,None]*e1+(am*L[:,None]*s2)[...,None]*e2; Y=P[:,None]*(1-t)[None,:,None]+Q[:,None]*t[None,:,None]+(fl[:,None]*4*t*(1-t))[...,None]*g; return np.where(ok[:,None,None],Y,X)
    pc=np.array([3.0,1.5,.80,.55,.42,.36,.33,.33,.38,.75,1.25,.5]); pp=np.array([2.6,1.3,.75,.5,.42,.40,.40,.42,.5,.75,1.3,2.6]); ra=radio*r.uniform(.35,1.4,n)[:,None]*np.where(ok[:,None],pp,pc); cd=bpy.data.hair_curves.new(nm); cd.add_curves([K]*n); cd.attributes["position"].data.foreach_set("vector",forma(V).astype(np.float32).ravel()); a=cd.attributes.get("radius") or cd.attributes.new("radius","FLOAT","POINT"); a.data.foreach_set("value",ra.astype(np.float32).ravel()); m=N(nm); m.pon(Base_Color=(.90,.95,1.),Transmission_Weight=.95,Roughness=.05,IOR=1.34,Coat_Weight=.2); cd.materials.append(m.m); o=bpy.data.objects.new(nm,cd); bpy.context.scene.collection.objects.link(o); o.parent=padre; ACT[padre.name.split('.')[0]].append(lambda V_,g_: (cd.attributes['position'].data.foreach_set('vector',forma(V_,g_).astype(np.float32).ravel()),cd.update_tag())); return o
def baron(V,R,F,uv,sub=3,disp=1.):
    """el dibujo y los colores del juego; piel lisa y mojada, placas solo donde es verdoso, marfil en pinchos y dientes"""
    T,L,Z=zonas_baron(); f=lambda k,r=1.5:blur(Z[k].astype(np.float32),r); o=malla("baron",V,F,uv,R,sub); m=N("baron"); at=m("Attribute",attribute_name="reposo").outputs[1]; hu,ca=m.img(f("hueso",1.2),"b-h"),m.img(f("carne",2),"b-ca"); pl=m.img(np.clip(blur(Z["claro"].astype(np.float32),7)*1.6,0,1),"b-pl"); C=lin(T); g=C.mean(-1,keepdims=True); base=np.clip((g+(C-g)*1.05)*.82,0,1); marfil=np.array([.80,.66,.42])*np.clip((L[...,None]-.12)*1.75,.05,1.); h=f("hueso",1.2)[...,None]; ce=f("carne",2)[...,None]*(1-h); base=base*(1-h)+marfil*h; base=base*(1-ce*.6)+np.array([.30,.018,.060])*(.35+1.6*L[...,None])*ce*.6
    c=m.img(base.astype(np.float32),"b-c"); al=m.img(blur(L,1.6),"b-l"); v=m("TexVoronoi",{"Vector":at,"Scale":17.},feature="DISTANCE_TO_EDGE").outputs[0]; es=m.mat("MULTIPLY",m.ran(v,0,.11),pl); mp=m("Mapping",{"Vector":at,"Scale":(1.,1.,3.4)}).outputs[0]; ar=m("TexNoise",{"Vector":mp,"Scale":5.5,"Detail":7.,"Roughness":.55}).outputs[0]; po=m("TexNoise",{"Vector":at,"Scale":70.,"Detail":4.}).outputs[0]; noh=m.mat("SUBTRACT",1,hu)
    hh=m.mat("ADD",m.mat("MULTIPLY",al,1.5),m.mat("ADD",m.mat("MULTIPLY",es,.16),m.mat("MULTIPLY",m.mat("MULTIPLY",ar,noh),.22))); di=m("Displacement",{"Height":hh,"Midlevel":.6,"Scale":.034*disp}); m.l.new(di.outputs[0],m.n["Material Output"].inputs["Displacement"]); m.m.displacement_method="BOTH"; bu=m("Bump",{"Strength":m.mat("MULTIPLY",noh,.10),"Distance":.012,"Height":po})
    cav=m.mat("ADD",.72,m.mat("MULTIPLY",m.ran(ar,.30,.60),.36)); col=m("Mix",{0:1.,6:c,7:m("CombineColor",{0:cav,1:cav,2:cav}).outputs[0]},data_type="RGBA",blend_type="MULTIPLY").outputs[2]; mo=m.ran(m("TexNoise",{"Vector":m("Mapping",{"Vector":at,"Scale":(2.2,2.2,.30)}).outputs[0],"Scale":2.6,"Detail":5.}).outputs[0],.36,.60)
    em=m.mat("ADD",m.mat("MULTIPLY",m.img(f("ojo",.8),"b-o"),10.),m.mat("MULTIPLY",m.img(f("vena",2),"b-v"),.35)); m.pon(Base_Color=col,Roughness=m.mat("ADD",.32,m.mat("MULTIPLY",m.mat("SUBTRACT",1,mo),.18)),Specular_IOR_Level=.5,Coat_Weight=m.mat("ADD",.30,m.mat("MULTIPLY",mo,.45)),Coat_Roughness=.24,Normal=bu.outputs[0],Subsurface_Weight=m.mat("ADD",m.mat("MULTIPLY",ca,.30),m.mat("MULTIPLY",hu,.22)),Subsurface_Radius=(1.,.45,.25),Subsurface_Scale=.07,Emission_Color=(.95,.10,.75),Emission_Strength=em); o.data.materials.append(m.m)
    boca=Z["carne"]|Z["hueso"]&(blur(Z["carne"].astype(np.float32),14)>.04); hilos("baba",V,F,uv,R,240,boca,.95,.0042,5,o,.5); hilos("agua-cae",V,F,uv,R,260,np.ones(L.shape,bool),.30,.0035,6,o); return o
def _zona(nm,t):
    """qué es cada trozo de textura: máscaras de metal, tela, piel mojada, cuero, escama; y dónde sale pelo, de qué largo"""
    T=tex(nm,t); h,w=T.shape[:2]; y,x=np.mgrid[0:h,0:w]/np.array([h,w])[:,None,None]; r,g,b=T[...,0],T[...,1],T[...,2]; mx,mn=T.max(-1),T.min(-1); no=np.zeros((h,w),bool); oro=(r>b+.12)&(g>b+.03)&(r<.95)&(r>.22); z=dict(carne=no,ojo=no,metal=no,tela=no,piel=no,cuero=no,escama=no,laca=no); L=np.zeros((h,w)); K=1.15
    if nm=="abeja":
        am=(r>b+.22)&(r>.30); cu=(x<.40)&(y<.63)&am|(x>.32)&(x<.68)&(y>.69)&am; pl=(x>.67)&(y>.42)&(r>.6)&(b<.45); os=(x<.36)&(y>.62); bl=(x<.36)&(y>.22)&(y<.34)&~am; L=np.where(pl,.055,np.where(cu,.022,np.where(os,.009,np.where(bl,.030,0)))); gr=(mx-mn<.12)&(mx>.35)&~bl; z.update(metal=gr&(L==0),cuero=(L==0)&~gr); K=1.0
    if nm=="cho":
        ve=(g>r+.05)&(g>b+.03)&(g>.16)|(g>b+.12)&(r>b+.12)&(y>.6); bl=(mx-mn<.16)&(mx>.55)&(x>.35)&(y<.75); ro=(r>.45)&(g<.45)&(x>.40)&(x<.86)&(y>.60)&(y<.84); L=np.where(bl&(y>.15),.060,np.where(ro,.030,np.where(ve,.034,0))); z.update(laca=(L==0))
    if nm=="tresh": ti=(mx-mn<.30)&(mx>.45)&(y<.25)&(x>.24)&(x<.68); z.update(metal=oro|(x>.94)|(x>.76)&(y>.80),tela=(~oro)&((x>.26)&(y<.62)&(x<.80)&(y>.06)&~ti|(y>.44)&(x<.70)),laca=(x>.70)&(y>.50)&~oro)
    if nm=="fizzv": hu=(r>b+.05)&(g>b+.02)&(mx>.35); z.update(piel=~hu,laca=hu)
    if nm=="heimer":
        me=(x<.48)&(y<.52)&(b>r); ba=(x>.48)&(x<.76)&(y<.45)&(mx-mn<.22)&(mx>.35); L=np.where(me,.085,np.where(ba,.050,0)); es=(r>b+.12)&(g<.42)&(y>.30)&(x>.15); z.update(metal=oro&(y<.65)&(g>.28)&(x>.5)&~es,escama=es,cuero=(b>r+.03)&~me&(L==0)); K=1.35
    if nm=="diana":
        if t==1: L=np.where((r>.12)&(r>g+.08),.040,0); K=1.2
        elif t==2: z.update(metal=mx<.5,laca=mx>=.5)
        else: ca=(x<.29)&(y<.23); z.update(metal=~ca&(y>.2)|(x>.33),laca=no)
    if nm=="arcane":
        if t==0: az=(b>r+.18)&(b>.28)&((y<.22)&(x>.38)|(x>.86)|(y>.78)&(x>.4)); L=np.where(az,.035,0); pi=(r>.45)&(mx-mn<.25); sk=(r>=mx-.03)&(r-g>.015)&(r-g<.26)&(mx>.40)&(g>.26)&(L==0)&~((x>.20)&(x<.49)&(y>.46)&(y<.61))&~((y>.55)&(x<.24)); sk|=(x>.12)&(x<.33)&(y>.07)&(y<.20)&(L==0); z.update(tela=(y>.55)&(x<.47)&~pi&~sk,cuero=(mx<.32)&(L==0)&~sk,carne=sk,ojo=(x>.075)&(x<.155)&(y<.075)&(b<r+.1)); L=L*1.5; K=1.05
        else: z.update(metal=(b<r+.25)&(mx-mn<.45),laca=(r>g+.2)&(b>g+.1))
    return T,z,L.astype(np.float32),K
def general(nm,V,R,F,uv,M,sub=2,pelos=500000):
    o=malla(nm,V,F,uv,R,sub if len(F)<15000 else 1); o.data.polygons.foreach_set("material_index",np.asarray(M,np.int32)); AL=np.ptp(R[:,2])
    for t in range(int(M.max())+1):
        T,z,LG,K=_zona(nm,t); L=T@np.array([.3,.59,.11],np.float32); m=N(f"{nm}{t}"); at=m("Attribute",attribute_name="reposo").outputs[1]
        if nm=="abeja" and t in(1,2):
            if t==1: m.pon(Base_Color=(.95,.88,.70),Alpha=.30,Roughness=.06,Coat_Weight=1.)
            else: m.pon(Base_Color=(1.,.40,.02),Roughness=.05,Transmission_Weight=.5,IOR=1.45,Emission_Color=(1.,.34,.02),Emission_Strength=.8,Coat_Weight=1.)
            o.data.materials.append(m.m); continue
        f=lambda k:m.img(blur(z[k].astype(np.float32),1.2),f"{nm}{t}-{k}"); me,te,pi,cu,es,la=(f(k) for k in("metal","tela","piel","cuero","escama","laca")); sk,oj=f("carne"),f("ojo"); C=lin(T)*K; C=np.where((LG>0)[...,None],C*.6,C); C=np.where(z['carne'][...,None],np.clip(C,0,1)**.86*np.array([.90,.76,.70]),C); C=np.where((z['metal']&(nm=='diana'))[...,None],C*1.7+.012,C); c=m.img(np.clip(C,0,1).astype(np.float32),f"{nm}{t}-c"); al=m.img(blur(L,1.2),f"{nm}{t}-l"); s=1.7/AL
        no=m("TexNoise",{"Vector":at,"Scale":26.*s,"Detail":8.}).outputs[0]; fi=m("TexNoise",{"Vector":at,"Scale":170.*s,"Detail":3.}).outputs[0]; vo=m("TexVoronoi",{"Vector":at,"Scale":34.*s},feature="DISTANCE_TO_EDGE").outputs[0]; u=m("TexCoord").outputs[2]; ho=m.mat("MULTIPLY",m("TexWave",{"Vector":u,"Scale":260.,"Distortion":.8},bands_direction="X").outputs[1],m("TexWave",{"Vector":u,"Scale":260.,"Distortion":.8},bands_direction="Y").outputs[1])
        ra=m.ran(m("TexNoise",{"Vector":m("Mapping",{"Vector":at,"Scale":(9.*s,60.*s,14.*s)}).outputs[0],"Scale":2.,"Detail":6.}).outputs[0],.60,.68); hh=m.mat("ADD",m.mat("MULTIPLY",al,m.mat("SUBTRACT",1.,m.mat("MULTIPLY",sk,.88))),m.mat("ADD",m.mat("MULTIPLY",te,m.mat("MULTIPLY",ho,.14)),m.mat("ADD",m.mat("MULTIPLY",es,m.mat("MULTIPLY",m.ran(vo,0,.12),.55)),m.mat("ADD",m.mat("MULTIPLY",cu,m.mat("MULTIPLY",no,.6)),m.mat("MULTIPLY",fi,.10))))); bu=m("Bump",{"Strength":.55,"Distance":.007*AL,"Height":hh})
        ro=.46; mo=m.mat("MULTIPLY",m.mat("SUBTRACT",no,.5),.4)
        for k,v in((me,.27),(te,.80),(pi,.33),(cu,.52),(es,.34),(la,.48),(sk,.44),(oj,.06)): ro=m("Mix",{0:k,2:ro,3:v}).outputs[0]
        ro=m.mat("ADD",m.mat("ADD",ro,mo),m.mat("MULTIPLY",m.mat("ADD",la,me),m.mat("MULTIPLY",ra,.22))); fc=f"pl/{nm}-g{t}.png"; em=0.
        if os.path.exists(fc): em=m.mat("MULTIPLY",m("TexImage",image=bpy.data.images.load(os.path.abspath(fc))).outputs[0],3.); m.n[-1]
        m.pon(Base_Color=c,Roughness=ro,Metallic=m.mat("MULTIPLY",me,.85),Normal=bu.outputs[0],Coat_Weight=m.mat("ADD",m.mat("MULTIPLY",pi,.45),m.mat("ADD",m.mat("MULTIPLY",la,.25),oj)),Coat_Roughness=.08,Sheen_Weight=m.mat("MULTIPLY",te,.35),Subsurface_Weight=m.mat("ADD",m.mat("MULTIPLY",pi,.15),m.mat("MULTIPLY",sk,.45)),Subsurface_Radius=(1.,.36,.22) if nm=="arcane" else (1.,.4,.5),Subsurface_Scale=(.012 if nm=="arcane" else .03)*AL,Emission_Color=c,Emission_Strength=em); o.data.materials.append(m.m)
        if LG.max()>0:
            k=np.asarray(M)==t; pelo(f"{nm}{t}",V,F[k],uv,R,pelos if nm!="cho" else 900000,(lambda C_:lambda q:lee(C_,q))(np.clip(lin(T)*K*1.15*np.array({'abeja':(.62,.40,.24)}.get(nm,(1.,1.,1.))),0,1)),(lambda L_:lambda q:lee(L_,q))(LG*AL/2.05*(1. if nm!="cho" else .62)),radio=.00040*AL,caida=dict(diana=1.6,arcane=1.0,heimer=.9).get(nm,.35),padre=o,liso=nm in('diana','arcane'),rug=.24 if nm in('diana','arcane') else .38)
    return o
