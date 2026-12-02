# Acta de cierre del MVP — Fases 0 a 4

**Fecha:** 01/12/2026 · **Rama:** `develop` · **Tags:** `v0.3-fase0`, `v0.3-nucleo`, `v0.3-mvp`

## 1. Alcance entregado

| Fase | Entregable | Estado |
|---|---|---|
| 0 | Contratos congelados, split de archivos, CI, CODEOWNERS, factories y baseline | ✅ |
| 1 | Servicios A–H, API y frontend del núcleo | ✅ |
| 2 | Detalle interactivo, panel IA, radicación/reconocimiento, e2e y demo | ✅ |
| 3 | Subsanación, rechazo, rehabilitación, cobro, reportes, conciliación, configuración y pantallas | ✅ |
| 4 | Carga, seguridad, operación, documentación y release | ✅ |
| Post-MVP | Cobro persuasivo/Cartera/Jurídica y archivo | ✅ (T-48 IA FURIPS queda como extensión) |

## 2. Verificación técnica

| Control | Resultado |
|---|---|
| `pytest` | **130 pruebas verdes** |
| `ruff check .` | Sin errores |
| `black --check .` | Sin cambios pendientes |
| `makemigrations --check --dry-run` | Sin migraciones pendientes |
| OpenAPI (`spectacular --validate`) | 0 errores, 2 warnings cosméticos de nombres de enum |
| Docker Compose | 3 servicios (`db`, `backend`, `frontend`) levantados |
| Flujo HTTP real | Registro → checklist → IA → `VALIDADA` → radicación → `TRANSCRITA` → reconocimiento → `PAGADA` |
| Fase 3 HTTP | Configuración, rehabilitación, conciliación, reporte, rechazo/resubsanación y archivo verificados |
| UI headless (Chrome) | Resumen, Casos, Detalle, Alertas, Cobro, Conciliación, Reportes y Configuración sin errores JavaScript |
| Carga ligera (T-42) | 50 casos / 10 usuarios: media 1,00 ms, p95 1,29 ms, degradación 0,0 % en SQLite local |

## 3. Seguridad

Checklist completo en [`SEGURIDAD.md`](SEGURIDAD.md). Controles clave:

- RBAC por rol y guardas de frontend.
- Auditoría inmutable por escritura.
- Minimización de datos clínicos y bloqueo de documentos clínicos hacia la IA.
- Validación de MIME real, tamaño máximo y hash SHA-256.
- Destrucción no recuperable de documentos clínicos al archivar.
- `SECRET_KEY` insegura rechazada en producción.
- Cabeceras de seguridad y límite de subida en Nginx.

Pendiente solo de infraestructura: TLS/HSTS, SMTP real, Gemini real y backups.

## 4. Operación y demo

- Arranque: `docker compose up --build -d`.
- Datos ficticios: `docker compose exec backend python manage.py cargar_demo_mvp`.
- Guion completo: [`DEMO.md`](DEMO.md) (14 pasos).
- Runbook: [`OPERACION.md`](OPERACION.md).

## 5. Conclusión

El MVP está **funcionalmente completo y demostrable en vivo** con datos ficticios,
sin dependencia de servicios externos (IA fake y correo en consola).
Para exposición pública solo falta configurar los servicios reales y el endurecimiento de infraestructura.
