@echo off
echo ========================================
echo CampusCraft Setup and Run Script
echo ========================================
echo.

echo Step 1: Installing Python dependencies...
python -m pip install Django django-cryptography django-ajax-datatable django-bootstrap4 Pillow gunicorn whitenoise dj-database-url python-dotenv psycopg2-binary
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Step 2: Running database migrations...
python manage.py migrate
if errorlevel 1 (
    echo ERROR: Migrations failed
    pause
    exit /b 1
)

echo.
echo Step 3: Setting up user groups...
python manage.py setup_groups
if errorlevel 1 (
    echo WARNING: Group setup failed (may already exist)
)

echo.
echo Step 4: Collecting static files...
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
st