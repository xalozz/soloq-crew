import subprocess,sys,wave
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=8,local_files_only=True)
L=lambda f:(lambda w:w.getnframes()/w.getframerate())(wave.open(f))
for v,(a,b,c,e) in {"A":("1a","2a","4b","5a"),"B":("1b","2b","4b","5b")}.items():
    s,_=m.transcribe(e+".wav",language="es",word_timestamps=True); W=[w for x in s for w in x.words]
    bingo=W[-1].start
    t2=.4+L(a+".wav")+.45; t4=t2+L(b+".wav")+1.0; t5=t4+L(c+".wav")+.5; B=t5+bingo; fin=B+7
    md=94.16-(B-(t4-.3))
    print(v,W[-1].word,"bingo en",round(B,2),"fin",round(fin,1),"demacia desde",round(md,2))
    d=lambda t:f"adelay={int(t*1000)}"
    fc=(f"[0]{d(.4)}[a];[1]{d(t2)}[b];[2]{d(t4)}[c];[3]{d(t5)}[e];[a][b][c][e]amix=4:normalize=0,apad,atrim=0:{fin},loudnorm=I=-16:TP=-1.5,aresample=48000[v];"
        f"[4]atrim=0:{t4+.3},asetpts=PTS-STARTPTS,afade=t=out:st={t4-.5}:d=0.8,loudnorm=I=-24,aresample=48000,aformat=channel_layouts=stereo[f];"
        f"[5]atrim={md}:{md+fin-t4+.3},asetpts=PTS-STARTPTS,loudnorm=I=-23,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.5,afade=t=out:st={fin-t4-2.2}:d=2.4,{d(t4-.3)}:all=1[g];"
        f"[f][g]amix=2:normalize=0[m];[v]aformat=channel_layouts=stereo[vs];[vs][m]amix=2:normalize=0:duration=first,alimiter=limit=0.89:level=0[o]")
    subprocess.run(["ffmpeg","-y","-loglevel","error",*sum([["-i",x+".wav"] for x in(a,b,c,e)],[]),"-i","../musica-funk.mp3","-i","../../musica/demacia-rising.wav","-filter_complex",fc,"-map","[o]","-b:a","192k",f"bingo-voz-{v}.mp3"],check=True)
