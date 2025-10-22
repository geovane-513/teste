@echo off
set "VENV_DIR=.venv"
set "TEST_SCRIPT=test_conexao.py"

:: DEFINA AQUI O NOME DO SEU ARQUIVO PRINCIPAL
:: Se for a versão que se conecta ao Servidor: use client.py
:: Se for a versão que usa arquivos locais (mas rodando na rede): use app_gui.py
set "CLIENT_SCRIPT=..\..\python_tk\app_gui.py"

echo.
echo =======================================================
echo     INICIANDO SISTEMA ACADEMICO (MAQUINA 2)
echo =======================================================
echo.

:: PUSHD garante que o diretório de trabalho seja a pasta do script
pushd "%~dp0"

:: Ativa o ambiente virtual
if not exist "%VENV_DIR%\Scripts\activate" (
    echo ERRO: Ambiente virtual nao encontrado. Execute install_dependencias.bat primeiro.
    pause
    popd
    exit /b 1
)
call "%VENV_DIR%\Scripts\activate"

echo Ativado ambiente virtual: %VENV_DIR%
echo.

:: 1. TESTE DE CONEXAO
echo =======================================================
echo     TESTANDO CONEXAO COM O SERVIDOR (MAQUINA 1)
echo =======================================================
echo.
python "%TEST_SCRIPT%"
if %errorlevel% neq 0 (
    echo.
    echo FALHA NA CONEXAO. Sistema nao sera iniciado.
    echo Verifique se o servidor (Maquina 1) esta ligado e rodando.
    pause
    popd
    exit /b 1
)

echo.
echo =======================================================
echo     CONEXAO OK. INICIANDO CLIENTE...
echo =======================================================
echo.

:: 2. INICIA O CLIENTE
python "%CLIENT_SCRIPT%"

popd
pause