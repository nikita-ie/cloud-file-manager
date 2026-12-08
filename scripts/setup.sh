#!/usr/bin/env bash
# Sets up the backend: virtual environment + dependencies.
# Run from the project root:  bash scripts/setup.sh
set -e

cd "$(dirname "$0")/../backend"

if [ ! -d "venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv venv
fi

source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
  echo "Created backend/.env - edit it and set S3_BUCKET_NAME."
fi

echo ""
echo "Setup complete."
echo "Start backend:   cd backend && source venv/bin/activate && uvicorn main:app --reload"
echo "Start frontend:  cd frontend && python3 -m http.server 5500"