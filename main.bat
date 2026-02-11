@ECHO OFF
title News Mate

call "C:\Users\tushar.sharma\OneDrive - hertshtengroup.com\Quanthub\News Agent - langgraph\venv\Scripts\activate.bat"

cd /d C:\Users\tushar.sharma\OneDrive - hertshtengroup.com\Quanthub\News Agent - langgraph\

:loop
echo Starting FastAPI server...
uvicorn main:app --reload --host 0.0.0.0
echo Server stopped. Restarting in 5 seconds...
timeout /t 5
goto loop