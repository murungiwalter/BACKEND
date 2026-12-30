web: python manage.py migrate --noinput && gunicorn rainwatch.wsgi:application --bind 0.0.0.0:$PORT --access-logfile - --error-logfile -
