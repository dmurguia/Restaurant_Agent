@echo off
echo Starting Restaurant Agent AI...
echo.

echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting the backend server...
start "Restaurant Agent Backend" python run.py

echo.
echo Waiting 5 seconds for backend to start...
timeout /t 5 /nobreak > nul

echo.
echo Starting the frontend...
start "Restaurant Agent Frontend" python start_frontend.py

echo.
echo Restaurant Agent AI is starting up!
echo Backend will be available at: http://localhost:8000
echo Frontend will be available at: http://localhost:8501
echo.
echo Press any key to exit this window...
pause > nul
