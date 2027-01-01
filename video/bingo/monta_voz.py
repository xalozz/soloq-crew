"""Une las tomas con sus músicas y escribe bingo/tiempos.js. Se ejecuta desde esta carpeta."""
import json,subprocess,wave,sys
L=lambda f:(lambda w:w.getnframes()/w.getframerate())(wave.open(f+".wav"))
# (toma, hueco antes, variable de escenas)
A=[("1a",.4),("2a",.45)]
T3=[("3m-c",.55,"B3m"),("3d-c",.4,"B3d"),("3x-d",.4,"B3x"),("3f-a",.4,"B3f"),("3p-a",.4,"B3p")]
T5=[("5p-a",.35,"B5p"),("5n-b",.35,"B5n")]; T6=[("6a-b",.6,"B6a"),("6c-c",.45,"B6c"),("6t-b",.45,"B6t"),("6g-e",.45,"B6g")]; T7=[("7-a",.5,"B7")]
# tomas regrabadas el 1 de enero: sus escenas siguen con los segundos de la toma vieja y `remapea` (piezas.js) los traduce palabra a palabra
VIEJA={"3m-c":("3m-b",()),"3d-c":("3d-a",("llegó","a")),"3x-d":("3x-a",("de",)),"6g-e":("6g-a",())}
def rem(f,b):
    if f not in VIEJA: return b
    R=json.load(open("tramos.json",encoding="utf8")); v,sobra=VIEJA[f]; N=[w for w in R[f]]; V=R[v]
    for p in sobra:  # palabras que la toma vieja no tenía: se quita la que no cuadra
        i=next(i for i,w in enumerate(N) if w[2]==p and (i>=len(V) or V[i][2]!=p)); N.pop(i)
    assert len(N)==len(V),(f,len(N),len(V)); M=[]
    for n,o in zip(N,V):
        if not M or (n[0]-M[-1][0]>.45 and o[0]-M[-1][1]>.45): M.append([n[0],o[0]])
    print(f,"máx. ajuste de ritmo",round(max(abs((q[1]-p[1])/(q[0]-p[0])-1) for p,q in zip(M,M[1:])),2))
    return "remapea(%s,%s)"%(b,json.dumps(M).replace(" ",""))
voz=[];mon=[]; t=0
for f,h in A: t+=h; voz.append((f,t)); t+=L(f)
mon.append(("B12",0,t))
for f,h,b in T3: t+=h; voz.append((f,t)); mon.append((rem(f,b),t,t+L(f))); t+=L(f)
t+=.7
# bloque 4: conserva los segundos de la mezcla A (allí 4b empezaba en t4 y el BINGO caía en 101,7)
t2=.4+L("1a")+.45; t4=t2+L("2a")+1.0; mas4=t-t4; voz.append(("4b",t)); t5=t4+L("4b")+.5; voz.append(("5a",t5+mas4)); ini4=t; B=101.7+mas4; rayon=B+3.0; t=B+4.25  # celebración, disco rayado (0,95 s) y un respiro
mon.append(("B4",mas4,t))
# entrada a la plata (python monta.py 3|4): la primera frase va sin música; el funk vuelve en «fk»; de 5p-a se quita su primera frase
V=sys.argv[1] if len(sys.argv)>1 else "3"; q,fk={"3":("q3-a",3.9),"4":("q4-b",3.55)}[V]
voz.append((q,t)); mon.append(("B5q"+V,t,t+L(q))); ini5=t+fk; t+=L(q)+.12; CORTE=2.45
voz.append(("5p-a",t,CORTE)); mon.append(("B5p.slice(1)",t-CORTE,t-CORTE+L("5p-a"))); t+=L("5p-a")-CORTE
for f,h,b in T5[1:]: t+=h; voz.append((f,t)); mon.append((b,t,t+L(f))); t+=L(f)

for f,h,b in T6: t+=h; voz.append((f,t)); mon.append((rem(f,b),t,t+L(f))); t+=L(f)
t+=.5
for f,h,b in T7: t+=h; voz.append((f,t)); mon.append((b,t,t+20.3)); fin=t+20.3; ini7=t+16.72; seco=t+13.4
open("../../../bingo/tiempos.js","w",encoding="utf8").write("// Lo escribe out/voz/bingo-largo/monta.py\nconst MONTAJE=["+",".join("{es:%s,mas:%.3f,fin:%.3f}"%m for m in mon)+"];\n")
print("fin",round(fin,2),"BINGO",round(B,2),[(b,round(x,2)) for b,x,_ in mon])
# música: (archivo, desde qué segundo, inicio, final, volumen LUFS, fundido de entrada, de salida)
# una sola base (el funk, alargado con funk_largo.py) y un único cambio: la épica de la remontada, hasta el BINGO
M=[("funk-largo.wav",0,0,ini4-.1,-24,.05,.8),("../../musica/demacia-rising.wav",94.16-(B-(ini4-.3)),ini4-.3,rayon+.03,'-7dB',.5,.03),
   ("funk-largo.wav",0,ini5,seco,-24,.1,.06),("funk-largo.wav",0,ini7,fin,-22,.02,1.2)]
M+=[('freesound/683322.mp3',0,rayon,rayon+1.0,'-9dB',.005,.05)]  # solo la primera parte del sonido
arg=[];fc=[]
for i,(f,x,*c) in enumerate(voz): arg+=["-i",f+".wav"]; fc.append(f"[{i}]"+(f"atrim={c[0]},asetpts=PTS-STARTPTS,afade=t=in:d=0.02," if c else "")+f"adelay={int(x*1000)}[v{i}]")
n=len(voz); fc.append("".join(f"[v{i}]" for i in range(n))+f"amix={n}:normalize=0,apad,atrim=0:{fin},loudnorm=I=-16:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo[v]")
sube=f",volume='1+1.2*clip((t-{B-ini4+.3+.3})/.8,0,1)':eval=frame"  # tras el golpe la música baja mucho: se compensa
for j,(f,d,a,z,l,e,s) in enumerate(M):
    D=z-a; arg+=["-i",f]
    fc.append(f"[{n+j}]atrim={d}:{d+D},asetpts=PTS-STARTPTS,{'volume='+l if isinstance(l,str) else f'loudnorm=I={l}'},aresample=48000,aformat=channel_layouts=stereo{sube if 'demacia' in f else ''},afade=t=in:d={e},afade=t=out:st={D-s}:d={s},adelay={int(a*1000)}:all=1[m{j}]")
fc.append("".join(f"[m{j}]" for j in range(len(M)))+f"amix={len(M)}:normalize=0,apad,atrim=0:{fin}[m];[v][m]amix=2:normalize=0,alimiter=limit=0.89:level=0[o]")
subprocess.run(["ffmpeg","-y","-loglevel","error",*arg,"-filter_complex",";".join(fc),"-map","[o]","-t",str(fin),"-b:a","192k",f"bingo-entero-{V}.mp3"],check=True)
