"""Alarga musica-funk.mp3 (45 s, 112 pulsos/min) repitiendo 20 compases exactos con un fundido corto en cada unión."""
import subprocess,wave,numpy as np
sr=48000
x=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i","../musica-funk.mp3","-f","s16le","-ac","2","-ar",str(sr),"-"],capture_output=True,check=True).stdout,'<i2').reshape(-1,2)/32768
bar=4*60/112; N=int(round(20*bar*sr)); f=int(.012*sr)
m=x.mean(1)
# desfase fino: el que mejor encaja los golpes del principio con los de 20 compases después
env=lambda s:np.maximum(np.diff(np.sqrt(np.convolve(s**2,np.ones(240)/240,'same')[::48])),0)
a=env(m[int(.05*sr):int(1.9*sr)]); best=max(range(-40,41),key=lambda d:np.dot(a,env(m[int(.05*sr)+N+d*48:int(1.9*sr)+N+d*48])[:len(a)]))
print("desfase ms",best); N+=best*48
at=np.argmax(env(m[:int(.6*sr)]))/1000; print("primer golpe",at)
i=max(f,int((at-.02)*sr)); k=np.linspace(0,1,f)[:,None]   # se une justo antes del golpe
out=[x[:i+N-f]]; 
for _ in range(3): out+=[x[i+N-f:i+N]*(1-k)+x[i-f:i]*k, x[i:i+N-f]]
y=np.concatenate(out); w=wave.open("funk-largo.wav","wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); print(len(y)/sr)
