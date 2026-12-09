# InCARRY · Tres voces hacen un tigre

Juego de acción y plataformas 2D en PyGame, oscuro y andino, inspirado en *Blasphemous*.
Proyecto de Game Jam con el tema **"Tres personas hacen un tigre"** (三人成虎: si tres personas
repiten que hay un tigre en el mercado, la gente termina creyéndolo). Una partida dura unos 5 minutos.

## Historia

Desde el mar llegaron barcos al gran Imperio inca. Muchos creyeron que era **Viracocha**, que volvía.
Los enemigos del Inca les creyeron y pelearon a su lado, pero no podían vencerlo. Entonces apareció el
**Fraile Negro** y les dio poder a cambio de sus almas. En Cajamarca le arrancaron la cabeza al Inca.

Los enemigos del Inca adoraron a un **dios tigre** nacido de la mentira (三人成虎: tres voces lo repitieron
hasta volverlo real), y poco a poco incas y españoles se fueron pudriendo por dentro. El Fraile encadenó la
cabeza en el **Ukhu Pacha**, encerró su alma en una jaula y apresó a los generales **Rumiñahui** y **Quisquis**.

Los **quipucamayoc**, la última resistencia, trajeron entre la vida y la muerte al mito: **Inkarry**.
Su misión: liberar a los generales, recuperar la cabeza del Inca y devolverle algo de paz al mundo.
Con tres voces verdaderas nace el tigre verdadero, el **Otorongo Dorado**. Al final el Inca abre los ojos…
pero Inkarry ve llegar más barcos: no era el final de la conquista, era su comienzo.

Los **quipus** escondidos en los niveles guardan la verdad que nadie quiso oír; un narrador los lee.

## Cómo se juega

| Tecla | Acción |
|---|---|
| A / D (o flechas) | Moverse |
| W / ESPACIO | Saltar (manteniendo = salto alto) |
| S | Agacharse (los disparos de arcabuz pasan por encima) |
| J / Z | Latigazo de quipu (combo de 3: el tercero pega doble). Desde 3 golpes seguidos aparece el contador |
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
| ESC / P | Pausa |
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

## Niveles

| # | Zona | Misión | Jefe |
|---|---|---|---|
| 1 | **Qhapaq Ñan**, el camino de los apus | Liberar al general Rumiñahui | El Anda del Santo |
| 2 | **Templo del Sol**, profanado | Liberar al general Quisquis | El Otorongo de Hierro |
| 3 | **Cajamarca**, donde adoran al dios tigre | Callar las tres bocas del dios tigre | El Falso Viracocha |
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
se guardan en `settings.json`. `PUBLICAR_WEB.bat` genera la versión web con pygbag y la sube.

## Estructura del código (como las librerías del profesor)

Sigue la misma organización que los proyectos del curso (*Galaga: Revenge of Bombs*):
**una clase por archivo**, con nombre en camelCase, y `main.py` llama a `ScreenManager(screen).playGame()`.
Para entenderlo mejor, los archivos están agrupados en carpetas por tema. `carpetas.py` las agrega al
camino de Python, así que se importan igual que siempre (`from soldier import Soldier`).

```
gamejam/
├── main.py            abre la ventana y llama a ScreenManager(screen).playGame()
├── carpetas.py        dice a Python dónde están las carpetas de código
├── nucleo/            config, gameState, settings, savegame, difficulty, spriteSheet
├── pantallas/         screenBase (loop) → screenManager, screenTitle, screenCinematic, screenGame,
│                      screenResult, screenOptions, screenCredits (+ stillCamera, noKeys)
├── personajes/        player (Inkarry), allies + strike (Rumiñahui y Quisquis), ejecucion, coca
├── enemigos/          enemy → soldier → alabardero, arcabucero, rodelero · huaca, huacaFx, chasqui
│                      enemySpawner, attackDirector, bullet, bulletManager
├── jefes/             andaDelSanto, otorongo, falsoViracocha, fraileNegro, inquisidor
├── escenario/         world (una zona), spiritWorld (dos mundos), fondos, plataformas, puertas,
│                      empalizadas, quipus, tambos, cámara, colisiones, partículas
├── interfaz/          hud, overlay, menuList, fonts, whisperText, cronica
├── sonido/            soundManager, musicSynth, musicTrack, adaptiveMusic, musicLibrary
├── efectos/           effectSheet, pixelEffect, effectManager (efectos de pixel art: parry, Inti, almas…)
├── data/              zones.json, story.json, credits.json (niveles y guion, sin tocar código)
├── imagenes/
│   ├── sprites/       una carpeta por personaje: inkarry/, fraile/, huaca/, rumi/, quisquis/,
│   │                  alabardero/, arcabucero/, rodelero/, anda/, otorongo/… + efectos/ y objetos/
│   ├── fondos/  cine/  puertas/  plataformas/  ui/  tigre/  cronica/
├── music/  fonts/
└── tests/             pruebas y un bot que juega cada zona
```

Herencia principal: `ScreenBase` → todas las pantallas · `Enemy` → `Soldier` → `Alabardero`,
`Arcabucero`, `Rodelero` → `AndaDelSanto` (el minijefe es un rodelero gigante); también `Huaca`, `Chasqui`, `Otorongo`, `FalsoViracocha`, `FraileNegro`.

`importar_sprites.py` pasa al juego los sprites generados en Flow y los guarda en `imagenes/sprites/<personaje>/`.

## Créditos

- Láminas de Felipe Guamán Poma de Ayala, *El primer nueva corónica y buen gobierno* (1615),
  Biblioteca Real de Dinamarca, GKS 2232 4º. Dominio público.
- Efectos visuales (`imagenes/efectos/`): [pixelfx](https://github.com/patch-gg/pixelfx) de Patch y Hugo Duprez,
  licencia MIT, exportados con la paleta de InCARRY.
- Fuentes: Pirata One y Pixelify Sans (SIL Open Font License, ver `fonts/`).
- Nota histórica: el mito de Inkarrí se recoge en comunidades andinas desde el siglo XX; el juego
  lo reinterpreta libremente.
