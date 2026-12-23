"""Saca los planos cediendo la gráfica: py espera.py <carpeta> "<planos>" <opciones de saca.py>
Empieza cuando lleva CALMA minutos libre. Si a mitad entra otro trabajo (cola de ComfyUI, entrenamiento o un juego), para Blender
y sigue por el mismo fotograma cuando vuelva a quedar libre. Solo cierra el Blender que abre él."""
import json, subprocess, sys, time, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent; SALE = AQUI.parents[1] / "out/blender"; BL = "D:/ia/blender/blender-5.3.1/blender.exe"; CALMA = 4
OCULTO = subprocess.CREATE_NO_WINDOW; carpeta, planos, resto = sys.argv[1], sys.argv[2].split(), sys.argv[3:]


def di(*x): print(time.strftime("%H:%M:%S"), *x, flush=True)


def orden(*x): return subprocess.run(x, capture_output=True, text=True, errors="replace", creationflags=OCULTO).stdout


def cola():
    try: return json.load(urllib.request.urlopen("http://127.0.0.1:8188/prompt", timeout=3))["exec_info"]["queue_remaining"]
    except Exception: return 0


def programa():
    """Entrenamiento o juego en marcha (solo mira la lista de procesos)."""
    for l in orden("powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_Process | % { $_.Name + ' ' + $_.CommandLine }").splitlines():
        if l.startswith(("League of Legends.exe", "EscapeFromTarkov.exe")): return l.split(".exe")[0]
        if l.startswith("python") and "ai-toolkit" in l and "run.py" in l: return "el entrenamiento"


def espera(veces):
    n = 0
    while n < veces:
        u = 0
        for _ in range(5): time.sleep(2); x = orden("nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits").strip(); u += int(x) if x.isdigit() else 100
        n = 0 if u / 5 >= 25 or cola() or (n % 6 == 5 and programa()) else n + 1


seguido = False  # entre dos planos seguidos basta una comprobación corta
for p in planos:
    while True:
        di(p, "espera a que la gráfica quede libre"); espera(2 if seguido else CALMA * 6); di(p, "empieza"); motivo, i = None, 0
        with open(SALE / f"{carpeta}-{p}.log", "a") as log:
            b = subprocess.Popen([BL, "-b", "--factory-startup", "--python-exit-code", "1", "-P", "saca.py", "--", p, "video", "--dir", carpeta, *resto], cwd=AQUI, stdout=log, stderr=log, creationflags=OCULTO | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            while b.poll() is None and not motivo: time.sleep(5); i += 1; motivo = "ComfyUI" if cola() else programa() if i % 6 == 0 else None
            if motivo and b.poll() is None: b.terminate(); b.wait()
            else: motivo = None
        seguido = not motivo; hechos = sorted((SALE / carpeta).glob(f"{p}-*.png"))
        if not motivo: di(p, "termina" if b.returncode == 0 else f"FALLA ({b.returncode})", len(hechos), "fotogramas"); break
        if hechos: hechos.pop().unlink()  # el último puede haberse quedado a medio escribir
        di(p, "en pausa por", motivo, "con", len(hechos), "fotogramas")
di("todo hecho")
