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
| 3 Los demás | ~65 s | falta (★) | funk actual |
| 4 La remontada, BINGO | ~70 s | grabada (4b + 5a) | Demacia Rising, el BINGO en su golpe de 94,16 s |
| 5 La plata | ~35 s | falta (★) | vuelve el funk |
| 6 La gala | ~45 s | falta (★) | funk actual |
| 7 Podio y despedida | ~15 s | falta (★) | funk actual, corte en seco con las facturas y vuelve |

**Una sola música de base y un único cambio, a la épica del bloque 4** (lo pidió el 30 de diciembre: tantos cambios de música no le
convencían; no volver a meter las otras tres). El funk (`out/voz/musica-funk.mp3`) dura 45 s: `funk_largo.py` lo alarga repitiendo
20 compases exactos. Demacia: `out/musica/demacia-rising.wav`.

**BINGO cortado con disco rayado** (v4, 30 de diciembre; la v3 con vítores, tirones y un rayado de IA le pareció «cringe», alto y rápido):
3 s de celebración con la épica subida tras el golpe, la imagen se congela en gris (`rayado` en `piezas.js`), medio segundo de
silencio y entra la plata: opción 3 («que hay uno que no está aplaudiendo», `B5q3`, `python monta.py 3`), con el funk desde «Se había pasado…». Sonido: Freesound 683322 de florianreichelt (CC0), solo la primera parte (0,95 s), por debajo de la voz.

**Cada jugador es su icono de perfil del LoL** (antes, bola con iniciales) con aro de su color: `out/iconos/<n>.png`, fuera del repo, de
ddragon con el `profileIconId` de `data.json`. Volver a mirarlos antes del vídeo final por si alguno lo cambia.

## Estado (28 de diciembre, 18:00)
Sigue en la sesión «Vídeo de bingo pendiente» (Álvaro está fuera hasta el 31 y la ve desde el móvil). Borrador completo de 4:46 enviado
(`out/bingo-largo-borrador.mp4`, y `-movil` de 27 MB), pendiente de su opinión. Voces de todos los bloques grabadas.

Falta: 1) sus correcciones; 2) el 31 por la noche, `data.json` nuevo, comparar las cifras ★ y repetir solo las tomas que cambien
(seguro la del premio gordo, `6g`: partidas de Nacho, 137 el día 28; en imagen, `window.PARTIDAS_NACHO` en `b6.js`);
3) generar en 1080p y publicar el 1 de enero.

Tras cambiar una toma: `tramos.py <toma>.wav` da los segundos nuevos; ajustar los de su escena, `python monta.py` (en
`out/voz/bingo-largo`, copia en `monta_voz.py`) rehace el audio y `tiempos.js`, y `FPS=60 PARTES=14 node render.cjs info video`.

## Versión final (1 de enero de 2027)
Bingo cerrado sin cambios de casillas desde el 31 a las 13:04. Regrabadas 3m, 3d, 3x, 6c y 6g con las cifras finales (`monta.py 3`).
`out/bingo-largo-final.mp4` (1080p60, 4:52) y `out/bingo-largo-final-movil.mp4`. Falta el sí de Álvaro para publicarlo.
Las escenas de las tomas regrabadas conservan los segundos de la toma vieja: `remapea` (`piezas.js`) los traduce.

## Cómo funciona
- `piezas.js` (piezas comunes) y `b12.js`, `b3.js`… `b7.js`: una función por escena, con los segundos de su propia toma; `info.html` las une según `tiempos.js`. `node render.cjs info fotos 1.2 5` saca fotogramas
  y `FPS=60 node render.cjs info video` deja `out/info-mudo.mp4` (44 s se generan en un minuto; no usa la gráfica).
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
