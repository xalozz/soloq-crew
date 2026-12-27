import bpy,math,numpy as np
def _mat(n,c,ro,tr=0,sss=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N["Principled BSDF"]; oi=N.new("ShaderNodeObjectInfo"); g=N.new("ShaderNodeNewGeometry"); mx=N.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[6].default_value=(*c[0],1); mx.inputs[7].default_value=(*c[1],1); ad=N.new("ShaderNodeMath"); ad.operation="MULTIPLY_ADD"; ad.inputs[1].default_value=.5; L.new(oi.outputs["Random"],ad.inputs[0]); mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=.5; L.new(g.outputs["Random Per Island"],mu.inputs[0]); L.new(mu.outputs[0],ad.inputs[2]); L.new(ad.outputs[0],mx.inputs[0]); L.new(mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=ro
    if sss: b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Scale"].default_value=.05
    return m
def mats(): return [_mat("pn_aguja",((.010,.022,.014),(.030,.052,.026)),.62),_mat("pn_corteza",((.022,.016,.012),(.050,.038,.029)),.9),_mat("pn_nieve",((.74,.79,.86),(.84,.87,.91)),.55,sss=.15)]
def pino(sem,M,alto=11.,nieve=1.):
    """abeto con ramas, ramillas y agujas sueltas, y la nieve apoyada en las ramas"""
    r=np.random.default_rng(sem); V=[];Fa=[];Mi=[];n0=0
    def mete(v,f,m):
        nonlocal n0; V.append(v); Fa.append(f+n0); Mi.append(np.full(len(f),m)); n0+=len(v)
    k=9; hs=np.linspace(-.6,alto,16); an=np.arange(k)/k*6.2832; ra=np.interp(hs,[-.6,.4,alto],[alto*.024,alto*.017,.012]); cx=np.cumsum(r.normal(0,.018,16)); cy=np.cumsum(r.normal(0,.018,16)); v=np.stack([np.stack([cx[i]+np.cos(an)*ra[i],cy[i]+np.sin(an)*ra[i],np.full(k,hs[i])],1) for i in range(16)]).reshape(-1,3); q=np.array([[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(15) for j in range(k)]); mete(v,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]),1)
    t=(1+5**.5)/2; iv=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)])/1.9; ic=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    z=alto*.09; ag=[]; nv=[]; ab=alto*r.uniform(.19,.25)
    while z<alto*.985:
        a=z/alto; nb=r.integers(5,8) if a<.9 else 4
        for _ in range(nb):
            th=r.uniform(0,6.2832); L=ab*(1-a)**.80*r.uniform(.62,1.12)+.12; zz=z+r.uniform(-.12,.12); d=np.array([math.cos(th),math.sin(th),0]); la=np.array([-d[1],d[0],0]); dr=r.uniform(.22,.42)*(1-a*.9)-.25*a; P=lambda s:np.outer(s*L,d)+np.stack([np.interp(zz,hs,cx)+0*s,np.interp(zz,hs,cy)+0*s,zz-dr*L*s**1.25+.13*L*s**4],1)
            s=np.linspace(0,1,7); p=P(s); w=.022*L*(1-s*.85)+.003; v=np.concatenate([p+la*w[:,None],p-la*w[:,None],p+np.array([0,0,1])*w[:,None]]); f=[]
            for i in range(6):
                for (o1,o2) in((0,7),(7,14),(14,0)): f+=[[o1+i,o2+i,o2+i+1],[o1+i,o2+i+1,o1+i+1]]
            mete(v,np.array(f),1)
            nt=max(5,int(L/.075)); st=np.linspace(.10,1,nt); b=P(st)
            for sg in(-1,1):
                le=L*.34*np.sin(np.clip(st*1.05+.12,0,1)*2.6)*r.uniform(.7,1.15,nt)+.05; di=la*sg*.80+d*.62+np.stack([0*st,0*st,-.20+r.normal(0,.10,nt)],1); di/=np.linalg.norm(di,axis=1,keepdims=True)
                for i in range(nt):
                    m=max(6,int(le[i]/.019)); q=r.random(m); c=b[i]+np.outer(q*le[i],di[i]); dd=r.normal(size=(m,3))*.55+di[i]*.75; dd/=np.linalg.norm(dd,axis=1,keepdims=True); ag.append((c,dd))
            ns=max(2,int(L/.11)); 
            for s_ in r.uniform(.12,.98,int(ns*1.7*nieve)): c=P(np.array([s_]))[0]+la*r.normal(0,.10*L*(1.1-abs(s_-.55)))+np.array([0,0,.035]); nv.append((c,r.uniform(.07,.19)*(.55+.35*L),d,la))
        z+=r.uniform(.20,.32)*(1-.35*a)
    c=np.concatenate([x[0] for x in ag]); dd=np.concatenate([x[1] for x in ag]); m=len(c); sd=np.cross(dd,r.normal(size=(m,3))); sd/=np.linalg.norm(sd,axis=1,keepdims=True); le=r.uniform(.055,.105,(m,1)); v=np.stack([c-sd*.0062,c+sd*.0062,c+dd*le],1).reshape(-1,3); mete(v,np.arange(m*3).reshape(-1,3),0)
    for c,e,d,la in nv: j=1+r.normal(0,.20,(12,1)); mete(c+(iv*j)@np.stack([d*e*1.35,la*e,np.array([0,0,1])*e*.50]),ic,2)
    V=np.concatenate(V).astype(np.float32); Fa=np.concatenate(Fa); Mi=np.concatenate(Mi); me=bpy.data.meshes.new(f"pino{sem}"); me.vertices.add(len(V)); me.vertices.foreach_set("co",V.ravel()); me.loops.add(len(Fa)*3); me.loops.foreach_set("vertex_index",Fa.ravel().astype(np.int32)); me.polygons.add(len(Fa)); me.polygons.foreach_set("loop_start",np.arange(len(Fa),dtype=np.int32)*3); [me.materials.append(x) for x in M]; me.polygons.foreach_set("material_index",Mi.astype(np.int32)); me.polygons.foreach_set("use_smooth",Mi==2); me.update(calc_edges=True); print("pino",sem,len(Fa)); return me
