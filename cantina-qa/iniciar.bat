@echo off
title Servidor Cantina SENAI 1.1 - NAO FECHE ESTA JANELA
cd /d "%~dp0"
python servidor.py
if errorlevel 1 py -3 servidor.py
pause
