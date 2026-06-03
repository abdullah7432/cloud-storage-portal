#!/bin/bash
# Run local CloudVault development server with a Python virtual environment.
set -e

cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  python3 -m venv .venv
  .venv/bin/pip install --upgrade pip
  .venv/bin/pip install -r requirements.txt
fi

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Copied .env.example to .env. Edit .env with your credentials before running again."
  exit 1
fi

source .venv/bin/activate
python app.py
