@echo off
echo ========================================
echo CampusCraft - Virtual Environment Setup
echo ========================================
echo.

REM Check if venv already exists
if exist "venv\Scripts\activate.bat" (
    echo Virtual environment already exists.
    echo Activating existing virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo Step 1: Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    
    echo.
    echo Step 2: Activating virtual environment...
    call venv\Scripts\activate.bat
)

echo.
echo Step 3: Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Step 4: Installing dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Step 5: Running database migrations...
python manage.py migrate
if errorlevel 1 (
    echo ERROR: Migrations failed
    pause
    exit /b 1
)

echo.
echo Step 6: Setting up user groups...
python manage.py setup_groups
if errorlevel 1 (
    echo WARNING: Group setup failed (may already exist or need to run manually)
)

echo.
echo Step 7: Collecting static files...
python manage.py collectstatic --noinput

echo.
echo ========================================
echo Setup complete! Starting server...
echo ========================================
echo.
echo Server will be available at: http://127.0.0.1:8000/
echo Admin panel: http://127.0.0.1:8000/admin/
echo.
echo Press Ctrl+C to stop the server
echo.

python manage.py runserver

pause

