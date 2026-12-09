@echo off
cd /d "%~dp0"
set "PATH=%PATH%;%LOCALAPPDATA%\Programs\Python\Python310;%LOCALAPPDATA%\Programs\Python\Python310\Scripts;C:\Windows\System32;C:\Windows;C:\Program Files\nodejs;%APPDATA%\npm"
echo === Publicar InCARRY en Cloudflare Pages ===
where node >nul 2>&1
if errorlevel 1 (
  echo Node.js no esta instalado. Instalando...
  winget install -e --id OpenJS.NodeJS.LTS
  echo.
  echo Cierra esta ventana y vuelve a abrir PUBLICAR_WEB.bat para continuar.
  pause
  exit /b
)
echo Generando el paquete web (puede tardar un minuto)...
robocopy "%~dp0." "%~dp0kimsa_web" /MIR /XD kimsa_web build _to_delete .git .wrangler flow_referencias __pycache__ tests /XF *.bat *.zip save.json >nul
if exist kimsa_web\build rmdir /s /q kimsa_web\build
set "PY=python"
if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
"%PY%" -m pip install --quiet pygbag
"%PY%" -m pygbag --build kimsa_web
if not exist kimsa_web\build\web\kimsa_web.tar.gz (
  echo No se pudo generar el paquete. Revisa los mensajes de arriba.
  pause
  exit /b
)
echo.
echo 1/3 Inicia sesion en Cloudflare (se abre el navegador, pulsa Allow)...
call npx --yes wrangler login
echo.
echo 2/3 Creando el proyecto (si ya existe, el aviso es normal)...
call npx --yes wrangler pages project create kimsa-juego --production-branch main
echo.
echo 3/3 Subiendo el juego...
call npx --yes wrangler pages deploy kimsa_web\build\web --project-name kimsa-juego --branch main
echo.
echo Listo. Tu enlace es el que dice "Take a peek over at https://....pages.dev"
pause
