# v14final + frase nueva del total (quita la vieja y pone la nueva, misma cadena que sonido.py) + fuegos artificiales del pueblo
import numpy as np,sys,wave; from scipy.io import wavfile; from scipy.signal import butter,sosfiltfilt,resample_poly
SR=48000; O="D:/Almacenamiento/General/codigos/soloq-crew/video/out/"; K=int(sys.argv[1]); C={1:(15.96,19.25),2:(15.94,19.22),3:(16.2,19.58)}[K]
def lee(f):
    s,x=wavfile.read(f); x=x/32768 if x.dtype==np.int16 else x.astype(float); x=x[:,None] if x.ndim==1 else x; x=np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]; return x if s==SR else resample_poly(x,SR,s,axis=0)
db=lambda q:20*np.log10(np.sqrt((np.asarray(q)**2).mean())+1e-9)
EQ=[(20,-9),(60,-5),(120,-4),(250,-2.5),(500,-.5),(900,.5),(1600,2.5),(3000,2.8),(5600,2),(9000,1.5),(16000,0),(24000,0)]
def timbre(x): F=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(F*(10**(np.interp(np.log(f+1),[np.log(a+1) for a,_ in EQ],[b for _,b in EQ])/20))[:,None],len(x),axis=0)
pas=lambda x:timbre(sosfiltfilt(butter(2,65,"high",fs=SR,output="sos"),x,axis=0)); act=lambda x:np.abs(x[:,0])>.08*np.abs(x).max()
Y=lee("v12/v14final.wav"); i=int(28.9*SR); v=pas(lee(O+"enero-voz-arconte/05-partidas.wav"))
b=Y[i:i+len(v)]; h=lambda q:sosfiltfilt(butter(4,(300,5000),"band",fs=SR,output="sos"),q,axis=0); g=(h(b)*h(v)).sum()/(h(v)**2).sum(); lag=np.argmax([ (h(Y[i+d:i+d+len(v)])*h(v)).sum() for d in range(-3,4)])-3
R=b-v*g; print("ganancia vieja",round(20*np.log10(g),2),"desfase",lag,"antes",db(h(b)).round(1),"tras quitarla",db(h(R)).round(1),"justo despues",db(h(Y[i+len(v)+4800:i+len(v)+SR])).round(1))
n=lee(O+f"voz/p{K}.wav")[int(C[0]*SR):int(C[1]*SR)].copy(); a=int(.03*SR); z=int(.08*SR); n[:a]*=np.linspace(0,1,a)[:,None]; n[-z:]*=np.linspace(1,0,z)[:,None]; n=pas(n); n*=10**((db(v[act(v),0]*g)-db(n[act(n),0]))/20)
Y[i:i+len(v)]=R; Y[i:i+len(n)]+=n
# --- fuegos artificiales: cada uno en el fotograma en que se abre su palmera (tiempos de pueblo.py), lejanos y flojos
F=lambda n:lee(f"fuegos/{n}.wav"); lp=lambda x,f:sosfiltfilt(butter(2,f,"low",fs=SR,output="sos"),x,axis=0); hp=lambda x,f:sosfiltfilt(butter(2,f,"high",fs=SR,output="sos"),x,axis=0)
Z=np.zeros_like(Y); T=[(13.75,-30,-70),(14.55,26,-95),(15.2,-8,-120),(15.75,48,-110),(16.1,-46,-130),(16.45,10,-150),(16.75,60,-140),(17.0,-20,-160)]; NIV=[.5,.5,.6,.8,1.,1.05,1.05,1.1]
H=["MissileBarrageMissile_hit-0","Valkyrie_hit-1","MissileBarrageMissile_hit-2","Valkyrie_hit-0","MissileBarrageMissile_hit-1","Valkyrie_hit-2","MissileBarrageMissile_hit-0","PhosphorusBomb_hit-0"]
ref=np.sqrt((Y[int(13*SR):int(17.3*SR)]**2).mean()); G=float(sys.argv[3]) if len(sys.argv)>3 else .8
def env(y,ms): q=int(SR*ms/1000); return np.sqrt(np.convolve((y**2).mean(1),np.ones(q)/q,"same"))
for k,((t,dx,dz),nm) in enumerate(zip(T,H)):
    x=lp(hp(F(nm),45),1500)[:int(1.5*SR)]; e=env(x,8); d=int(np.argmax(e>.5*e[:SR].max())); x=x/env(x,120).max(); q=len(x)-d; x[d:]*=np.exp(-np.arange(q)/SR*2.2)[:,None]
    c=hp(lp(F(f"Valkyrie_firework-{(0,1,3)[k%3]}"),6000),900)[:int(1.6*SR)]; c=c/env(c,120).max()*.33; m=int(.25*SR); c[:m]*=np.linspace(0,1,m)[:,None]; c[-SR//2:]*=np.linspace(1,0,SR//2)[:,None] # chisporroteo de la palmera
    y=np.zeros((max(len(x),d+int(.12*SR)+len(c)),2)); y[:len(x)]+=x; y[d+int(.12*SR):d+int(.12*SR)+len(c)]+=c; p=np.clip(dx/70,-1,1)*.6; y*=np.array([1-max(0,p),1+min(0,p)])*NIV[k]*ref*G; j=int(t*SR)-d; Z[j:j+len(y)]+=y
fi=np.interp(np.arange(len(Z))/SR,[0,17.3,18.1,18.2,140],[1,1,0,0,0]); Z*=fi[:,None]
for a_,b_ in((13.5,15),(15,16),(16,17.3)): s=slice(int(a_*SR),int(b_*SR)); print("fuegos",a_,db(Z[s]).round(1),"fondo",db(Y[s]).round(1))
Y=Y+Z; print("pico",np.abs(Y[:int(40*SR)]).max().round(3)); wavfile.write(sys.argv[2],SR,(np.clip(Y,-.985,.985)*32767).astype(np.int16)); wavfile.write(sys.argv[2].replace(".wav","-fuegos.wav"),SR,(Z*32767).astype(np.int16))
