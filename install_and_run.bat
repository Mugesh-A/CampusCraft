@echo off
echo ========================================
echo CampusCraft - Installation and Run
echo ========================================
echo.

REM Use venv python directly
set PYTHON=venv\Scripts\python.exe

echo Checking virtual environment...
if not exist "%PYTHON%" (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv venv
    pause
    exit /b 1
)

echo.
echo Step 1: Installing/updating dependencies...
"%PYTHON%" -m pip install --upgrade pip
"%PYTHON%" -m pip install Django django-cryptography django-ajax-datatable django-bootstrap4 Pillow gunicorn whitenoise dj-database-url python-dotenv psycopg2-binary

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Step 2: Running migrations...
"%PYTHON%" manage.py migrate

if errorlevel 1 (
    echo ERROR: Migrations failed
    pause
    exit /b 1
)

echo.
echo Step 3: Setting up user groups...
"%PYTHON%" manage.py setup_groups

echo.
echo Step 4: Collecting static files...
"%PYTHON%" manage.py collectstatic --noinput

echo.
echo ========================================
echo Setup complete! Starting server...
echo ========================================
echo.
echo Server: http://127.0.0.1:8000/
echo Admin: http://127.0.0.1:8000/admin/
echo.
echo Press Ctrl+C to stop
echo.

"%PYTHON%" manage.py runserver

pause

