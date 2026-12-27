import sys,pickle; sys.path.insert(0,"."); from ocho_c import *; from bat import *; from hornea8 import en
def serie(s,a,f0,v,n,bu):
    J=s.J; cl=s.anim(a); us=np.unique(np.concatenate([s.m["ix"][x:x+b] for _,x,b,_ in s.pi])); o=[]
    for i in range(n):
        q=en(cl,f0+i*v/30,bu); o.append(C(posa(s.m,J,s.inf,{h:tuple(z[None] for z in t) for h,t in q.items()},1))[0][us])
    return np.array(o,np.float32)
def malla(s,nom):
    us=np.unique(np.concatenate([s.m["ix"][x:x+b] for _,x,b,_ in s.pi])); re_=np.full(len(s.m["v"]),-1); re_[us]=np.arange(len(us)); ts=list(dict.fromkeys(t for *_,t in s.pi)); F=[];M=[]
    for _,a,b,t in s.pi: F.append(re_[s.m["ix"][a:a+b][:,::-1]]); M+=[ts.index(t)]*b
    for j,t in enumerate(ts): tex(s.w.get(t)).convert("RGB").save(f"pl/bat-{nom}-{j}.png")
    return dict(F=np.concatenate(F),M=np.array(M),uv=s.m["uv"][us],nt=len(ts))
D={}
for m in ESC:
    s=abre(m); d=malla(s,m); d["idle"]=serie(s,*IDLE[m],60,1); d["run"]=serie(s,*RUN[m],40,1); d["ata"]=serie(s,*ATA[m],16,0); D[m]=d; print(m,d["ata"].shape,flush=True)
s=Campeon("SRU_Baron",0); s.pi=[p for p in s.pi if p[0]=="Body"]; d=malla(s,"baron")
for k,(a,f0,v) in BAR.items(): d[k]=serie(s,a,f0,v,40,k=="idle"); print(k,d[k][:,:,2].min().round(1),d[k][:,:,2].max().round(1),d[k][-1][:,1].min().round(1))
D["baron"]=d; pickle.dump(D,open("pl/bat.pkl","wb"),protocol=4)
