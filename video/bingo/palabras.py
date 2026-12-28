import sys,json
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=8,local_files_only=True)
s,_=m.transcribe(sys.argv[1],language="es",word_timestamps=True)
W=[[round(w.start,2),round(w.end,2),w.word.strip()] for x in s for w in x.words]
json.dump(W,open(sys.argv[2],"w",encoding="utf8"),ensure_ascii=False)
print(" ".join(f"{a}|{t}" for a,b,t in W))
