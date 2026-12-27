# «La cuesta de enero» · guion completo del tráiler (2:12)

Voz: Arconte (Eleven v4). Los tiempos son los de la pista instrumental (youtu.be/7zciCXEcXog). «Season» se escribe «sison» para la voz, sin pasarse:
en la toma 2 sonó «sisón» y no vale. «Hierro cuatro» va susurrado (`[whispers]`), como en la primera prueba.

| Tiempo | Música | Qué se ve | Voz de Arconte | Rótulos |
|---|---|---|---|---|
| 0:00 | Casi nada | Negro; vuelo rasante entre montañas nevadas de noche, con el pueblo y el lago helado al fondo | «Hay un momento... al final de cada año... en el que todo se para.» | SoloQ Crew |
| 0:12,1 | Nota | Grúa que baja sobre el pueblo: las ventanas y el árbol se encienden, cohetes detrás | «Unas luces se encienden...» | |
| 0:17,3 | Nota | La cámara retrocede ante ocho fuegos y ocho losas de hielo; se apagan uno a uno, de izquierda a derecha | «...y otras... se apagan.» | |
| 0:24,0 | Nota | Travelling pegado a las losas: dentro de cada una, el emblema de cada jugador | «Ocho nombres. Una season.» | |
| 0:28,1 | Nota | La cámara retrocede y sube: las ocho juntas bajo la montaña | «Seis mil seiscientas sesenta y una partidas.» | 6.661 partidas |
| 0:33,5 | Sube la tensión | Empuje hacia la losa de Nacho, que se resquebraja desde dentro y estalla en blanco | «Y lo dimos... todo.» | |
| **0:40,6** | **Golpe**; luego grave y contenida, cargando 16 s | Nacho: de la losa rota sale un hilo de luz, su curva de LP real, que sube por la montaña cada vez más deprisa | «Algunos... tocaron el cielo.» (0:53) | ArNOOBal |
| **0:57,1** | **Primera cima** | Atraviesa las nubes: el emblema de Diamante | «Y se cayeron de él.» (0:59) | Diamante |
| 1:01,1 | Coge aire | La curva se vuelve roja y cae en picado | | |
| **1:05,1** | **Golpe** | Se estrella en el hielo | | Platino II |
| 1:09,1 | Sube 4 s | Cho'Gath a oscuras, muy de cerca: los dientes, el ojo | | |
| **1:13,1** | **Segunda cima** | Se abre el plano y cae el emblema | | Teyeno tuniña · Master. 785 LP. Qué asco da |
| 1:17,1 | Golpe en 1:19 | Heimerdinger; en el golpe, Platino | | FesAo 11 · Platino, por fin. 488 partidas ha tardado |
| 1:21-1:31 | Un golpe cada 2 s | Los demás, uno por golpe | | xPATQ: A 46 LP de Diamante. A llorar a casa · xALOzZ: El «pro» que no llega ni a Diamante · El Desgracias: 1.316 partidas y sin Esmeralda · xPeris: 1.045 partidas para bajar a Platino · Morgan: 1.008 partidas y solo sabe jugar Fizz |
| 1:31,1 | Subida | Ocho caras en dos segundos | | |
| **1:33,1** | **Tercera cima** | Los ocho juntos | | |
| 1:37,1 | Se vacía | Se apagan los cinco que no llegaron a su meta | «Otros... lo intentaron.» | |
| 1:41,2 | Cuatro golpes, uno por segundo | Letreros de hielo | | 3.251 victorias · 3.232 derrotas · Balance · +19 |
| 1:45,2 | Carrera final | Cortes de 1 s, medio, un cuarto y un octavo | | Nuevos objetivos · Nuevas metas · Nuevos retos |
| **1:51,2** | **Último golpe y se corta** | Los emblemas estallan a cámara lenta | | |
| **1:54,9** | **Último golpe** | Título en hielo | | La cuesta de enero · El despertar del nuevo año |
| 1:59 | Se apaga | Los ocho, pequeños, en Hierro IV al pie de una cuesta enorme | «Un nuevo año... despierta.» | |
| 2:04 | Se apaga | Echan a andar cuesta arriba | (susurrando) «Hierro cuatro... para todos.» | |
| 2:08 | Silencio | Nieve | | 7 de enero |

En total habla unos 25 segundos de los 132. El resto es música e imagen.

Datos a 21 de diciembre: 6.483 partidas = 3.251 victorias + 3.232 derrotas de las ocho cuentas principales. El Master 785 de Teyeno es su pico
según OP.GG (visto el 22 de diciembre); en nuestra web no consta.

## Versión 15 (28 de diciembre de 2026, madrugada): la del lanzamiento
- `out/enero-v15.mp4`: v14 + total de partidas a 28 dic 00:08 (**6.661**, contador y voz) + fuegos artificiales del pueblo.
- Voz: el mismo texto y ajustes del 22 dic (Eleven v4, `language_code: es`) generado entero con la cifra nueva; vale la toma 3 (`out/voz/p3.mp3`).
  `sonido_v15.py <toma> <salida.wav> <nivel de los fuegos>` quita la frase vieja de la mezcla y pone la nueva.
- Fuegos: sonidos del Corki pirotécnico, cada uno en el instante en que se abre su palmera (`cohetes` de `pueblo.py`): solo el estallido, sordo y lejano, a nivel .8 (el chisporroteo no le gustó).

## Versión 14 (28 de diciembre de 2026)
- `out/enero-v14.mp4` (1080p): pueblo nuevo y batalla contra el Barón (1:41-1:51) en lugar de las cifras. Sonido: `GOLPES=0 sonido.py A2` (los ocho
  golpes van sin efectos: los tambores de la canción los tapaban; hielo, rugido, carrera y embestida sí suenan).
- Los golpes van 4 fotogramas antes que en Blender (3216-3298 se guardan como 3212-3294) para que el impacto caiga en el golpe de la canción.
- `batalla.py`/`embestida.py` ya quitan el reflejo de la luna y los copos pegados a la cámara, pero en la v14 solo se rehicieron los ojos: Álvaro
  prefirió no rehacer el resto.
- **El día del lanzamiento:** total de partidas (rótulo del contador y frase «Seis mil cuatrocientas ochenta y tres partidas», regenerada con la misma voz)
  y partidas de El Desgracias, xPeris y Morgan. Los rangos y LP de los rótulos son los **máximos de la temporada**, no los actuales.

## Por dónde seguimos (22 de diciembre de 2026, tarde)
- **Versión 5** (`out/enero-v5*.mp4`): las ocho losas más separadas y una regla en `mundo.js` que desvanece cualquier nombre antes de que lo corte el cuadro o lo tape otra losa.
- **Versión 4** (`out/enero-v4*.mp4`): más pausa tras «todo se para», «season» con la «o» entera (empalme en `season.py`), Nacho cae hasta Platino II (su suelo real,
  15 dic), mofa para todos, las ocho losas se ven con nombre, y la explosión final en 1:51,2, con el último golpe de la orquesta (antes, 0,6 s tarde).
- ElevenLabs rechazaba generaciones nuevas esa tarde («Query rejected»). Los originales de la voz están en `out/voz/`.
- **Versión 3**: `video/out/enero-v3.mp4` y `enero-v3-whatsapp.mp4`. Todo en 3D: `mundo.js` (arranque, Nacho, título y final) y `centro.js` (el resto).
- Lo que ha pedido Álvaro: voz **seca, sin eco**; la música **no baja** cuando habla la voz; nada de efectos sintéticos (el cristal de la losa era «ridículo»); los
  momentos grandes de la imagen, en las cimas de la canción. **Repasar con ojo crítico antes de enseñar.**
- Pulso de la canción: 60 por minuto justos (57,07 · 61,09 · 65,09 · 73,10 · 93,13...). Análisis en `out/tmp/analisis.py`.
- Capas de las ilustraciones: `capas.py` (FLUX.2 klein en local) y `capas_final.py`, salen en `out/capas` desde `out/splash`.
- Rehacerla (unos 6 minutos): `cd video/enero && node render.cjs trailer video`, renombrar `out/trailer-mudo.mp4` a `out/enero-mudo.mp4`, y desde `out`
  `python ../enero/sonido.py enero-voz-arconte enero-mezcla.wav musica/enero.wav sfx`.
- Efectos: ver la tabla del final. `sonido.py` sin carpeta de efectos da solo música y voz.
- Siguiente: personajes 3D del grupo a partir de fotos (con permiso), para las antorchas del final.

## Versión 7 (23 de diciembre de 2026)
Lo que pidió Álvaro tras la 6 y cómo quedó:
- **Campeones de 1:45 a 1:51**: van con los tambores, que son **tres golpes por segundo** desde 1:47,2 (antes se cortaba a dos y a cuatro, por eso no cuadraban).
  Tiempos medidos en la pista, en `C3` de `centro.js`; el redoble de 1:31, en `C2`. Los elos estallan en 1:51,16.
- **Fuegos (0:17-0:24)**: plano nuevo que retrocede con los ocho a la vista. El primero se apaga con «se apagan» y luego uno cada medio segundo, de izquierda a derecha.
- **Efectos**: cada sonido sale de un objeto que se ve. `node sonda.cjs` saca de la cámara el lado, la distancia y la altura de cada cosa (`out/sonda.json`) y `sonido.py`
  coloca el sonido ahí. Regla de Álvaro: **no es pegar un sonido y ya; tiene dirección, ángulo y distancia**.

| Momento | Qué suena | Tomas (`out/sfx/tomas/`) |
|---|---|---|
| 0:00-0:40 | Viento con nieve, muy flojo; una racha cruza el lago de izquierda a derecha y apaga los fuegos | `viento2`, `viento1` |
| 0:17-0:24 | Cada fuego crepita en su sitio y se calla al apagarse (nada de soplidos) | `llama1` |
| 0:37-0:40,5 | Grietas en la losa, del mismo material que el golpe de la caída, cada vez más seguidas | `anicos3`, `golpe1`, `glaciar1` |
| 0:40,6-0:57 | Haz de energía inestable (el carácter del sable de Kylo Ren, sonido propio): sube y baja de tono con el elo y suena lejos cuando la cámara está lejos | `sable2`, `sable1` |
| 1:01-1:05 | El mismo haz pierde tono y se viene encima; el golpe contra el hielo, igual que en la 6 (**le gustó**) | `sable2`, `tajo3`, `golpe1`, `anicos3` |
| 1:51,2-1:54,7 | Explosión pesada, los ocho emblemas por su sitio de la fila y los trozos que pasan junto a la cámara, cada uno por su lado | `emblemas1`, `estalla4`, `anicos3`, `pasa2`, `pasa3` |

- **Cómo oír sin oír**: en el mismo flow de ElevenLabs, los nodos «Sonidos numerados 2» (junta sonidos en un vídeo) y «Oyente 2» (Gemini los describe a ciegas).
  Anuncia unos 2.900 créditos, pero cobra entre 30 y 100. No sustituye al oído de Álvaro: sirve para descartar lo que no se reconoce.
- Rehacer: `node sonda.cjs`, `node render.cjs trailer video` (unos 7 minutos; renombrar a `out/enero-mudo-7.mp4`) y desde `out`
  `python ../enero/sonido.py enero-voz-arconte enero-mezcla-7.wav musica/enero.wav sfx sonda.json`. Solo sonido: segundos.

## Mundo 3D en Blender (desde el 23 de diciembre de 2026; estilo aprobado por Álvaro)
Todo el 3D del tráiler se rehace en Blender al estilo de **las cinemáticas de Riot** (estilizado, Freljord). La parte de los campeones (1:09-1:55) sigue como estaba.
Blender 5.3.1 en `D:\ia\blender\blender-5.3.1` (carpeta, sin instalar). Todo está hecho por código, sin texturas ni modelos descargados.
- `node exporta.cjs`: saca de `mundo.js` la cámara de cada plano, el relieve, la curva de Nacho, la senda y los nombres a `out/blender/`. `python blender/emblemas.py`: da volumen a los emblemas.
- `blender/`: `comun.py` (piezas), `lago.py` (lago, losas, ocho, grieta, hilo, golpe), `pueblo.py`, `curva.py` (curva1-3, diamante, caida), `vuelo.py`, `cuesta.py` (titulo, cuesta), `acabado.py` (resplandor y color), `saca.py` (un plano) y `todo.sh` (varios).
- Fotos sueltas: `blender.exe -b --factory-startup -P saca.py -- golpe fotos 66 --esc 45 --mu 10 --cpu` (a `out/blender/prueba`).
- Versión buena: `bash todo.sh final "vuelo pueblo lago losas ocho grieta hilo curva1 curva2 curva3 diamante caida golpe titulo cuesta" --esc 100 --mu 56` (usa la gráfica; se puede parar y seguir).
- Lo mismo cediendo la gráfica: `py espera.py final "<planos>" --esc 100 --mu 56`. Empieza cuando queda libre y se aparta si entra ComfyUI, un entrenamiento o un juego.
- Montarlo con los títulos: `BLENDER=final node render.cjs trailer video` y después `sonido.py` como siempre. Para pruebas con 1 de cada 3 fotogramas, `PASO=3`.
- **Mirar antes si la gráfica está libre** (`nvidia-smi`): si hay un entrenamiento de Álvaro, no se toca y se trabaja con `--cpu`.

## Versión 8, la buena (24 de diciembre de 2026)
Los 15 planos a calidad final y montados: `out/enero-v8.mp4` (1080p) y `out/enero-v8-whatsapp.mp4` (720p, 38 MB), con el sonido de la 7 (`enero-mezcla-7.wav`). Álvaro lo manda el 5 o el 6 de enero.
- Al revisarlo a tamaño completo se rehicieron las losas (se veía un recuadro alrededor de los emblemas) y el pueblo (recuadros del humo). Los fotogramas de antes están en `out/blender/final-rect/`; se pueden borrar.
- Si antes de mandarlo cambian los datos (son del 21 de diciembre): los rótulos se cambian en `trailer.html` y se vuelve a montar en unos minutos; los emblemas y nombres de las losas van en el 3D y obligan a rehacer esos planos.

## Versión 12 (25 de diciembre de 2026)
`out/enero-v12.mp4` (y `-movil`), 2:12, con la canción sin tocar (alargarla con una vuelta más le sonó fatal). Ninguna ilustración: todo modelos del juego en Blender.
- Montar: `BLENDER=final12 CAMPEONES=campeones LARGO=1 node render.cjs trailer video`; sonido, `v13.wav` (`mez13.py`). Scripts, planos y texturas en `out/cine/trabajo` (`RETOMAR.md` y un `ESTADO.md` por parte).
- Presentaciones: xPATQ 1:21, xALOzZ 1:23, El Desgracias 1:27, xPeris 1:31 (el gancho sale en 1:33,1, la tercera cima), Morgan 1:35. Los ocho, desde 1:37. Sin ráfaga de caras.
- Frases: Teyeno «¿Miedo a la oscuridad? Deberías tenerlo», FesAo «He aplicado la fórmula del éxito», xPATQ «Esas no dan leche», xALOzZ «Aún estoy aprendiendo a usar esta cosa», El Desgracias «A su debido tiempo», xPeris «¿Ibas a algún sitio?» (Thresh clásico), Morgan «¿Queréis ver un truco?».
- Pueblo con los campeones: `blender/vecinos.py`, se activa con la variable `VECINOS`.
