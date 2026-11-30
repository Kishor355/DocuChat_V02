@echo off
REM One-click launcher for Windows
cd /d "%~dp0"

if not exist ".streamlit\secrets.toml" (
  echo.
  echo Missing .streamlit\secrets.toml
  echo Copy .streamlit\secrets.toml.example to .streamlit\secrets.toml
  echo and fill in BASE_URL, API_KEY, MODEL_NAME.
  echo.
  pause
  exit /b 1
)

if not exist ".venv" (
  echo Creating virtual environment...
  python -m venv .venv
)
call .venv\Scripts\activate.bat

echo Installing dependencies ^(first run only, may take a few minutes^)...
python -m pip install -q --upgrade pip
python -m pip install -q -r requirements.txt

echo Starting DocuChat AI at http://localhost:8501 ...
streamlit run app.py --server.headless true
pause
