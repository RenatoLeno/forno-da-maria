@echo off
chcp 65001 >nul
cd /d "%~dp0"
set LOG=log_prints.txt
echo === Gerando prints === > %LOG%
call venv\Scripts\activate.bat

echo Ligando o site em segundo plano...
start "Servidor Forno da Maria" /min cmd /c "venv\Scripts\python.exe manage.py runserver 8000"
timeout /t 5 /nobreak >nul

python ferramentas\gerar_prints.py >> %LOG% 2>&1

set EDGE=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe
if not exist "%EDGE%" set EDGE=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe
echo Navegador: %EDGE% >> %LOG%

if not exist prints\png mkdir prints\png
for %%F in (prints\html\*.html) do (
  echo Fotografando %%~nF...
  "%EDGE%" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir="%TEMP%\edge-prints" --window-size=1280,2400 --virtual-time-budget=4000 --screenshot="%CD%\prints\png\%%~nF.png" "file:///%CD:\=/%/prints/html/%%~nxF" >> %LOG% 2>&1
)
dir prints\png >> %LOG%
echo === FIM === >> %LOG%
echo.
echo Prints prontos na pasta prints\png. Pode fechar esta janela
echo (a janela minimizada "Servidor Forno da Maria" e o site; feche-a quando terminar).
pause
