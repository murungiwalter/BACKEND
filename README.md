# Rain detector API

Django API for the Arduino Uno + ESP8266 rain detector. The project root is this `backend` directory so it can be deployed as its own GitHub repository.

## API

- `GET /api/status/` returns the latest reading and up to 8 recent readings.
- `POST /api/readings/` accepts JSON containing boolean `rain_detected`, `led_on`, and `buzzer_on`, plus `sensor_value` from 0 to 1023 or `null`.
- When `DEVICE_API_TOKEN` is configured, send it with the `X-Device-Token` header on `POST /api/readings/`.

## Deploy on Railway

1. Push this folder to the `murungiwalter/BACKEND` GitHub repository.
2. In Railway, create a project and deploy from that GitHub repository.
3. Add a PostgreSQL service to the Railway project. In the backend service's Variables, reference its connection string:

   ```text
   DATABASE_URL=${{Postgres.DATABASE_URL}}
   ```

   Alternatively, reference the separate PostgreSQL variables:

   ```text
   PGDATABASE=${{Postgres.PGDATABASE}}
   PGUSER=${{Postgres.PGUSER}}
   PGPASSWORD=${{Postgres.PGPASSWORD}}
   PGHOST=${{Postgres.PGHOST}}
   PGPORT=${{Postgres.PGPORT}}
   ```

   If your PostgreSQL service has a different name, replace `Postgres` with that service name. The app refuses to start on Railway without PostgreSQL configuration instead of silently using temporary SQLite.
4. Add these backend service variables:

   ```text
   DJANGO_SECRET_KEY=<a-long-random-secret>
   DJANGO_DEBUG=False
   DEVICE_API_TOKEN=<a-long-random-device-token>
   DJANGO_CORS_ALLOWED_ORIGINS=https://murungiwalter.github.io
   ```

   The GitHub Pages origin `https://murungiwalter.github.io` is allowed by default. If using another frontend origin, set `DJANGO_CORS_ALLOWED_ORIGINS` to the full origin including `https://`. Keep the device token private and send it only from the ESP8266. Railway's public domain is added to `ALLOWED_HOSTS` automatically.
5. Generate a public domain for the backend service in Railway's Networking settings. The start command runs `python manage.py migrate --noinput` before Gunicorn and checks `/api/status/` for health. If you override the start command in Railway's dashboard, use:

   ```bash
   python manage.py migrate --noinput && gunicorn rainwatch.wsgi:application --bind 0.0.0.0:$PORT --access-logfile - --error-logfile -
   ```
6. Configure the React frontend's `VITE_API_BASE_URL` to the generated backend URL, such as `https://your-backend.up.railway.app`.

SQLite is used only for local development. Railway deployments should use the PostgreSQL service so readings persist across deployments.

## Run locally

From the parent project directory in PowerShell:

```powershell
py -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
backend\.venv\Scripts\python.exe backend\manage.py migrate
backend\.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8001
```
