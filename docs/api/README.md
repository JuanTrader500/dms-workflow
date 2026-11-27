# API

Base: `/api/v1/`. Documentación interactiva: `/api/docs/`. Esquema: `/api/schema/`.

Todas las rutas requieren `Authorization: Bearer <access>` salvo `auth/login/`, `auth/refresh/` y `salud/`.
El rol se valida con `TienePermisoRol` (RF-025).

## Autenticación y usuarios

| Método | Ruta | Descripción |
|---|---|---|
| POST | `auth/login/` | JWT (access + refresh) |
| POST | `auth/refresh/` | Renueva el access token |
| GET | `auth/me/` | Perfil y rol del usuario |
| GET | `colaboradores/?q=` | Búsqueda de colaboradores activos (RF-001) |

## Casos y checklist

| Método | Ruta | Descripción |
|---|---|---|
| GET/POST | `incapacidades/` | Listado con filtros (`estado`, `tipo_caso`, `entidad`) y registro (RF-001) |
| GET | `incapacidades/{id}/` | Detalle con checklist |
| POST | `incapacidades/{id}/validar-completitud/` | Recalcula completitud documental (RF-004) |
| POST | `incapacidades/{id}/asociar-entidad/` | Asocia EPS/ARL y calcula plazo (RF-009) |
| POST | `incapacidades/{id}/transicion/` | Cambio de estado validado (RF-011) |
| GET/POST | `incapacidades/{id}/reconocimiento/` | Desglose económico (RF-017) |
| GET | `incapacidades/resumen/` | Conteos por estado y alertas abiertas |
| GET/PATCH | `alertas/` | Alertas de plazo (RF-013/014) |
| GET/POST | `config/reglas-documentales/` | Reglas documentales por tipo (RN-004) |

## Documentos e IA

| Método | Ruta | Descripción |
|---|---|---|
| GET/POST | `documentos/` | Listado y carga multipart (`archivo`, `incapacidad`, `tipo_documento`) |
| POST | `documentos/{id}/extraer/` | Extracción estructurada (RF-007) |
| GET | `datos-extraidos/` | Datos operativos extraídos (sin contenido clínico) |
| POST | `datos-extraidos/{id}/resolver-discrepancia/` | Resolución humana (RF-008) |
| GET | `ia/estado/` | Proveedor, disponibilidad y cupo diario (RNF-007) |

## Entidades y radicación

| Método | Ruta | Descripción |
|---|---|---|
| GET/POST | `entidades/` | EPS/ARL |
| GET/POST | `config/plazos/` | Plazos de transcripción editables |
| GET/POST | `radicaciones/` | Radicación con evidencia (RF-010) |
| POST | `radicaciones/{id}/respuesta/` | Respuesta de la entidad (RF-011) |

## Cobro, conciliación y reportes

| Método | Ruta | Descripción |
|---|---|---|
| GET/POST | `reconocimientos/` | Reconocimiento económico persistido |
| GET/POST | `seguimientos-cobro/` | Seguimiento (Should) |
| GET/POST | `requerimientos-cobro/` | Cobro persuasivo (Post-MVP) |
| GET/POST | `conciliaciones/` | Conciliación contable (Should) |
| GET/POST | `reportes-ausentismo/` | Reporte mensual (Should) |

## Notificaciones, auditoría y configuración

| Método | Ruta | Descripción |
|---|---|---|
| GET | `notificaciones/` | Solo las del usuario autenticado |
| POST | `notificaciones/{id}/leer/` | Marca como leída |
| GET | `auditoria/` | Bitácora inmutable (RF-024) |
| GET | `config/parametros/` | Parámetros del sistema (RNF-008) |
| GET | `config/reconocimiento/` | Tramos editables |
| GET | `salud/` | Healthcheck sin autenticación |

## Regenerar el esquema

```bash
cd backend
python manage.py spectacular --file /tmp/schema.yml --validate
```

Las notas de este archivo se mantienen a mano; el contrato ejecutable es el esquema OpenAPI.
