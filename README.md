# DMS Workflow — Disability Management System Workflow

Sistema de gestión de incapacidades y licencias (Técnicas de Modelado de Software — UTP).
Monolito estructurado: **Django + DRF**, **PostgreSQL**, frontend **HTML/CSS/JS**, **Docker Compose** (3 servicios) y módulo de IA con **Gemini**.

## Estado del proyecto

- **Fases 0, 1, 2 y 3 completas** (tags `v0.3-fase0`, `v0.3-nucleo` y `v0.3-mvp`): contratos, servicios A–H, flujo crítico, RF *Should*, configuración editable y pantallas de gestión.
- **Verificación:** 130 pruebas verdes (incluye e2e del flujo crítico y pruebas de Fase 3), `ruff`/`black` limpios, migraciones al día, OpenAPI sin errores y flujo completo probado por HTTP con Docker.
- **Demo:** datos ficticios en un comando (`cargar_demo_mvp`) y guion guiado en [`GUION_DEMO.md`](GUION_DEMO.md).
- **Documentación:** plan y pendientes en [`docs/PLAN_TRABAJO_FASES.md`](docs/PLAN_TRABAJO_FASES.md); acta de cierre en [`docs/CIERRE_MVP.md`](docs/CIERRE_MVP.md); operación en [`docs/OPERACION.md`](docs/OPERACION.md); seguridad en [`docs/SEGURIDAD.md`](docs/SEGURIDAD.md); contratos en [`docs/CONTRATOS.md`](docs/CONTRATOS.md).


## Arranque rápido

```bash
cp .env.example .env          # editar contraseñas; GEMINI_API_KEY si IA_PROVEEDOR=gemini
docker compose up --build -d
docker compose exec backend python manage.py cargar_demo_mvp   # datos para la demo
```

- Aplicación: http://localhost:8080
- Documentación de la API (Swagger): http://localhost:8080/api/docs/
- Usuario principal de demo: `demo` / `Demo2026!`; superusuario: `admin` / `Admin2026!` (ver [`GUION_DEMO.md`](GUION_DEMO.md), sección 2.1).
- Usuarios sembrados (si `SEED_DEMO=1`): uno por rol (`auxiliar_admin_personal`, `colaborador`, `lider`, `cartera`, `juridica`, `contabilidad`, `gestion_documental`) con la clave `DEMO_PASSWORD`.

## Desarrollo local sin Docker

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py migrate && python manage.py cargar_semillas
python manage.py runserver
pytest
```

Sin `POSTGRES_HOST` se usa SQLite y `IA_PROVEEDOR=fake` (modo desarrollo).

## Estructura

```

backend/     Django (apps por módulo del dominio) + tests
frontend/    HTML/CSS/JS servido por Nginx
docs/        diagramas Mermaid, SRS y API
storage/     volumen de archivos subidos (no versionado)
```

## Nota sobre el stack
El SRS v1.0 y el diagrama de secuencia nombran "Backend FastAPI". El equipo adoptó **Django/DRF**; el modelo de dominio y los requisitos no cambian.

## Seguridad y datos de salud
- La IA nunca extrae ni guarda diagnóstico/CIE (Ley 1581 de 2012).
- Los archivos subidos viven en `storage/` (no versionar). Documentos de ejemplo: solo ficticios.
- Producción: terminar TLS 1.2+ en el proxy y usar volumen cifrado.
