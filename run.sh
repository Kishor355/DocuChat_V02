#!/usr/bin/env bash
# One-click launcher for macOS / Linux
set -e
cd "$(dirname "$0")"

if [ ! -f ".streamlit/secrets.toml" ]; then
  echo ""
  echo "Missing .streamlit/secrets.toml"
  echo "Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml"
  echo "and fill in BASE_URL, API_KEY, MODEL_NAME."
  echo ""
  exit 1
fi

if [ ! -d ".venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv .venv
fi
source .venv/bin/activate

echo "Installing dependencies (first run only, may take a few minutes)..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo "Starting DocuChat AI at http://localhost:8501 ..."
exec streamlit run app.py
