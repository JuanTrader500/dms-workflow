# Operación — runbook del MVP

## Arranque y parada

```bash
cp .env.example .env          # primera vez; ajustar claves
docker compose up --build -d
docker compose ps
docker compose logs -f backend
docker compose down
```

Servicios: `db` (PostgreSQL 16), `backend` (Django + Gunicorn) y `frontend` (Nginx).

## Datos y migraciones

```bash
# Migraciones y semillas (el entrypoint ya lo hace al arrancar)
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py cargar_semillas

# Datos ficticios para demo (5 casos, alertas, reporte y conciliación)
docker compose exec backend python manage.py cargar_demo_mvp
docker compose exec backend python manage.py cargar_demo_mvp --force
```

Las semillas son idempotentes. No inventar parámetros: la configuración editable vive en
`/config/parametros/`, `/config/plazos/` y `/config/reconocimiento/`.

## Jobs programados

`runscheduler` corre en segundo plano dentro del contenedor backend (America/Bogota):

| Hora | Job | Servicio |
|---|---|---|
| 07:00 | `alertas_transcripcion` | `incapacidades.services.alertas` |
| 07:10 | `alertas_umbral_dias` | `incapacidades.services.alertas` + rehabilitación |
| 07:20 | `plazo_subsanacion` | `incapacidades.services.subsanacion` |
| 07:30 | `escalamiento_cartera` | `cobro.services.escalamiento` |
| Día 1, 06:00 | `reporte_ausentismo` | `reportes.services.ausentismo` |

Ejecutar manualmente (útil en demo):

```bash
docker compose exec backend python manage.py shell -c "from apps.scheduler import jobs; jobs.alertas_transcripcion(); jobs.alertas_umbral_dias(); jobs.reporte_ausentismo()"
```

## Salud y diagnóstico

```bash
curl -s http://localhost:8080/api/v1/salud/
docker compose exec backend python manage.py check
docker compose logs --tail=200 backend
```

### Si la UI se queda cargando

- El backend usa Gunicorn `gthread` (3 workers × 4 hilos) para que una extracción de Gemini no bloquee el registro o la consulta de casos.
- Revisa `docker compose logs --tail=200 backend` y busca `Fallo Gemini`, `timeout` o errores 400/404.
- Si el navegador conserva JS/CSS viejo, recarga con `Ctrl + F5`; Nginx ya envía `no-cache` para esos recursos.
- El cliente tiene un timeout de 60 segundos y muestra un error en lugar de quedar cargando indefinidamente.

## Backups

- PostgreSQL: volumen `pgdata`. `docker compose exec db pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" > respaldo.sql`.
- Archivos: volumen local `./storage`. Copiar con `rsync` o `tar` y proteger con permisos mínimos.
- Restauración: probar en una base limpia antes de confiar en el respaldo.

## Prueba de carga ligera (T-42)

```bash
cd backend
rm -f db.sqlite3
python manage.py migrate
python ../scripts/carga_ligera.py
```

El script crea 50 casos y mide 10 usuarios contra `/incapacidades/resumen/`. Salida de referencia
en SQLite local (equipo de desarrollo): media 1,00 ms, p95 1,29 ms, degradación 0,0 %. La demo
local no es un entorno de capacidad; repetir en el entorno de despliegue antes de una exposición.

## Recrear entorno desde cero

```bash
docker compose down -v          # borra también el volumen PostgreSQL
docker compose up --build -d
docker compose exec backend python manage.py cargar_demo_mvp
```

## Correo y notificaciones

Por defecto `EMAIL_BACKEND=console`: los correos se imprimen en `docker compose logs backend`.
Para SMTP real configurar en `.env`:

```dotenv
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.ejemplo.com
EMAIL_PORT=587
EMAIL_USER=...
EMAIL_PASSWORD=...
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=dms-workflow@ejemplo.com
```
