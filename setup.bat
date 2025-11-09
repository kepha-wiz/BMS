@echo off
Setting up Business Management System...

REM Create virtual environment
Creating virtual environment...
python -m venv venv

REM Activate virtual environment
Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
Installing dependencies...
pip install -r requirements.txt

REM Initialize database
Initializing database...
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

REM Create owner user
Creating owner user...
python create_owner.py

Setup complete!

To run the application:
1. Activate the virtual environment: venv\Scripts\activate.bat
2. Run the application: python run.py
3. Open your browser and go to http://127.0.0.1:5000
4. Login with username: owner, password: password

Press any key to continue...
pause >nul
