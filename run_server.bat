@echo off
echo Installing dependencies...
python -m pip install -r requirements.txt

echo.
echo Running migrations...
python manage.py migrate

echo.
echo Setting up groups...
python manage.py setup_groups

echo.
echo Starting development server...
python manage.py runserver

