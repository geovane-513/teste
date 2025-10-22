@echo off
:: SISTEMA ACADEMICO PIM - Execucao Rapida
:: Este arquivo executa o sistema de forma direta e simples

cd /d "%~dp0"
call .venv\Scripts\activate.bat
python python_tk\app_gui.py
pause