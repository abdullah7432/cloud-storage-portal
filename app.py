"""
app.py — Application entry point.
Run with: gunicorn app:application  (production)
         flask run                  (development)
"""
from app import create_app

application = create_app()

if __name__ == "__main__":
    application.run(host="0.0.0.0", port=5000)
