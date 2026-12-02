#!/bin/sh
set -e

echo "[entrypoint] Aplicando migraciones..."
python manage.py migrate --noinput

echo "[entrypoint] Cargando semillas (idempotente)..."
python manage.py cargar_semillas

echo "[entrypoint] Recolectando estáticos..."
python manage.py collectstatic --noinput

echo "[entrypoint] Iniciando planificador de alertas en segundo plano..."
python manage.py runscheduler &

echo "[entrypoint] Iniciando gunicorn..."
# gthread: las extracciones de Gemini no deben bloquear el resto de la interfaz.
exec gunicorn config.wsgi:application \
  --bind 0.0.0.0:8000 \
  --worker-class gthread \
  --workers 3 \
  --threads 4 \
  --timeout 120
