@echo off
chcp 65001 >nul
cd /d "%~dp0"
set LOG=log_preparacao.txt
echo === Preparando o projeto Forno da Maria === > %LOG%

set PY=python
where python >nul 2>nul || set PY=py
%PY% --version >> %LOG% 2>&1

echo [1/6] Criando ambiente virtual... >> %LOG%
if not exist venv %PY% -m venv venv >> %LOG% 2>&1
call venv\Scripts\activate.bat

echo [2/6] Instalando o Django... >> %LOG%
python -m pip install -r requirements.txt >> %LOG% 2>&1
python -m django --version >> %LOG% 2>&1

echo [3/6] Criando o banco de dados... >> %LOG%
python manage.py makemigrations padaria >> %LOG% 2>&1
python manage.py migrate >> %LOG% 2>&1

echo [4/6] Cadastrando produtos de exemplo... >> %LOG%
python manage.py popular_padaria >> %LOG% 2>&1

echo [5/6] Criando usuario do painel (maria / padaria2026)... >> %LOG%
set DJANGO_SUPERUSER_USERNAME=maria
set DJANGO_SUPERUSER_PASSWORD=padaria2026
set DJANGO_SUPERUSER_EMAIL=maria@fornodamaria.com.br
python manage.py createsuperuser --noinput >> %LOG% 2>&1

echo [6/6] Rodando os testes... >> %LOG%
python manage.py test >> %LOG% 2>&1

echo === FIM === >> %LOG%
type %LOG%
echo.
echo Pronto! Pode fechar esta janela.
pause
