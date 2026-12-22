# «La cuesta de enero» · guion completo del tráiler (2:12)

Voz: Arconte (Eleven v4). Los tiempos son los de la pista instrumental (youtu.be/7zciCXEcXog). «Season» se escribe «sison» para la voz, sin pasarse:
en la toma 2 sonó «sisón» y no vale. «Hierro cuatro» va susurrado (`[whispers]`), como en la primera prueba.

| Tiempo | Música | Qué se ve | Voz de Arconte | Rótulos |
|---|---|---|---|---|
| 0:00 | Casi nada | Negro. Empieza a nevar | | SoloQ Crew |
| 0:06,7 | Nota de piano | Gragas de Papá Noel, tras la cena | «Nochebuena...» | |
| 0:12,1 | Nota | Amumu metido en un regalo, junto al árbol | «Navidad...» | |
| 0:17,3 | Nota | Jinx con los petardos | «Nochevieja...» | |
| 0:24,0 | Nota | Tres reyes: Garen, Darius y Rammus | «Reyes.» | |
| 0:28,1 | Nota | Una cola parada en 0:00, a oscuras | «Demasiadas fiestas... para tan poca SoloQ.» | En cola · 0:00 |
| 0:33,5 | Sube la tensión | El contador de partidas arranca y se dispara | «Pero esta season... lo hemos dado todo.» | 6.483 partidas |
| **0:40,5** | **Entra la orquesta** | Nacho. Su curva de LP de verdad, subiendo | «Algunos tocaron el cielo...» | ArNOOBal |
| 0:46 | Crece | Emblema de Diamante a toda pantalla | | Diamante |
| 0:50 | Crece | La curva se desploma | «...y se cayeron de él.» | Esmeralda IV |
| 0:56,5 | Ráfaga | Los campeones de los ocho, un corte por golpe | | |
| 1:04,7 | Se abre | Teyeno con Cho'Gath y el emblema de Master | | Master. 400 LP |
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

Datos a 21 de diciembre: 6.483 partidas = 3.251 victorias + 3.232 derrotas de las ocho cuentas principales. El Master 400 de Teyeno lo dice Álvaro; en la web
no consta.

## Por dónde seguimos (22 de diciembre de 2026)
- Primera versión montada: `video/out/enero-previa.mp4` (voz local de prueba y efectos, sin música). Para verla con la música: `python video/enero/ver.py` y
  abrir http://localhost:8124/enero/ver.html (la música suena desde YouTube, sincronizada).
- Rehacerla: `cd video/enero && node render.cjs trailer video`, renombrar `out/trailer-mudo.mp4` a `out/enero-mudo.mp4`, y
  `python enero/sonido.py out/enero-voz out/enero-sonido.wav`. Las frases locales salen de `voz_local.py`.
- Ya corregido en el código pero sin renderizar: el contador llega antes a 6.483, para que dé tiempo a leerlo.
- Falta: opinión de Álvaro, las frases con Arconte (unos 250 créditos por ronda), el audio de la pista en `video/out/musica/` y cerrar las reglas del reto.
