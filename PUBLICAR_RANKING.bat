@echo off
cd /d "%~dp0"
set "PATH=%PATH%;C:\Program Files\nodejs;%APPDATA%\npm"
echo === Publicar el ranking de InCARRY en Cloudflare ===
where node >nul 2>&1
if errorlevel 1 (
  echo Falta Node.js. Abre primero PUBLICAR_WEB.bat, que lo instala.
  pause
  exit /b
)
echo Inicia sesion en Cloudflare si te lo pide (se abre el navegador, pulsa Allow)...
call npx --yes wrangler login
node ranking_server\publicar.mjs
pause
