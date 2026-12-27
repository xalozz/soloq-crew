# py libre.py <args de blender>: solo corre con la gráfica libre y sin partida; si cambia, corta lo suyo, espera y vuelve a empezar
import os,subprocess,sys,time
B=r"D:\ia\blender\blender-5.3.1\blender.exe"; Q=lambda *a:subprocess.run(a,capture_output=True,text=True,errors="replace").stdout
def juego(): return "League of Legends.exe" in Q("tasklist","/FI","IMAGENAME eq League of Legends.exe")
def gpu(): u,m=Q("nvidia-smi","--query-gpu=utilization.gpu,memory.used","--format=csv,noheader,nounits").strip().split(","); return int(u),int(m)
def libre(): u,m=gpu(); return not juego() and m<int(os.environ.get("MAXM","9000")) and u<int(os.environ.get("MAXU","60"))
t0=time.time()
while time.time()-t0<16*3600:
    n=0
    while n<3 and time.time()-t0<16*3600: n=n+1 if libre() else 0; time.sleep(3)
    if n<3: break
    print(time.strftime("%H:%M:%S"),"empiezo",flush=True); p=subprocess.Popen([B,"-b","--factory-startup",*sys.argv[1:]],creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    while p.poll() is None:
        time.sleep(2)
        if juego() or gpu()[1]>int(os.environ.get("MAXK","19000")): p.kill(); p.wait(); print(time.strftime("%H:%M:%S"),"cortado: partida o gráfica ocupada",flush=True); break
    else: sys.exit(p.returncode)
print("sin hueco"); sys.exit(3)
