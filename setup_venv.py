"""
Setup script to create virtual environment, install dependencies, and run migrations.
Run with: python setup_venv.py
"""
import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n{'='*50}")
    print(f"{description}")
    print(f"{'='*50}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR: {description} failed")
        print(result.stderr)
        return False
    if result.stdout:
        print(result.stdout)
    return True

def main():
    venv_path = Path("venv")
    python_exe = venv_path / "Scripts" / "python.exe" if os.name == 'nt' else venv_path / "bin" / "python"
    pip_exe = venv_path / "Scripts" / "pip.exe" if os.name == 'nt' else venv_path / "bin" / "pip"
    
    # Check if venv exists
    if not venv_path.exists():
        print("Creating virtual environment...")
        if not run_command(f"{sys.executable} -m venv venv", "Creating virtual environment"):
            return False
    else:
        print("Virtual environment already exists.")
    
    # Upgrade pip
    if not run_command(f'"{python_exe}" -m pip install --upgrade pip', "Upgrading pip"):
        return False
    
    # Install dependencies
    if not run_command(f'"{python_exe}" -m pip install -r requirements.txt', "Installing dependencies"):
        return False
    
    # Run migrations
    if not run_command(f'"{python_exe}" manage.py migrate', "Running migrations"):
        return False
    
    # Setup groups
    print("\nSetting up user groups...")
    run_command(f'"{python_exe}" manage.py setup_groups', "Setting up groups")
    
    # Collect static files
    print("\nCollecting static files...")
    run_command(f'"{python_exe}" manage.py collectstatic --noinput', "Collecting static files")
    
    print("\n" + "="*50)
    print("Setup complete!")
    print("="*50)
    print("\nTo start the server, run:")
    print(f'  "{python_exe}" manage.py runserver')
    print("\nOr use the batch file: setup_venv_and_run.bat")
    
    # Ask if user wants to start server
    response = input("\nStart the development server now? (y/n): ").strip().lower()
    if response == 'y':
        print("\nStarting development server...")
        print("Server will be available at: http://127.0.0.1:8000/")
        print("Press Ctrl+C to stop the server\n")
        subprocess.run([str(python_exe), "manage.py", "runserver"])

if __name__ == "__main__":
    main()

