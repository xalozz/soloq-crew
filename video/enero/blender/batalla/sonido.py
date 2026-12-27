# sonido de la batalla sobre la mezcla v13 (la cancion no se toca). py -3.14 batalla.py -> v12/v14.wav y batalla-fx.wav
import numpy as np,wave,glob; from scipy.signal import resample_poly,butter,sosfiltfilt
import sys; sys.path.insert(0,"../lol_bat"); from bat import C3
SR=48000
def lee(f):
    q=wave.open(f); y=np.frombuffer(q.readframes(-1),np.int16).reshape(-1,q.getnchannels()).astype(float)/32768; y=y[:,:2] if y.shape[1]>1 else np.repeat(y,2,1); return y if q.getframerate()==SR else resample_poly(y,SR,q.getframerate(),axis=0)
def uno(p): g=sorted(glob.glob(p)); assert g,p; return lee(g[0])
def env(y,ms=8): n=int(SR*ms/1000); return np.sqrt(np.convolve((y**2).mean(1),np.ones(n)/n,"same"))
def ataque(y): e=env(y); return int(np.argmax(e>.5*e[:int(1.2*SR)].max())) # donde arranca el golpe
def filtra(y,a=None,b=None): 
    if a: y=sosfiltfilt(butter(2,a,"hp",fs=SR,output="sos"),y,axis=0)
    if b: y=sosfiltfilt(butter(2,b,"lp",fs=SR,output="sos"),y,axis=0)
    return y
M=lee("v12/v13.wav"); Z=np.zeros_like(M); ref=np.sqrt((M[int(104*SR):int(111*SR)]**2).mean()); print("musica rms",ref.round(3),"dur",len(M)/SR)
def pon(y,t,niv,en=None,dur=None,sal=.12,pan=0,alinea=True):
    """el arranque de y cae en t; niv: rms de sus 120 ms mas fuertes respecto a la musica"""
    d=ataque(y) if alinea else 0
    if dur: y=y[:d+int(dur*SR)]
    y=y.copy(); n=min(int(sal*SR),len(y)); y[-n:]*=np.linspace(1,0,n)[:,None]**1.5
    if en: k=min(int(en*SR),len(y)); y[:k]*=np.linspace(0,1,k)[:,None]**2
    y*=niv*ref/env(y,120).max(); y=y*np.array([1-max(0,pan),1+min(0,pan)]); i=int(t*SR)-d; j=max(0,-i); y=y[j:]; i=max(0,i); y=y[:len(Z)-i]; Z[i:i+len(y)]+=y
B=lambda n:uno(f"baron/{n}*.wav"); G=lambda n:uno(f"golpes/{n}*.wav"); r=np.random.default_rng(4)
# el hielo: retumba y se raja, cada vez mas
pon(filtra(B("spawn_void"),None,220),101.35,.55,en=2.2,dur=2.9,sal=.3,alinea=False)
H=lambda n:uno(f"hielo/{n}*.wav"); VAR=(sys.argv[1:] or ["A2"])[0]
if VAR[0]=="A": # la grieta corre: la definitiva de Braum, dos veces, la segunda mas fuerte
    pon(H("Braum-_RWrapper_buffactivate"),102.24,.62,dur=1.3,sal=.5,pan=-.3); pon(H("Braum-_RMissile_OnMissileLaunch"),103.24,.85,dur=1.05,sal=.3,pan=.2)
if VAR=="B": # contenido: dos chasquidos secos y hondos, y silencio hasta que revienta
    pon(filtra(H("Lissandra-_E_OnCast"),None,2600),102.24,.55,dur=.8,sal=.5,pan=-.3); pon(filtra(H("Braum-_RMissile_OnHit"),None,3200),103.24,.75,dur=.9,sal=.6,pan=.2); pon(H("Braum-_RMissile_OnHit"),104.22,.95,dur=1.4,sal=.7)
if VAR=="C": # va creciendo sin parar hasta que estalla
    pon(H("Lissandra-_WShards"),102.24,.45,dur=1.1,sal=.5,pan=-.3); y_=H("Sejuani-_R_ramp"); pon(y_[:int(1.39*SR)],104.20-1.39,.80,en=.5,sal=.03,alinea=False); pon(H("Anivia-_Crystallize"),103.24,.45,dur=.9,sal=.4,pan=.3); pon(H("Lissandra-_RExpand"),104.20,.85,dur=1.5,sal=.7); pon(H("Sejuani-_R_hit_close"),104.22,.6,dur=1.2,sal=.6)
# sale del agua y ruge
R_=VAR[1:]
if R_=="1": # solo el Baron: su sonido de aparicion y un golpe grave
    pon(B("spawn_out_cast_vox_reverb"),104.26,1.15,dur=2.0,sal=.6); pon(filtra(B("NewSpellLivingArtillery_hit"),None,140),104.24,.9,dur=1.3,sal=.7)
if R_=="2": # hielo que estalla, seco, con esquirlas; el Baron por debajo
    pon(H("Braum-_RMissile_OnHit"),104.22,1.15,dur=1.4,sal=.7); pon(H("Anivia-_FlashFrostSpell_explode"),104.24,.6,dur=1.3,sal=.7,pan=.25); pon(H("Lissandra-_WShards"),104.42,.35,dur=1.2,sal=.7,pan=-.4); pon(B("spawn_out_cast_vox_reverb"),104.45,.5,dur=1.8,sal=.6)
if R_=="3": # masa de agua que sube: el tiburon de Fizz y las manos del Baron en el borde
    pon(G("Fizz-Skin14_MarinerDoomBomb"),104.22,1.0,dur=1.6,sal=.7); pon(filtra(B("BaronTail_buffactivate"),None,420),104.24,.85,dur=1.2,sal=.6); pon(B("spawn_hands"),104.55,.5,dur=1.2,sal=.5); pon(filtra(B("spawn_out_cast_vox_reverb"),None,1800),104.40,.5,dur=1.8,sal=.6)
pon(B("BaronDeathBreath_cast_vosfx-420"),105.24,1.25,dur=1.5,sal=.45); pon(filtra(B("BaronDeathBreath_missilelaunch"),None,300),105.2,.6,dur=1.3,sal=.5)
for i in range(6): pon(filtra(B("BaronBackSideStun_missilecast-677"),None,190),106.24+i*.163,.42+.05*i,dur=.16,sal=.08,pan=(-1)**i*.35) # la carrera
# los ocho golpes, con el sonido de cada uno
im=lambda i:C3[2+i]+.13
GO=[("Alistar-_Headbutt_hit",1.),("Jinx-Skin60_R_hit",1.),("Thresh-Skin17_Q_hit",1.05),("Fizz-Skin14_TrickSlam_hit_ground_lrg",.95),("Heimerdinger-",1.),("Malzahar-Skin07_MalZaharCritAttack_OnHit",1.05),("Diana-_R_hit",1.05),("Chogath-Skin32_Feast_OnHit",1.1)]
import os; MODO=os.environ.get("GOLPES","1"); im=lambda i:C3[2+i]-.004 # la imagen va 4 fotogramas antes: el impacto cae en el golpe de la cancion
BOOM=filtra(G("Alistar-_Pulverize"),None,420); SECO=filtra(G("Alistar-_Headbutt_hit"),120,3500)
for i,(n,v) in enumerate(GO if MODO!="0" else []):
    p=.3*(1 if i%2 else -1); k=i/7
    if MODO=="1": # el mismo golpazo para todos, cada vez mas fuerte, y solo una pizca del sonido de cada uno
        pon(BOOM,im(i),1.15+.35*k,dur=.30,sal=.14); pon(SECO,im(i),.75+.25*k,dur=.20,sal=.10,pan=p*.5); pon(filtra(G(n),700),im(i),.40,dur=.22,sal=.12,pan=p)
    elif MODO=="3": # sonidos clasicos: cuatro iconicos con su lanzamiento justo antes; el resto, golpe seco
        K=lambda n:uno(f"clasicos/{n}.wav")
        ICO={1:("Jinx-R_missilelaunch","Jinx-R_hit",1.45),2:("Thresh-Q_missilelaunch","Thresh-Q_hit",1.45),5:(None,"Malzahar-R_OnBuffActivate",1.35),7:("Chogath-Feast_OnCast","Chogath-Feast_OnHit",1.6)}
        if i in ICO:
            la,go,v=ICO[i]
            if la: pon(K(la),im(i)-.20,.85,dur=.24,sal=.06,pan=p)
            pon(K(go),im(i),v,dur=.55 if i==7 else .38,sal=.16,pan=p*.5); pon(BOOM,im(i),.6,dur=.25,sal=.12)
        else: pon(BOOM,im(i),1.05+.3*k,dur=.28,sal=.13); pon(SECO,im(i),.75+.2*k,dur=.18,sal=.09,pan=p*.5)
    else: # solo el sonido propio de cada uno, corto y sin pisarse
        pon(G(n),im(i),(1.25+.2*k)*v,dur=.29,sal=.11,pan=p); pon(BOOM,im(i),.5,dur=.22,sal=.12)
# se alza, ruge y se les echa encima; corte en seco
pon(B("spawn_suck"),109.86,.5,dur=.5,sal=.2); pon(B("BaronDeathBreath_cast_vosfx-102"),110.14,1.35,dur=.62,sal=.2); pon(B("BaronTail_cast-105"),110.64,.9,dur=.7,sal=.05); pon(B("BaronDeathBreath_cast_vosfx-420"),110.62,1.55,dur=.8,sal=.05)
c=int(111.09*SR); n=int(.02*SR); Z[c-n:c]*=np.linspace(1,0,n)[:,None]; Z[c:]=0
Y=M+Z*.75; e=np.abs(Y).max(1); w=int(.004*SR); from scipy.ndimage import maximum_filter1d,uniform_filter1d
g=np.minimum(1,.97/np.maximum(uniform_filter1d(maximum_filter1d(e,2*w+1),w),1e-9)); g=uniform_filter1d(maximum_filter1d(-g,w)*-1,w); Y*=g[:,None]; print("pico",np.abs(Y).max().round(3),"reduccion maxima dB",(20*np.log10(g.min())).round(1))
for a,b in((101,104),(104,107),(107,110),(110,111.1)): s=slice(int(a*SR),int(b*SR)); print(a,b,"musica",np.sqrt((M[s]**2).mean()).round(3),"efectos",np.sqrt(((Z[s]*.75)**2).mean()).round(3))
def guarda(f,y): q=wave.open(f,"wb"); q.setnchannels(2); q.setsampwidth(2); q.setframerate(SR); q.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); q.close()
guarda(f"v12/v14g{MODO}.wav",np.clip(Y,-.985,.985)); guarda(f"batalla-fxg{MODO}.wav",Z*.75)
