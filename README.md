# Cursor-Flask-Backend
Flask API for the AI Vibe test. Receives form submissions and appends to data.csv using pandas.

## Endpoints
- GET /health
- POST /submit (JSON: {"name": "Ali", "email": "a@b.com", "age": 25})

## Run locally
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py

## Deploy
Deploy on PythonAnywhere (instructions in repo root or README).
