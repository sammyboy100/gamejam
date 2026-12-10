@echo off
cd /d "%~dp0"
set "PATH=%PATH%;%LOCALAPPDATA%\Programs\Python\Python310;%LOCALAPPDATA%\Programs\Python\Python310\Scripts;C:\Windows\System32;C:\Windows;%SystemRoot%\System32\WindowsPowerShell\v1.0"
echo === Generar InCARRY para itch.io ===
echo Copiando el juego (sin pruebas ni archivos que ya no se usan)...
if exist kimsa_web rmdir /s /q kimsa_web
robocopy "%~dp0." "%~dp0kimsa_web" /MIR /XD kimsa_web build .git .wrangler __pycache__ tests ranking_server music_web capturas video_10_despertar video_cronicas /XF *.bat *.zip *.md save.json ranking_local.json settings.json importar_sprites.py requirements.txt zona1_pelea.ogg zona2_pelea.ogg transformacion.ogg tigre.ogg rayos_luz.* sol_inti.* fraile_negro_ref.png cine_02_mar.png cine_03_cajamarca.png cine_03_reliquia.png cine_04_cabeza.png cine_05_falso_tigre.png cine_06_corrupcion.png cine_06_generales.png cine_07_despertar.png cine_09_generales.png cine_10_despertar.png cine_cabeza_libre.png cine_cronicas.png cine_grieta_roja.png cine_guaman_poma2.png cine_ritual.png cine_rumor_tigre.png >nul
if exist kimsa_web\build rmdir /s /q kimsa_web\build
rem en la web van versiones de 90 segundos de la musica: cargan rapido y no traban el juego
copy /y music_web\*.ogg kimsa_web\music\ >nul
set "PY=python"
if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
echo Generando la version web (puede tardar un minuto)...
"%PY%" -m pip install --quiet pygbag
"%PY%" -m pygbag --build kimsa_web
if not exist kimsa_web\build\web\index.html (
  echo No se pudo generar el juego web. Revisa los mensajes de arriba.
  pause
  exit /b
)
if exist InCarry_itch.zip del InCarry_itch.zip
powershell -NoProfile -Command "Compress-Archive -Path 'kimsa_web\build\web\index.html','kimsa_web\build\web\favicon.png','kimsa_web\build\web\kimsa_web.apk' -DestinationPath 'InCarry_itch.zip'"
echo.
echo Listo: InCarry_itch.zip
echo Subelo en itch.io: Edit game - Uploads - borra el zip anterior, sube este y marca
echo "This file will be played in the browser".
explorer /select,"%~dp0InCarry_itch.zip"
pause
