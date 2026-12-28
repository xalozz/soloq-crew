# Vídeo largo del bingo: traspaso (28 de diciembre de 2026)

Sale el **1 de enero de 2027**. Unos 4:30. Guion en `guion-largo.md`: **aprobado, no se reescribe** (se planteó repartir más
el protagonismo y Álvaro decidió dejarlo como estaba). xfortixx no sale. Teyeno solo se menciona.

## Decidido por Álvaro
- **Imagen: infografía animada 2D** (motion graphics): plano, dinámico, todo lo que dice el narrador se ve en ese instante y
  los elementos entran y salen sin parar. **Nada de 3D, ni personajes, ni ilustraciones de campeones.** La prueba de 44 s
  (`out/bingo-info-prueba.mp4`) «me flipa»: ese es el estilo.
- **Voz: versión A** (tomas 1a, 2a, 4b, 5a). Rodrigo, `Ol36Ik3IUXEnXKMyM7Sr`, `eleven_v4`.
- Cada jugador es una bola de bingo de su color (constante `J` de `info.html`), la misma en todo el vídeo.

## Estructura y música
| Bloque | Dura | Voz | Música |
|---|---|---|---|
| 1 Arranque | 14 s | grabada | funk actual |
| 2 La escapada | 26 s | grabada | funk actual |
| 3 Los demás | ~65 s | falta (★) | tema nuevo del mismo estilo |
| 4 La remontada, BINGO | ~70 s | grabada (4b + 5a) | Demacia Rising, el BINGO en su golpe de 94,16 s |
| 5 La plata | ~35 s | falta (★) | vuelve el funk |
| 6 La gala | ~45 s | falta (★) | nueva: gala de premios, pomposa y en broma |
| 7 Podio y despedida | ~15 s | falta (★) | nueva: fanfarria corta, corte en seco con las facturas |

El funk (`out/voz/musica-funk.mp3`) solo dura 45 s; por eso hacen falta tres músicas nuevas (ElevenLabs, a mitad de
precio hasta el 31 de diciembre). Mirar antes el coste y pasárselas para que las oiga. Demacia: `out/musica/demacia-rising.wav`.

## Qué falta
1. Las tres músicas nuevas.
2. Imagen de la remontada (ya hay voz) y, con tiempos provisionales, la de los bloques 3, 5, 6 y 7.
3. El 31 por la noche: datos finales, revisar las frases ★, grabar 3, 5, 6 y 7 (dos tomas), ajustar tiempos.
4. Mezcla final, repaso entero y publicar el día 1.

## Cómo funciona
- `info.html`: una función por escena (`ES`), con los segundos de la voz A. `node render.cjs info fotos 1.2 5` saca fotogramas
  y `FPS=60 node render.cjs info video` deja `out/info-mudo.mp4` (44 s se generan en un minuto; no usa la gráfica).
- **Ojo:** los segundos son los de la mezcla A, que salta del bloque 2 al 4. Al meter el bloque 3 se desplaza todo lo de
  después: dar a cada bloque su propio inicio en vez de segundos absolutos.
- `out/voz/bingo-largo/palabras-A.json`: segundo de cada palabra. Se saca con `palabras.py <audio> <salida.json>`
  (Python de `jarvis/.venv`, en CPU).
- `cartones.json`: cartones reales con la hora de cada casilla; se rehace con `cartones.py <data.json> cartones.json`
  desde `https://soloq.xalozz.es/data/data.json`.
- `hoja.sh <nombre> t1 t2…` (desde `video/`): hoja de fotogramas en `out/tmp/info/`. `mezcla_voz.py`: mezcla de voz y música.
- Voz nueva: `model_parameters {"language_code":"es","voice_settings":{"stability":0.3}}`, flujo `GQFY8PnwXFCE7rHX0BNX`. Se quitan
  silencios (0,2 s) y se acelera con `atempo=1.07` (1.1 en el duelo): unas 210 palabras por minuto. Más lento le pareció
  «super lenta y aburrida». Voz a -16 LUFS, música a -23/-24. Nombres: `PRONUNCIACION.md`.

## Normas
- Repasar con ojo crítico y corregir antes de enseñar. Lenguaje llano, en pasado, sin explicar los chistes.
- El ganador, sin más protagonismo que los demás. Sin efectos de sonido hechos por código.
- Comprobar cada cifra con los datos de la web. Archivos para el móvil: menos de 30 MB.
- Si dice «para», parar todo. No tocar sus procesos (OpenCode, ComfyUI, `juju_lora`) ni mirarlos.
