<p align="center">
  <img src="capturas/banner.png" alt="InCarry: tres voces hacen un tigre" width="100%">
</p>

<p align="center">
  <a href="https://sammyboy100.itch.io/incarry-gg"><img src="https://img.shields.io/badge/%E2%96%B6%20JUGAR%20EN%20ITCH.IO-b3202a?style=for-the-badge" alt="Jugar en itch.io"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/PyGame-2.5%2B-2e8b57" alt="PyGame">
  <img src="https://img.shields.io/badge/Game%20Jam-2026-d4a017" alt="Game Jam 2026">
  <img src="https://img.shields.io/badge/Duraci%C3%B3n-~5%20min-8a2be2" alt="Una partida dura unos 5 minutos">
  <img src="https://img.shields.io/badge/Windows%20%C2%B7%20Web-444" alt="Windows y navegador">
</p>

<p align="center"><em>Juego de acción y plataformas 2D en PyGame, oscuro y andino.</em></p>

Hecho por **Erick Daniel Ortega Morán** y **Giordano Medrano Cangalaya**.
Proyecto de Game Jam con el tema **"Tres personas hacen un tigre"** (三人成虎: si tres personas
repiten que hay un tigre en el mercado, la gente termina creyéndolo). Una partida dura unos 5 minutos.

<p align="center">
  <img src="capturas/jugabilidad.gif" alt="Combate en el Qhapaq Ñan" width="720">
</p>

**Contenido:**
[Por qué InCarry](#por-qué-incarry) ·
[Capturas](#capturas) ·
[Historia](#historia) ·
[Cómo se juega](#cómo-se-juega) ·
[Reglas](#reglas-y-mecánicas) ·
[Ranking](#ranking-en-línea) ·
[Niveles](#niveles) ·
[Enemigos](#enemigos) ·
[Dificultad](#dificultad) ·
[Cómo ejecutarlo](#cómo-ejecutarlo) ·
[Estructura](#estructura-del-código-como-las-librerías-del-profesor) ·
[Créditos](#créditos)

---

## Por qué InCarry

Le tenemos amor a la cultura peruana y quisimos contarla desde otro enfoque, uno más oscuro: los mitos
andinos, la conquista y la memoria de los quipus convertidos en un juego de acción. Le pusimos corazón a
cada detalle (la historia, los nombres en quechua, las huacas, los tambos, el Qhapaq Ñan, la música y
cada efecto) porque queríamos que quien lo juegue sienta esa cultura, no que solo la vea de fondo.

Jugarlo en el navegador: **https://sammyboy100.itch.io/incarry-gg**

## Capturas

![Menú principal de InCarry](capturas/00_menu.png)

| | |
|---|---|
| ![Qhapaq Ñan](capturas/01_qhapaq.png) <br> **Qhapaq Ñan**, el camino de los apus | ![Templo del Sol](capturas/02_templo.png) <br> **Templo del Sol**, profanado |
| ![El Falso Viracocha](capturas/03_viracocha.png) <br> **Cajamarca**: el Falso Viracocha | ![El último atardecer](capturas/04_atardecer.png) <br> **El último atardecer**, todo en silueta |
| ![El Fraile Negro](capturas/05_fraile.png) <br> **Ukhu Pacha**: el Fraile Negro y el alma del Inca | ![Cinemática](capturas/06_cinematica.png) <br> Cinemática: el falso dios y su bestia de hierro, nacidos del rumor |

![Diálogo con Rumiñahui](capturas/07_dialogo.png)

## Historia

Desde el mar llegaron barcos al gran Imperio inca. Muchos creyeron que era **Viracocha**, que volvía.
Los enemigos del Inca les creyeron y pelearon a su lado, pero no podían vencerlo. Entonces apareció el
**Fraile Negro** y les dio poder a cambio de sus almas. En Cajamarca le arrancaron la cabeza al Inca.

Tres voces repitieron el rumor hasta volverlo real (三人成虎) y nació un **falso dios** con su bestia de hierro. El rumor envenenó a chasquis
y huacas: unos lo siguieron por fe, otros por oro, y todos se fueron pudriendo por dentro. El Fraile encadenó la
cabeza en el **Ukhu Pacha**, encerró su alma en una jaula y apresó a los generales **Rumiñahui** y **Quisquis**.

Los **quipucamayoc**, la última resistencia, trajeron entre la vida y la muerte al mito: **Inkarry**.
Su misión: liberar a los generales, recuperar la cabeza del Inca y devolverle algo de paz al mundo.
Con tres voces verdaderas nace el tigre verdadero, el **Otorongo Dorado**. Al final el alma del Inca vuelve
a la tierra, donde dicen que su cuerpo vuelve a crecer… pero Inkarry ve llegar más barcos: no era el final de
la conquista, era su comienzo.

Los **quipus** escondidos en los niveles los dejó un cronista sin nombre, uno de los quipucamayoc: leídos en
orden cuentan toda la historia, y cada uno dice hacia dónde seguir.

## Cómo se juega

| Tecla | Acción |
|---|---|
| A / D (o flechas) | Moverse |
| W / ESPACIO | Saltar (manteniendo = salto alto) |
| S | Agacharse (los disparos de arcabuz pasan por encima) |
| J / Z | Latigazo de quipu (combo de 3: el tercero pega doble). Al 5.º y al 8.º golpe seguido ganas Kallpa |
| K / X / SHIFT | Esquivar (invulnerable mientras dura) |
| K y enseguida J | **Embestida**: sales disparado con el látigo por delante (golpe fuerte) |
| S + J en el aire | **Golpe de cóndor**: caes en picada y la onda golpea a todos alrededor |
| O / V (mantener) | Cubrirse: bloquea de frente y gasta aguante. Justo a tiempo es un **parry** que aturde |
| Q | Cruzar entre el Kay Pacha (los vivos) y el Ukhu Pacha (los muertos) |
| U | Llamar a Rumiñahui: lluvia de piedras con honda |
| I | Llamar a Quisquis: golpe de maza que rompe escudos y aturde |
| L / C | Golpe de Inti; con las 3 voces y la Kallpa llena, el **Rugido del Otorongo Dorado** |
| H | Mascar coca: recupera vida (te deja expuesto un momento) |
| E / F | Purificar una huaca vencida · ejecutar a un enemigo aturdido (**penitencia**) · anudar un tambo |
| ESC / P | Pausa (desde ahí, **Combos**: la lista de técnicas y sus teclas) |
| F11 | Pantalla completa |
| ENTER | Avanzar texto (ESC salta la cinemática) |

## Reglas y mecánicas

- **Vida y Kallpa.** Tienes 100 de vida. La **Kallpa** (energía, 0–100) se gana peleando y se gasta en
  el Golpe de Inti, en el Rugido y en el Ukhu Pacha.
- **Dos mundos.** Con Q pasas al Ukhu Pacha: todo se ve dorado y negro, aparecen plataformas y quipus
  ocultos, las empalizadas españolas desaparecen y las balas de los vivos no te alcanzan. Pero gasta
  Kallpa cada segundo; si se acaba, el mundo te expulsa y te cuesta vida.
- **Fuego amigo.** Los golpes de Rumiñahui y Quisquis caen donde marca un círculo dorado, y también te
  dañan si estás dentro (salvo en el Ukhu Pacha o esquivando). Si terminas un nivel sin herirte con tus
  aliados, hay **armonía**: empiezas el siguiente con la Kallpa llena.
- **Tres voces.** Empiezas con 1/3. Cada general que liberas suma una voz. Con 3/3 se desbloquea el
  Rugido del Otorongo Dorado, lo único que rompe las cadenas del Fraile Negro.
- **Huacas.** Al vencer una huaca queda de rodillas y tú decides: **destruirla (J)** o **purificarla (E)**,
  que cuesta Kallpa (destruirla devuelve vida).
- **Quipus de memoria.** Cuerdas anudadas escondidas en cada nivel (algunas solo en el Ukhu Pacha) que
  cuentan lo que pasó de verdad.
- **Tambos.** Postas incas: con E anudas tu progreso (si caes, vuelves ahí) y recuperas vida y Kallpa.
- **Coca.** La chuspa guarda hasta 3 cargas; algunos enemigos sueltan un kintu que devuelve una.
- **Victoria:** romper las tres cadenas y vencer al Fraile Negro en el Ukhu Pacha.
- **Derrota:** perder todas tus vidas (según la dificultad). Puedes **reintentar el nivel** donde caíste.

## Ranking en línea

Al terminar la historia escribes tu nombre y tu tiempo entra a la tabla de tu dificultad (no cuentan las
cinemáticas ni la pausa). Desde el menú → **Ranking** se ven las tablas de las cuatro dificultades, con
[A] y [D]. La tabla es la misma en itch.io y en la versión de PC: vive en un servidor pequeño de Cloudflare
(`ranking_server/`). Sin internet, el juego guarda los tiempos en ese equipo.

El **Versus** de 2 jugadores (Inkarry, Rumiñahui y Quisquis) aparece como *próximamente*: llegará en una
próxima versión.

## Niveles

| # | Zona | Misión | Jefe |
|---|---|---|---|
| 1 | **Qhapaq Ñan**, el camino de los apus | Liberar al general Rumiñahui | El Anda del Santo |
| 2 | **Templo del Sol**, profanado | Liberar al general Quisquis | El Otorongo de Hierro |
| 3 | **Cajamarca**, donde adoran al falso Viracocha | Callar las tres bocas del Falso Viracocha | El Falso Viracocha |
| 4 | **El último atardecer**, la boca del Ukhu Pacha (todo en silueta) | Llegar a la cueva | — (penitentes) |
| 5 | **Ukhu Pacha**, donde el Fraile guarda al Inca | Romper las cadenas y liberar el alma del Inca | El Fraile Negro |

## Enemigos

Los soldados españoles tienen IA con estados: patrullan, te ven (**!**), te persiguen, esperan su turno,
preparan el golpe, atacan y se recuperan; si te pierden te buscan (**?**) y, heridos, retroceden y piden ayuda.
Un **director de ataques** deja que solo 2 peleen cuerpo a cuerpo y 1 dispare a la vez.

- **Alabardero:** alabarda larga, te empuja y a veces salta hacia atrás.
- **Arcabucero:** dispara a la altura del pecho desde lejos (agáchate).
- **Rodelero:** bloquea de frente con su rodela; la maza de Quisquis la rompe.
- **Huaca enferma**, **chasqui poseído** y los jefes de cada zona.

## Dificultad

| Dificultad | Vidas | Notas |
|---|---|---|
| Aprendiz del quipu | 6 | Golpes a la mitad, enemigos más débiles |
| **Guerrero del camino** | 3 | La experiencia pensada (por defecto) |
| Garra de otorongo | 2 | Enemigos más duros, hasta 3 atacan juntos |
| Leyenda de Inkarrí | 1 | Cada golpe pesa el doble |

## Cómo ejecutarlo

Doble clic en `JUGAR_INCARRY.bat`, o desde esta carpeta:

```bash
python -m pip install -r requirements.txt
python main.py
```

Pruebas (incluye un bot que termina cada zona):

```bash
python -m pytest tests
```

La partida se guarda en `save.json` (menú → **Continuar**). Las opciones (volumen, pantalla completa)
se guardan en `settings.json`.

- `PUBLICAR_WEB.bat` genera la versión web con pygbag y deja `InCarry_itch.zip` listo para subir a itch.io
  (con la música en versiones cortas de `music_web/`, que cargan rápido en el navegador).
- `PUBLICAR_RANKING.bat` publica el servidor del ranking en Cloudflare y guarda su dirección en
  `data/ranking.json` (solo hace falta una vez).

## Estructura del código (como las librerías del profesor)

Sigue la organización de los proyectos del curso:
**una clase por archivo**, con nombre en camelCase, y `main.py` llama a `ScreenManager(screen).playGame()`.
Para entenderlo mejor, los archivos están agrupados en carpetas por tema. `carpetas.py` las agrega al
camino de Python, así que se importan igual que siempre (`from soldier import Soldier`).

```
gamejam/
├── main.py            abre la ventana y llama a ScreenManager(screen).playGame()
├── carpetas.py        dice a Python dónde están las carpetas de código
├── nucleo/            config, gameState, settings, savegame, difficulty, spriteSheet
├── pantallas/         screenBase (loop) → screenManager, screenTitle, screenCinematic, screenGame,
│                      screenResult, screenRanking, screenOptions, screenCredits, screenVersus
│                      (+ stillCamera, noKeys)
├── personajes/        player (Inkarry), allies + strike (Rumiñahui y Quisquis), ejecucion, coca,
│                      fighter (luchadores del versus)
├── enemigos/          enemy → soldier → alabardero, arcabucero, rodelero · huaca, huacaFx, chasqui
│                      enemySpawner, attackDirector, bullet, bulletManager
├── jefes/             andaDelSanto, otorongo, falsoViracocha, fraileNegro, inquisidor
├── escenario/         world (una zona), spiritWorld (dos mundos), fondos, plataformas, puertas,
│                      empalizadas, quipus, tambos, cámara, colisiones, partículas
├── interfaz/          hud, overlay, menuList, fonts, whisperText, cronica, combos, ranking
├── sonido/            soundManager, musicSynth, musicTrack, adaptiveMusic, musicLibrary
├── efectos/           effectSheet, pixelEffect, effectManager (efectos de pixel art: parry, Inti, almas…)
├── data/              zones.json, story.json, credits.json, ranking.json (niveles y guion, sin tocar código)
├── ranking_server/    el servidor del ranking (Cloudflare Workers)
├── imagenes/
│   ├── sprites/       una carpeta por personaje: inkarry/, fraile/, huaca/, rumi/, quisquis/,
│   │                  alabardero/, arcabucero/, rodelero/, anda/, otorongo/… + efectos/ y objetos/
│   ├── fondos/  cine/  puertas/  plataformas/  ui/  tigre/  cronica/
├── music/  music_web/  fonts/
└── tests/             pruebas y un bot que juega cada zona
```

Herencia principal: `ScreenBase` → todas las pantallas · `Enemy` → `Soldier` → `Alabardero`,
`Arcabucero`, `Rodelero` → `AndaDelSanto` (el minijefe es un rodelero gigante); también `Huaca`, `Chasqui`, `Otorongo`, `FalsoViracocha`, `FraileNegro`.

`importar_sprites.py` pasa al juego los sprites generados en Flow y los guarda en `imagenes/sprites/<personaje>/`.

## Créditos

- Equipo: **Erick Daniel Ortega Morán** y **Giordano Medrano Cangalaya** (dirección, guion, diseño y programación).
- Profesor: **Peter Montalvo**.

- Láminas de Felipe Guamán Poma de Ayala, *El primer nueva corónica y buen gobierno* (1615),
  Biblioteca Real de Dinamarca, GKS 2232 4º. Dominio público.
- Efectos visuales (`imagenes/efectos/`): [pixelfx](https://github.com/patch-gg/pixelfx) de Patch y Hugo Duprez,
  licencia MIT, exportados con la paleta de InCARRY.
- Fuentes: Pirata One y Pixelify Sans (SIL Open Font License, ver `fonts/`).
- Nota histórica: InCarry es ficción inspirada en hechos reales de la conquista del Tahuantinsuyo (1532-1533).
  El tigre es una metáfora del rumor (三人成虎) y el Fraile Negro se inspira en el dominico Vicente de Valverde.
  **Inkarry** es el nombre del héroe en el juego; **Inkarrí** es el mito andino, recogido en comunidades
  andinas desde el siglo XX, que el juego reinterpreta libremente.
