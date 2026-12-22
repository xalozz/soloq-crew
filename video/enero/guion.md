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
| **0:40,5** | **Entra la orquesta** | Nacho. Su curva de LP de verdad, subiendo | «Algunos tocaron el cielo...» | ArNOOBal |
| 0:46 | Crece | Emblema de Diamante a toda pantalla | | Diamante |
| 0:50 | Crece | La curva se desploma | «...y se cayeron de él.» | Esmeralda IV |
| 0:56,5 | Ráfaga | Los campeones de los ocho, un corte por golpe | | |
| 1:04,7 | Se abre | Teyeno con Cho'Gath y el emblema de Master | | Master. 785 LP |
| 1:11 | Se abre | Fede con Heimerdinger: de Plata a Platino | | Platino, por fin |
| 1:18 | Ráfaga | Números de toda la season | | 3.251 victorias · 3.232 derrotas · Balance: +19 |
| 1:26,6 | Emotiva | xPATQ, Álvaro, Borja, xPeris y Morgan, uno a uno | «Otros...» | A 46 LP de Diamante · Esmeralda II · 1.316 partidas y sin Esmeralda · De Esmeralda a Platino · Platino, con Fizz |
| 1:40 | Emotiva | Los cinco a la vez | «...lo intentaron.» | |
| 1:43,4 | Lo más alto | Cortes cada vez más rápidos y los emblemas de todos | | Nuevos objetivos · Nuevas metas · Nuevos retos |
| **1:52** | **Se corta** | Los emblemas se rompen. Negro | | |
| **1:54,9** | **Último golpe** | Título en hielo | | La cuesta de enero · El despertar del nuevo año |
| 1:59 | Se apaga | Los ocho, pequeños, en Hierro IV al pie de una cuesta enorme | «Un nuevo año... despierta.» | |
| 2:04 | Se apaga | Echan a andar cuesta arriba | (susurrando) «Hierro cuatro... para todos.» | |
| 2:08 | Silencio | Nieve | | 7 de enero |

En total habla unos 25 segundos de los 132. El resto es música e imagen.

Datos a 21 de diciembre: 6.483 partidas = 3.251 victorias + 3.232 derrotas de las ocho cuentas principales. El Master 785 de Teyeno es su pico
según OP.GG (visto el 22 de diciembre); en nuestra web no consta.

## Por dónde seguimos (22 de diciembre de 2026, tarde)
- **Versión 2**: `video/out/enero-v2.mp4`. Arranque (0:00-0:40), título y final (1:55-2:12) en 3D: `mundo.js` (three.js, con la gráfica). Lo que no le gustó de la 1:
  enumerar las fiestas, «demasiadas fiestas para tan poca SoloQ» y el «pero» sin nada delante.
- Rehacerla (unos 5 minutos): `cd video/enero && node render.cjs trailer video`, renombrar `out/trailer-mudo.mp4` a `out/enero-mudo.mp4`, y desde `out`
  `python ../enero/sonido.py enero-voz2 enero-mezcla.wav musica/enero.wav`. Pruebas sueltas: `node render.cjs trailer fotos 8 31.5`.
- Arconte: pedidas dos tomas (270 créditos) con todas las frases nuevas, se quedaron en cola en ElevenLabs. No volver a pedirlas sin mirar antes el flow
  `PLS7lcC4vwvDUqNykKHm`, generaciones `lZtCtRehZWSjpPhgIdqa` y `CjBnMsAZyBWZz9ObhA7G`. Luego trocearlas en `out/enero-voz-arconte/01..12`.
- Siguiente: dar profundidad y cámara a la parte central (0:40-1:52, aún ilustraciones planas) y personajes 3D del grupo a partir de fotos (con permiso), para
  sustituir las ocho antorchas de la cuesta.
