# «La cuesta de enero» · guion completo del tráiler (2:12)

Voz: Arconte (Eleven v4). Los tiempos son los de la pista instrumental (youtu.be/7zciCXEcXog). «Season» se escribe «sison» para la voz, sin pasarse:
en la toma 2 sonó «sisón» y no vale. «Hierro cuatro» va susurrado (`[whispers]`), como en la primera prueba.

| Tiempo | Música | Qué se ve | Voz de Arconte | Rótulos |
|---|---|---|---|---|
| 0:00 | Casi nada | Negro; vuelo rasante entre montañas nevadas de noche, con el pueblo y el lago helado al fondo | «Hay un momento... al final de cada año... en el que todo se para.» | SoloQ Crew |
| 0:12,1 | Nota | Grúa que baja sobre el pueblo: las ventanas y el árbol se encienden, cohetes detrás | «Unas luces se encienden...» | |
| 0:17,3 | Nota | A ras del lago helado, ocho fuegos ante ocho losas de hielo; se apagan uno a uno | «...y otras... se apagan.» | |
| 0:24,0 | Nota | Travelling pegado a las losas: dentro de cada una, el emblema de cada jugador | «Ocho nombres. Una season.» | |
| 0:28,1 | Nota | La cámara retrocede y sube: las ocho juntas bajo la montaña | «Seis mil cuatrocientas ochenta y tres partidas.» | 6.483 partidas |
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
- Efectos: ver la tabla del final. `sonido.py` sin carpeta de efectos da la versión 5 exacta; con `sfx`, la versión 6.
- Siguiente: personajes 3D del grupo a partir de fotos (con permiso), para las antorchas del final.

## Efectos de sonido (versión 6, 22 de diciembre de 2026)
Generados con ElevenLabs (`eleven_text_to_sound_v3`, flow `PLS7lcC4vwvDUqNykKHm`, 259 créditos). Las 23 tomas están en `out/sfx/tomas/`; las elegidas, en `out/sfx/`.
Regla: acompañan a la canción sin taparla y ninguno está hecho por código. Elegidos por medidas (nadie los ha escuchado antes de enviarlos): **falta el visto bueno de Álvaro**.

| Momento | Efecto | Archivo (toma) |
|---|---|---|
| 0:19-0:23,8 | Un soplido por cada fuego que se apaga, dos tomas alternas | `fuego1` (1), `fuego2` (2) |
| 0:37-0:40,3 | El hielo cruje por dentro, flojito | `hielo` (5) |
| 0:43-0:57 | Energía que crece y se agudiza con la curva; se corta justo antes del Diamante | `subida` (3) |
| 1:02-1:05,1 | Caída cada vez más fuerte, y golpe con crujido al chocar con el hielo | `caida` (4), `golpe` (1), `crujido` (añicos 3) |
| 1:51,2-1:54,7 | Rotura seca y un grave que se pierde mientras flotan los trozos | `anicos` (5), `grave` (añicos 1) |

De 1:21 a 1:45 no hay: la canción ya golpea en cada corte. Para quitar o cambiar uno solo hay que volver a mezclar (segundos), no hace falta sacar el vídeo de nuevo:
`cd out`, `python ../enero/sonido.py enero-voz-arconte enero-mezcla-fx.wav musica/enero.wav sfx` y montar el audio sobre `enero-v5.mp4` con `-c:v copy`.
