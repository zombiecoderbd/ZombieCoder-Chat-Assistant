@echo off
echo Starting Local ChatGPT Services...
echo.

echo Initializing database...
python server.py
echo.

echo Starting Ollama service...
start "" cmd /c "ollama serve"
timeout /t 5 /nobreak >nul

echo.
echo Starting Next.js frontend...
start "" cmd /c "cd /d c:\Users\sahon\local-chatgpt && npm run dev"
echo.

echo Services started!
echo - Flask Server: http://localhost:8000
echo - Next.js Frontend: http://localhost:3000
echo - Ollama: Running in background
echo.
echo Press any key to exit...
pause >nul