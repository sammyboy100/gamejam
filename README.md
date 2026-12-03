# Rumor Vivo · 三人成虎 (Tres personas hacen un tigre)

Videojuego en **PyGame** para la Game Jam. Junta una fábula china de hace más de 2000 años con el
**Juego de la Vida de Conway**.

> *Si una persona dice que hay un tigre en el mercado, nadie le cree. Si lo dicen dos, la gente duda.
> Si lo dicen tres, todos lo creen.*
>
> En el Juego de la Vida, una célula **nace cuando tiene exactamente 3 vecinas**. Es la misma regla.

## Cómo jugar

```bash
pip install -r requirements.txt
python main.py
```

### Reglas del pueblo
Cada casilla es una persona. Cuando alguien cree un rumor, se pone de pie.

| Regla | Qué pasa |
|---|---|
| **Nace** | Si exactamente 3 vecinos creen el rumor, tú también lo crees (三人成虎). |
| **Sigue** | Con 2 o 3 vecinos creyentes sigues creyendo. |
| **Olvida** | Con menos de 2 (nadie te lo repite) o más de 3 (suena falso) lo olvidas. |
| **Mayoría** | El que nace cree el rumor de la mayoría de sus 3 vecinos. Si son 3 rumores distintos nace la **duda** (gris). |

### Lo que se siente al jugar
- **El pueblo susurra:** cuando alguien empieza a creer aparece un globo ("¿Oíste…?", "¡Un tigre!"); los
  chismes de la chismosa dicen "¡Ladrón!", la verdad del acto 5 dice "¡Es mentira!" y quien olvida dice "Bah, mentira".
- **El tigre crece mientras juegas:** bajo el pueblo hay un 虎 de tinta que se vuelve más sólido cuanta más
  gente cree. En el acto 4 es el tigre negro de la chismosa. Al ganar, se convierte en el tigre de bloques.
- **El oído del rey:** sobre el palacio, tres burbujas 一 二 三 se llenan con cada llegada.
- **Música que reacciona:** cada acto tiene su tema sintetizado por código, con 3 capas. La melodía sube con
  los creyentes y los tambores con el peligro.

| Tema | Instrumento principal | Carácter |
|---|---|---|
| Acto 1 · Una voz | guzheng | tranquilo |
| Acto 2 · El viaje | flauta dizi | camina |
| Acto 3 · Tres voces | tres guzheng en canon | se suman voces |
| Acto 4 · La fábrica de chismes | guzheng + tambores taiko | amenaza |
| Acto 5 · El regreso | dizi + taiko | todo junto |
| Versus | dizi + taiko rápido | competencia |

### Tutorial (recomendado antes de jugar)
6 pasos guiados donde tocas solo las casillas marcadas y ves cada regla en acción. El tiempo se ve pasar: un
cartel cuenta las generaciones, las nubes aceleran y un globo señala el resultado antes de seguir: tres voces hacen un
creyente, una voz sola se olvida, demasiadas voces suenan falso, el bloque que nunca muere, el planeador
que viaja y el desmentido (真) que frena un chisme.

### Dificultades (se eligen en el menú con ← →)
| | Fácil 易 | Medio 中 | Difícil 难 | Leyenda 神 |
|---|---|---|---|---|
| Reloj (5 actos) | 5:00 | 5:00 | 5:00 | 3:30 |
| Vista previa de la siguiente generación | Sí | Sí | No | No |
| Pistas | Gratis | −5 s | −10 s | No hay |
| Extras | +1 desmentido, +3 susurros | — | — | — |
| Margen de generaciones (actos 2, 3 y 5) | ×1.5 | ×1.25 | ×1 | ×1 |
| Velocidad de la simulación | ×0.75 | ×0.9 | ×1 | ×1.2 |
| La chismosa del acto 5 dispara cada | 20 gen. | 16 gen. | 16 gen. | 14 gen. |

Las pruebas automáticas comprueban que los 5 actos se pueden ganar en las 4 dificultades.

### Modo Historia (1 jugador, 5 actos, máximo 5 minutos)
Eres aprendiz del ministro Pang Cong en el reino de Wei.

**Cómo se juega:** eliges una **carta** (teclas 1-4) y haces clic en la zona roja:
Persona (人), Bloque (口), Planeador (行) o Desmentido (真). Al pasar el mouse con un planeador aparece su
**guía**, que simula el recorrido real y dice *¡Llega al palacio!*, *Se deshace aquí* o *Se pierde*.
Clic derecho quita una figura; `Z` deshace. En Leyenda no hay cartas: dibujas persona por persona.

**Decisiones en vivo:** en los actos 3, 4 y 5 tienes **energía** (●●○) que se recarga con las generaciones.
Con la simulación corriendo puedes lanzar más figuras o poner desmentidos. En el acto 4 cada desmentido
dura 60 generaciones (su anillo se va vaciando): es una defensa en tiempo real contra la chismosa.

**Si pierdes, aprendes:** el juego marca en el pueblo *dónde* se rompió tu rumor y *por qué*
("Chocó con las casas vacías", "Por aquí entró el chisme") y puedes **retroceder 20 generaciones** para verlo.
Cuando no pasa nada nuevo, la simulación acelera sola (hasta ×2.5).

| Acto | Objetivo | Condición de victoria | Derrota |
|---|---|---|---|
| 1 · Una voz | Sembrar un rumor que no muera | Sigue vivo 12 generaciones | El rumor se extingue |
| 2 · El viaje | Llevar el rumor al palacio (王宫) | Un creyente entra al palacio | Se apaga o se acaba el tiempo |
| 3 · Tres voces | El rey solo cree con 3 voces separadas | 3 llegadas separadas | No llegan 3 a tiempo |
| 4 · La fábrica de chismes | Defensa en vivo: reponer desmentidos que se gastan | Aguantar 180 generaciones | El chisme llega a tu casa (家) |
| 5 · El regreso | Llevar la verdad 3 veces antes que un chisme | 3 llegadas tuyas | Un solo chisme toca el palacio |

Al terminar: epílogo con lo que pasó en la historia real y una tabla de resultados (tiempo, intentos,
pistas y estrellas). El reloj de 5:00 se detiene mientras lees.

**Controles:** `1-4` elegir carta · clic colocar · clic derecho quitar · `Z` deshacer · `Espacio` soltar/pausar ·
`B` retroceder una generación · `E` editar · `C` borrar todo · `F` rápido · `H` pista · `M` sonido · `Esc` menú.

### Modo Versus · El Mercado (2 a 4 jugadores, humanos o CPU)
Cada jugador es un rumor de color y lanza figuras desde su esquina. **El primero que llega 3 veces al rey (王) gana.**
Planeador = 1 de energía (diagonal, lento). Nave = 2 de energía (recta, rápida). La guía de puntos brilla si la figura va a llegar.

| Jugador | Mover | Lanzar | Cambiar figura |
|---|---|---|---|
| Rojo | W A S D o mouse | Q o clic izq. | E o clic der. |
| Azul | Flechas | Enter | Shift derecho |
| Verde | I J K L | U | O |
| Dorado | T F G H (o numérico 8 4 5 6) | R (o 0) | Y (o +) |

## Estructura del código

Sigue la misma organización que *Galaga Revenge of Bombs*: un `main.py` que crea el `ScreenManager`,
pantallas con su propio `loop()`, managers/spawners que guardan objetos con `update()` y `draw(screen)`,
herencia entre clases y una clase por archivo.

```
main.py               -> crea la ventana y el ScreenManager
screenManager.py      -> pasa de una pantalla a otra
screenBase.py         -> ciclo loop() común (eventos, update, draw)
  screenMain.py       -> menú principal con fondo vivo y selector de dificultad
  screenLoading.py    -> pantalla de carga con mensajes que rotan
  screenTutorial.py   -> tutorial interactivo (lógica en tutorial.py, pasos en data/tutorial.json)
  screenStory.py      -> fábula (inicio) y epílogo
  screenGame.py       -> modo historia
  screenVersus.py     -> modo versus
  screenResult.py     -> tabla de resultados
board.py              -> motor de Conway con numpy y varios colores (B3/S23 + mayoría/duda)
act.py                -> reglas de cada acto (sin dibujo, se prueba solo): cartas, energía, guía, por qué se perdió
card.py               -> las cartas de figuras (Persona, Bloque, Planeador, Desmentido)
difficulty.py         -> Fácil / Medio / Difícil / Leyenda
lifeLoader.py         -> fondo animado del Juego de la Vida (versión PyGame del componente GameOfLifeLoader)
level.py / levelManager.py -> actos cargados desde data/levels.json
pattern.py            -> clase base de figuras
  patternGlider.py    -> planeador
  patternShip.py      -> nave ligera
  patternGun.py       -> cañón de Gosper (la fábrica de chismes)
rumorSpawner.py       -> la chismosa del acto 5 (como enemySpawner)
arrivalDetector.py    -> detecta llegadas al palacio (como collisionDetector)
hintManager.py        -> pistas progresivas
player.py / playerCpu.py -> jugadores del versus (playerCpu hereda de player)
building.py           -> base de elementos fijos
  palace.py, home.py, emptyHouse.py, truthStone.py, chismosa.py
villager.py           -> dibuja a la gente en 2.5D (de pie / sentada)
clouds.py             -> nubes con sombra que aceleran cuando pasa el tiempo
whispers.py           -> los susurros del pueblo (globos con frases)
tigerShadow.py        -> la sombra del tigre que crece con los creyentes
musicSynth.py         -> instrumentos sintetizados: guzheng, dizi, erhu, taiko
musicManager.py       -> música adaptativa: 3 capas por tema, volumen según el juego
timeDial.py           -> reloj de sol: cada generación es un día
tiger.py              -> final: el 虎 hecho de bloques
background.py, status.py, score.py, panel.py, button.py, overlay.py, fonts.py
soundManager.py       -> efectos sintetizados con numpy + música en music/
data/levels.json      -> los 5 actos (objetivos, zonas, pistas)
data/story.json       -> textos de la fábula y el epílogo
data/tutorial.json    -> los 6 pasos del tutorial
tests/                -> pruebas: reglas, actos, dificultades y tutorial (helpers.py juega como una persona)
```

### Pruebas
```bash
python -m unittest discover -s tests -v
```
Comprueban las reglas (bloque estable, parpadeador, planeador, nave, mayoría y duda), que **cada acto
se puede ganar en cada dificultad** con la solución de su última pista, que sin hacer nada se pierde y
que cada paso del tutorial se completa.

## Créditos
- Fábula 三人成虎: *Zhan Guo Ce* (Estrategias de los Reinos Combatientes).
- Juego de la Vida: John H. Conway (1970). Cañón de planeadores: Bill Gosper.
- Fuente Ma Shan Zheng (licencia SIL OFL, ver `fonts/OFL.txt`).
- Fondo animado inspirado en el componente *GameOfLifeLoader* (React), portado a PyGame.
- Música y efectos generados por código.
