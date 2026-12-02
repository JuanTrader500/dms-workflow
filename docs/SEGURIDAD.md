# Seguridad y datos de salud — checklist de cierre (Fase 4)

> Alcance: MVP local/demo con Docker Compose. La revisión sigue los controles de
> ISO/IEC 27034 (seguridad de aplicaciones) e ISO/IEC 27002:2022 (controles de seguridad).
> Para producción real faltan TLS, SMTP real y endurecimiento de infraestructura.

## Controles implementados

| Control | Evidencia | Estado |
|---|---|---|
| RBAC por rol en API | `apps/core/permissions.py`, `tests/integration/test_rbac.py` | ✅ |
| JWT con expiración y refresh | `config/settings/base.py`, `apps/usuarios/api/auth_urls.py` | ✅ |
| Autorización en el frontend (defensa en profundidad) | `frontend/public/js/guard.js`, guardas por rol en cada pantalla | ✅ |
| Auditoría inmutable de escrituras | `apps/auditoria/models.py`, `services/registrar.py`, test de inmutabilidad | ✅ |
| Minimización de datos clínicos | Esquema Pydantic `extra="forbid"` y test `test_ia_sin_datos_clinicos.py` | ✅ |
| Documentos clínicos nunca se envían a IA | `DOCUMENTOS_EXTRAIBLES_IA`, `extraer_datos()` | ✅ |
| Sin contenido clínico en logs | Logs solo registran tipo de error y metadatos operativos | ✅ |
| Validación de MIME real y tamaño | `documentos/services/almacenamiento.py`, `filetype`, `MAX_UPLOAD_MB` | ✅ |
| Destrucción no recuperable de documentos clínicos | `destruir_documentos_clinicos()` + `POST /incapacidades/{id}/archivar/` | ✅ |
| Hash SHA-256 de documentos | `DocumentoSoporte.hash_sha256` | ✅ |
| Secretos fuera del repositorio | `.env` en `.gitignore`; `.env.example` solo placeholders | ✅ |
| Rechazo de `SECRET_KEY` insegura en producción | `config/settings/prod.py` | ✅ |
| Cabeceras de seguridad | Nginx (`nosniff`, `DENY`, `Referrer-Policy`) y `prod.py` | ✅ |
| Límite de subida en el proxy | `frontend/nginx.conf` (`client_max_body_size 12m`) | ✅ |
| Endpoint de salud | `GET /api/v1/salud/` | ✅ |
| Tareas asíncronas idempotentes | Jobs con `get_or_create`/restricciones únicas | ✅ |

## Pendientes de infraestructura para producción

| Riesgo | Mitigación antes de producción |
|---|---|
| HTTP en la demo local | Terminar TLS 1.2+ en el proxy y activar `SECURE_PROXY_SSL_HEADER` |
| HSTS/redirección SSL desactivados en local | Activar `SECURE_HSTS_SECONDS` y `SECURE_SSL_REDIRECT` solo con HTTPS validado |
| Correo en consola | Configurar SMTP real (`EMAIL_BACKEND`, host, credenciales) |
| IA fake en demo | Configurar `IA_PROVEEDOR=gemini` y `GEMINI_API_KEY`; mantener `FakeExtractor` para demo |
| Contenedores como root | Ejecutar backend/frontend con usuario no privilegiado y volumen con permisos mínimos |
| Backups | Programar respaldo de `pgdata` y `storage/`; probar restauración |
| Dependencias | Ejecutar `pip-audit`/Dependabot en el CI y fijar versiones |

## Recomendaciones operativas

- Rotar `DJANGO_SECRET_KEY`, `DEMO_PASSWORD` y credenciales de base antes de una exposición pública.
- No usar `SEED_DEMO=1` en producción.
- Revisar `docs/OPERACION.md` para el runbook de arranque, backups y jobs.
