"""SkillTrace application entry point.

Local development:
    python run.py

Production (WSGI, e.g. Render/Railway):
    gunicorn "backend:create_app()"
"""
import os

from dotenv import load_dotenv

# Load variables from .env before the app reads its configuration.
load_dotenv()

from backend import create_app  # noqa: E402  (import after load_dotenv)

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV", "development") != "production"
    # host="0.0.0.0" so the app is reachable from a container / preview proxy.
    app.run(host="0.0.0.0", port=port, debug=debug)
