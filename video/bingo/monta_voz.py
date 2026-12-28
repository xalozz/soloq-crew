"""Une las tomas con sus músicas y escribe bingo/tiempos.js. Se ejecuta desde esta carpeta."""
import json,subprocess,wave,sys
L=lambda f:(lambda w:w.getnframes()/w.getframerate())(wave.open(f+".wav"))
# (toma, hueco antes, variable de escenas)
A=[("1a",.4),("2a",.45)]
T3=[("3m-b",.55,"B3m"),("3d-a",.4,"B3d"),("3x-a",.4,"B3x"),("3f-a",.4,"B3f"),("3p-a",.4,"B3p")]
T5=[("5p-a",.35,"B5p"),("5n-b",.35,"B5n")]; T6=[("6a-b",.6,"B6a"),("6c-b",.45,"B6c"),("6t-b",.45,"B6t"),("6g-a",.45,"B6g")]; T7=[("7-a",.5,"B7")]
voz=[];mon=[]; t=0
for f,h in A: t+=h; voz.append((f,t)); t+=L(f)
mon.append(("B12",0,t))
for f,h,b in T3: t+=h; voz.append((f,t)); mon.append((b,t,t+L(f))); t+=L(f)
ini3=mon[1][1]; t+=.7
# bloque 4: conserva los segundos de la mezcla A (allí 4b empezaba en t4 y el BINGO caía en 101,7)
t2=.4+L("1a")+.45; t4=t2+L("2a")+1.0; mas4=t-t4; voz.append(("4b",t)); t5=t4+L("4b")+.5; voz.append(("5a",t5+mas4)); ini4=t; B=101.7+mas4; t=B+7
mon.append(("B4",mas4,t)); ini5=t-.3
for f,h,b in T5: t+=h; voz.append((f,t)); mon.append((b,t,t+L(f))); t+=L(f)
fin5=t; ini6=t+.15
for f,h,b in T6: t+=h; voz.append((f,t)); mon.append((b,t,t+L(f))); t+=L(f)
t+=.5; fin6=t
for f,h,b in T7: t+=h; voz.append((f,t)); mon.append((b,t,t+20.3)); fin=t+20.3; ini7=t+16.72; seco=t+13.4
open("../../../bingo/tiempos.js","w",encoding="utf8").write("// Lo escribe out/voz/bingo-largo/monta.py\nconst MONTAJE=["+",".join("{es:%s,mas:%.3f,fin:%.3f}"%m for m in mon)+"];\n")
print("fin",round(fin,2),"BINGO",round(B,2),[(b,round(x,2)) for b,x,_ in mon])
# música: (archivo, desde qué segundo, inicio, final, volumen LUFS, fundido de entrada, de salida)
M=[("../musica-funk.mp3",0,0,ini3-.15,-24,.05,.7),("mus-demas.mp3",0,ini3-.3,ini4-.1,-24,.15,.8),("../../musica/demacia-rising.wav",94.16-(B-(ini4-.3)),ini4-.3,B+7.2,-23,.5,2.2),
   ("../musica-funk.mp3",0,ini5,fin5+.35,-24,.1,.5),("mus-gala.mp3",0,ini6,fin6+.2,-24,.05,.6),("mus-podio.mp3",0,fin6,seco,-22,.05,.06),("../musica-funk.mp3",0,ini7,fin,-22,.02,1.2)]
arg=[];fc=[]
for i,(f,x) in enumerate(voz): arg+=["-i",f+".wav"]; fc.append(f"[{i}]adelay={int(x*1000)}[v{i}]")
n=len(voz); fc.append("".join(f"[v{i}]" for i in range(n))+f"amix={n}:normalize=0,apad,atrim=0:{fin},loudnorm=I=-16:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo[v]")
for j,(f,d,a,z,l,e,s) in enumerate(M):
    D=z-a; arg+=["-stream_loop","-1","-i",f] if "funk" in f or "demas" in f or "gala" in f else ["-i",f]
    fc.append(f"[{n+j}]atrim={d}:{d+D},asetpts=PTS-STARTPTS,loudnorm=I={l},aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d={e},afade=t=out:st={D-s}:d={s},adelay={int(a*1000)}:all=1[m{j}]")
fc.append("".join(f"[m{j}]" for j in range(len(M)))+f"amix={len(M)}:normalize=0,apad,atrim=0:{fin}[m];[v][m]amix=2:normalize=0,alimiter=limit=0.89:level=0[o]")
subprocess.run(["ffmpeg","-y","-loglevel","error",*arg,"-filter_complex",";".join(fc),"-map","[o]","-t",str(fin),"-b:a","192k","bingo-entero.mp3"],check=True)
