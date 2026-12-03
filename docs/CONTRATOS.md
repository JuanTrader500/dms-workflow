# Contratos congelados — `v0.3-fase0`

> Estos contratos se congelan al crear el tag `v0.3-fase0`.
> Cambiar una firma, un enum o una excepción requiere PR al dueño del contrato y aviso al equipo.
> La implementación puede completarse en Fase 1, pero **la firma no cambia**.

## 1. Identidad y RBAC

| Productor | Consumidor | Contrato | Archivo |
|---|---|---|---|
| `usuarios` | Todos | `Usuario.rol`, `Usuario.tiene_permiso(roles)` | `apps/usuarios/models.py` |
| `usuarios` | Todos | `Colaborador.identificacion` (único), `Colaborador.existe_y_activo()` | `apps/usuarios/models.py` |
| `core` | API | `TienePermisoRol` con `roles_lectura` / `roles_escritura` | `apps/core/permissions.py` |
| `core` | API | `manejador_excepciones`: `DominioError` → 4xx/5xx con `{"detalle": ...}` | `apps/core/exceptions.py` |

## 2. Auditoría

```python
registrar(*, usuario=None, accion: str, incapacidad=None, detalle: dict | None = None) -> AuditoriaGestion
```

- `usuario=None` significa **Sistema** (jobs).
- `detalle` nunca contiene datos clínicos ni contenido de documentos.

## 3. Máquina de estados

```python
cambiar_estado(incapacidad, nuevo_estado: str, usuario=None, motivo: str = "") -> None
```

- Único lugar donde se modifica `Incapacidad.estado`.
- Lanza `TransicionInvalida` (HTTP 409) si la transición no está en `TRANSICIONES`.

## 4. Registro y checklist (Frente A)

```python
registrar_incapacidad(
    *, colaborador_id: int, tipo_caso: str, fecha_inicio, canal: str,
    fecha_fin=None, fecha_expedicion=None, fecha_remision=None, usuario=None,
) -> Incapacidad
generar_checklist(incapacidad) -> ChecklistDocumental
vincular_documento(incapacidad, documento) -> None
validar_completitud(incapacidad, usuario=None) -> list[dict]  # [{"item": id, "tipo_requerido": str}]
```

- `ColaboradorNoEncontrado` si el colaborador no existe o está inactivo.
- `TipoCasoNoReconocido` si el tipo no tiene reglas documentales.
- `remision_tardia` se calcula (RN-003) pero **no bloquea** el registro.
- `validar_completitud`: incompleto → `DOC_INCOMPLETA`; completo → `completo=True`.

## 5. Documentos (Frente B)

```python
validar_archivo(archivo) -> str                     # MIME real detectado
guardar_documento(incapacidad, archivo, tipo_documento: str, usuario) -> DocumentoSoporte
etiquetar_tipo(documento, tipo_documento: str, usuario) -> None
destruir_documentos_clinicos(incapacidad, usuario) -> int  # post-MVP (RF-023)
```

- Solo PDF/JPG/PNG y ≤ `MAX_UPLOAD_MB`; si no, `DocumentoInvalido` (422).
- `DocumentoSoporte` expone `archivo`, `tipo_documento`, `es_clinico`, `hash_sha256`.
- Epicrisis e historia clínica se almacenan pero **nunca** se envían a la IA.

## 6. IA (Frente C)

```python
extraer_datos(documento, usuario=None) -> DatosExtraidos
evaluar_caso(incapacidad, usuario=None) -> str      # estado resultante
resolver_discrepancia(datos_extraidos, accion: str, valores: dict, usuario) -> None
registrar_uso() -> int
limite_excedido() -> bool
estado_ia() -> dict                                 # {proveedor, disponible, usados_hoy, limite}
```

- `extraer_datos` descarta campos no declarados y **no persiste la respuesta cruda**.
- `IAIndisponible` / `IARespuestaInvalida` → `VERIFICACION_MANUAL` sin perder datos.
- Confianza < `IA_UMBRAL_CONFIANZA` → `VERIFICACION_MANUAL`; discrepancias → `EN_REVISION` + caso bloqueado.
- `accion` ∈ {`corregir_registro`, `marcar_extraido_erroneo`}; ambas confirman manualmente.

## 7. Entidades y plazos (Frente D)

```python
calcular_fecha_limite(incapacidad) -> date
asociar_entidad(incapacidad, entidad, usuario) -> None
canal_transcripcion(entidad) -> str                 # "CORREO" | "PORTAL"
```

- Busca `PlazoTranscripcion(entidad, tipo_caso)` y luego `(entidad, tipo_caso=None)`.
- Sin plazo → `PlazoNoParametrizado`.

## 8. Radicación (Frente D)

```python
registrar_radicacion(incapacidad, fecha_radicacion, numero_radicado: str, evidencia, usuario) -> Radicacion
registrar_respuesta_entidad(radicacion, respuesta: str, usuario, causal: str = "") -> None
```

- Precondiciones: checklist completo y caso `VALIDADA`; si no, `CasoBloqueado` (409).
- `respuesta` ∈ {`ACEPTADA`, `PAGADA`, `RECHAZADA`} → `COBRADA`, `PAGADA`, `RECHAZADA`.

## 9. Reconocimiento económico (Frente E)

```python
obtener_tramos_configurados() -> tuple[Tramo, ...]
calcular_desglose(dias_incapacidad, ibc=None, tramos=TRAMOS_RN013) -> list[LineaDesglose]
guardar_reconocimiento(incapacidad, ibc=None, usuario=None) -> ReconocimientoEconomico
```

- Endpoint: `GET|POST /api/v1/incapacidades/{id}/reconocimiento/`.
- Los tramos se leen de `ParametroReconocimiento` (RNF-008); si no hay filas, RN-013.

## 10. Notificaciones (Frente H)

```python
notificar(destinatarios, mensaje: str, incapacidad=None, asunto: str = "DMS Workflow") -> int
```

- Crea `Notificacion` en sistema **siempre** y luego intenta correo (3 reintentos con backoff).
- Devuelve la cantidad de notificaciones en sistema creadas.
- Un fallo de correo no pierde la notificación en sistema.

## 11. Scheduler

```python
alertas_transcripcion() -> None
alertas_umbral_dias() -> None
plazo_subsanacion() -> None
reporte_ausentismo() -> None
escalamiento_cartera() -> None
```

- Cada job llama a un servicio de dominio; no contiene lógica de negocio.
- Todos son idempotentes y auditan como Sistema.

## 12. Archivos congelados

```text
backend/config/settings/{base,dev,prod}.py
backend/config/urls.py
backend/apps/core/{enums,exceptions,permissions,models}.py
backend/apps/core/services/parametros.py
backend/apps/incapacidades/services/estados.py
backend/apps/auditoria/{models.py,services/registrar.py}
backend/tests/{conftest.py,factories.py}
backend/{requirements*.txt,pytest.ini,pyproject.toml}
docker-compose.yml
backend/Dockerfile
frontend/Dockerfile
frontend/nginx.conf
Makefile
.env.example
frontend/public/js/{api,guard}.js
frontend/public/css/base.css
```

Si un frente necesita cambiar uno de estos archivos, abre un PR pequeño al dueño y espera el merge.

## 13. Contratos incorporados en Fase 3

```python
registrar_rechazo(incapacidad, causal: str, usuario) -> None
resubsanar(incapacidad, usuario) -> None
registrar_concepto(incapacidad, fecha_emision, resultado: str, usuario) -> ConceptoRehabilitacion
notificar_incumplimiento(incapacidad) -> None
registrar_seguimiento(incapacidad, estado: str, saldo, evidencia, usuario) -> SeguimientoCobro
registrar_requerimiento(incapacidad, fundamento_hecho, fundamento_derecho, usuario) -> RequerimientoCobro
escalar_a_cartera(hoy) -> int
escalar_a_juridica(escalamiento, usuario) -> None
registrar_decision_final(gestion, decision: str, usuario) -> None
cruzar_pagos(periodo: str, valores_consignados: list[dict], usuario) -> list[ConciliacionContable]
generar_reporte(periodo: str, usuario=None) -> ReporteAusentismo
enviar_a_sgsst(reporte) -> None
```

- `registrar_rechazo` exige causal y conserva la trazabilidad en auditoría.
- `resubsanar` deja el caso en `VALIDADA` si checklist e IA están completos; si no, en `DOC_INCOMPLETA`.
- `registrar_seguimiento` con `PAGADO` cierra el caso (`COBRADA` → `PAGADA`; desde `TRANSCRITA` pasa por `COBRADA`).
- `cruzar_pagos` crea una conciliación por consignación; las no identificadas notifican a Contabilidad.
- `generar_reporte` produce CSV sin datos clínicos; `enviar_a_sgsst` es idempotente.

Endpoints nuevos:

```text
POST   /incapacidades/{id}/rechazar/
POST   /incapacidades/{id}/resubsanar/
GET|POST /incapacidades/{id}/concepto-rehabilitacion/
POST   /incapacidades/{id}/archivar/
POST   /seguimientos-cobro/
POST   /requerimientos-cobro/
POST   /escalamientos-cartera/{id}/juridica/
POST   /gestiones-juridicas/{id}/decision/
GET|POST /conciliaciones/
GET|POST /reportes-ausentismo/
POST   /reportes-ausentismo/{id}/enviar/
GET    /reportes-ausentismo/{id}/contenido/
GET|PATCH /config/parametros/{id}/
GET|POST /config/reconocimiento/
PATCH|DELETE /config/reconocimiento/{id}/
```
