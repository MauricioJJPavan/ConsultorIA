@echo off
cd /d "%~dp0"
echo Iniciando Consultor de Programacao Groq...
start "Consultor Groq" cmd /c ".venv\Scripts\python -m streamlit run consultor_groq.py"
endlocal