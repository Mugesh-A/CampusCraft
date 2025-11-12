@echo off
echo Activating virtual environment and starting server...
echo.

REM Activate venv and run server in one command
venv\Scripts\python.exe manage.py runserver

pause

