@echo off
cd /d "%~dp0"
echo Instalando as ferramentas de criacao do programa...
python -m pip install --upgrade pyinstaller pywebview
if errorlevel 1 goto erro
echo.
echo Gerando o Akme-Agon.exe (pode demorar alguns minutos)...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Akme-Agon --icon icon.ico --add-data "index.html;." app.py
if errorlevel 1 goto erro
echo.
echo Pronto! O programa esta em: dist\Akme-Agon.exe
pause
exit /b 0
:erro
echo.
echo Algo deu errado. Leia a mensagem acima.
pause
exit /b 1
