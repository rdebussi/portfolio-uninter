@echo off
REM ===========================================================================
REM  build_windows.bat  -  Gera o executavel do jogo para Windows (.exe)
REM
REM  Basta dar um duplo-clique neste arquivo em um PC com Windows que tenha o
REM  Python 3 instalado (marque "Add Python to PATH" na instalacao).
REM
REM  O resultado final fica em:  dist\ArenaSobrevivente.exe
REM  e um ZIP pronto para entrega:  ArenaSobrevivente.zip
REM ===========================================================================

echo.
echo ===== Arena Sobrevivente - build para Windows =====
echo.

REM 1) Cria um ambiente virtual isolado (se ainda nao existir)
if not exist build-venv (
    echo [1/4] Criando ambiente virtual...
    python -m venv build-venv
)

REM 2) Instala as dependencias + PyInstaller
echo [2/4] Instalando dependencias (pygame, numpy, pyinstaller)...
call build-venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install pygame numpy pyinstaller

REM 3) Compila usando o arquivo de configuracao arena.spec
echo [3/4] Compilando o executavel...
pyinstaller --noconfirm --clean arena.spec

REM 4) Cria o ZIP de entrega contendo o .exe
echo [4/4] Gerando ZIP de entrega...
powershell -NoProfile -Command "Compress-Archive -Path 'dist\ArenaSobrevivente.exe' -DestinationPath 'ArenaSobrevivente.zip' -Force"

echo.
echo ===========================================================
echo  PRONTO!
echo  - Executavel : dist\ArenaSobrevivente.exe
echo  - ZIP entrega: ArenaSobrevivente.zip
echo ===========================================================
echo.
pause
