# Render / Railway / Heroku style process definition.
# One worker keeps the memory footprint inside a free 512 MB instance; threads
# handle concurrent requests. Increase --workers only on a paid plan.
web: gunicorn "backend:create_app()" --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60 --access-logfile -
