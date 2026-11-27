# Plan de trabajo por fases y frentes paralelos — DMS Workflow

> Documento operativo para trabajar en equipo con **ramas separadas y sin conflictos de merge**.
> Complementa a `.opencode/CONTEXTO_PROYECTO.md` y `.opencode/PLAN_DESARROLLO_MVP.md` (este último no se versiona porque `.opencode/` está en `.gitignore`; por eso este plan vive en `docs/`).
>
> **Regla de oro:** la **Fase 0 es la única fase estrictamente secuencial y bloqueante**. Nadie abre una rama de funcionalidad antes de que exista el tag `v0.3-fase0`. Las fases siguientes están diseñadas para ejecutarse en frentes paralelos con archivos de propiedad exclusiva.

---

## Estado de ejecución

**Última actualización:** 26/11/2026 · Rama de integración: `develop`.

| Fase | Estado | Evidencia |
|---|---|---|
| **Fase 0** | ✅ Ejecutada | Commit `17ac097`, merge `3e2fd3a`, tag **`v0.3-fase0`**. CI, CODEOWNERS, contratos en `docs/CONTRATOS.md`, split de archivos calientes, semillas por app, factories/fixtures y parámetros tipados. |
| **Fase 1** | ✅ Ejecutada | Ramas A–H mergeadas en `develop` (frentes A, B, C, D, E, F, G, H). 88 pruebas verdes, `ruff`/`black`/`makemigrations --check`/OpenAPI en verde y flujo completo verificado por HTTP con `docker compose`. |
| **Fase 2** | ⏳ Pendiente | Panel IA lado a lado, pantallas de detalle, e2e `T-41`, guion de demo y tag `v0.3-nucleo`. |
| **Fase 3** | 🟡 Parcial | Alertas de umbral y avisos de subsanación base ya existen; faltan rechazo, rehabilitación, seguimiento, reportes, conciliación y configuración editable. |
| **Fase 4** | ⏳ Pendiente | Carga, seguridad, documentación y release. |

**Desarrollado (Fase 0 + 1):**

- Registro de casos, checklist dinámico y validación de completitud.
- Carga de documentos con MIME real, SHA-256, etiquetado y destrucción clínica.
- Extracción IA orquestada, consistencia, bloqueo por discrepancia, resolución manual y cupo diario.
- Plazos por entidad, radicación con evidencia y respuesta de la entidad.
- Reconocimiento económico persistido con tramos editables.
- Notificación dual con reintentos y jobs idempotentes de alertas.
- Frontend: navegación común, login JWT, tablero, tabla de casos y registro en 3 pasos.
- Infraestructura de pruebas, CI, contratos congelados y documentación de API.

**Pendiente (detalle en §1.2):**

- Fase 2: detalle del caso, panel IA, radicación/reconocimiento en UI, banner de modo manual, e2e y demo.
- Fase 3: RF-005 completo, RF-012, RF-014/015, RF-016, RF-021, RF-022, RNF-008 y pantallas de gestión.
- Fase 4: carga, seguridad, documentación final y `v0.3-mvp`.
- Operación: publicar en GitHub, protección de ramas, Gemini real y SMTP real.

> Frentes de Fase 1: A registro/checklist, B documentos, C IA, D entidades/radicación, E reconocimiento, F frontend base, G QA/contrato, H notificaciones/scheduler. Los stubs restantes (`rechazo`, `rehabilitación`, `seguimiento`, `reportes`, `conciliación`) corresponden a Fase 3/Post-MVP.

---

## Índice

1. [Diagnóstico real del repositorio](#1-diagnóstico-real-del-repositorio)
2. [Principios para paralelizar sin conflictos](#2-principios-para-paralelizar-sin-conflictos)
3. [Vista general de fases](#3-vista-general-de-fases)
4. [Fase 0 — CRÍTICA: contratos, refactor y cimientos](#4-fase-0--crítica-contratos-refactor-y-cimientos)
5. [Fase 1 — Frentes paralelos del núcleo](#5-fase-1--frentes-paralelos-del-núcleo)
6. [Fase 2 — Integración del flujo crítico](#6-fase-2--integración-del-flujo-crítico)
7. [Fase 3 — Should en paralelo](#7-fase-3--should-en-paralelo)
8. [Fase 4 — Cierre y release](#8-fase-4--cierre-y-release)
9. [Post-MVP](#9-post-mvp)
10. [Matriz de propiedad de archivos](#10-matriz-de-propiedad-de-archivos)
11. [Protocolo de ramas, merges y migraciones](#11-protocolo-de-ramas-merges-y-migraciones)
12. [Asignación de equipos](#12-asignación-de-equipos)
13. [Backlog consolidado](#13-backlog-consolidado)
14. [Calidad: CI, DoR, DoD y checklist de PR](#14-calidad-ci-dor-dod-y-checklist-de-pr)
15. [Riesgos de la paralelización](#15-riesgos-de-la-paralelización)
16. [Primeros pasos accionables](#16-primeros-pasos-accionables)
17. [Apéndices: comandos y convenciones](#17-apéndices-comandos-y-convenciones)

---

## 1. Diagnóstico real del repositorio

### 1.1 Lo que ya está construido

| Área | Estado | Evidencia en el repo |
|---|---|---|
| Infraestructura | ✅ Lista y verificada | `docker-compose.yml` con exactamente 3 servicios; `docker compose up --build` levanta backend, frontend y PostgreSQL. `Makefile`, `.env.example`, `nginx.conf` |
| Configuración Django | ✅ Lista | `backend/config/settings/{base,dev,prod}.py`, `config/urls.py`, JWT, CORS, drf-spectacular, zona `America/Bogota` |
| Dominio: enums, excepciones y RBAC | ✅ Listos | `apps/core/enums.py`, `apps/core/exceptions.py`, `apps/core/permissions.py` |
| Modelos de todas las apps | ✅ Creados con migraciones | `usuarios`, `entidades`, `incapacidades`, `documentos`, `ia`, `radicacion`, `cobro`, `conciliacion`, `reportes`, `auditoria`, `notificaciones`, `core` |
| Auditoría inmutable | ✅ Implementada y probada | `apps/auditoria/models.py`, `services/registrar.py`, `tests/integration/test_auditoria_inmutable.py` |
| Máquina de estados | ✅ Implementada y probada | `apps/incapacidades/services/estados.py`, `tests/unit/test_estados.py` |
| Días hábiles (RN-005) | ✅ Implementado y probado | `apps/core/utils/dias_habiles.py`, `tests/unit/test_dias_habiles.py` |
| Registro y checklist (A) | ✅ Implementado | `incapacidades/services/{registro,checklist}.py`, API `POST /incapacidades/` y `validar-completitud/` |
| Documentos (B) | ✅ Implementado | `documentos/services/almacenamiento.py`: MIME real, tamaño, SHA-256, etiquetado, vínculo al checklist y destrucción clínica |
| IA (C) | ✅ Implementada | `ia/services/{extraccion,resolucion,uso}.py` + consistencia existente; fallback `VERIFICACION_MANUAL`, bloqueo por discrepancia y cupo diario |
| Entidades y plazos (D) | ✅ Implementado | `entidades/services/plazos.py`: plazo por entidad/tipo, `PlazoNoParametrizado`, canal por correo |
| Radicación (D) | ✅ Implementada | `radicacion/services/radicar.py`: precondiciones, evidencia, `TRANSCRITA` y respuesta de entidad |
| Reconocimiento económico (E) | ✅ Implementado | Persistencia `ReconocimientoEconomico`, tramos editables y endpoint `/incapacidades/{id}/reconocimiento/` |
| Notificaciones (H) | ✅ Implementadas | `notificaciones/services/enviar.py`: notificación en sistema + correo con 3 reintentos y backoff |
| Scheduler (H) | ✅ Jobs base conectados | `scheduler/jobs/*`: alertas de transcripción, umbrales y subsanación; jobs de Fase 3/post-MVP quedan como stub explícito |
| Parámetros tipados (RNF-008) | ✅ Implementados | `core/services/parametros.py` con caché de 5 min y `festivos()` |
| Autenticación y RBAC base | ✅ Listos | `usuarios/api/auth_urls.py`, `usuarios/api/views.py`, `core/permissions.py`, `tests/integration/test_rbac.py` |
| Semillas | ✅ Separadas por app | `apps/<app>/seeds.py` + comando orquestador `cargar_semillas.py` |
| Frontend: shell y núcleo (F) | ✅ Listo | `layout.js` (nav común), login JWT, tablero, tabla de casos con filtros y registro en 3 pasos; `js/caso/*` separado por panel |
| Pruebas | ✅ 88 verdes + 1 `skip` | 18 archivos de test: unitarios, integración, contrato A→E, documentos, IA, radicación, notificaciones y scheduler |
| CI/CD | ✅ Definido | `.github/workflows/ci.yml` (ruff, black, migraciones, OpenAPI, pytest), `CODEOWNERS` y plantilla de PR |


### 1.2 Lo que falta por desarrollar (a la fecha)

| Fase | Pendiente | Archivos / zonas clave | Criterio de cierre |
|---|---|---|---|
| **2** | **F2-01** Verificación integral de contratos A–H ya mergeados | `develop`; suite completa después de cada merge | Suite verde y contratos alineados |
| **2** | **F2-02** Panel de validación IA lado a lado (T-23) | `frontend/public/js/caso/ia.js`, `js/caso/index.js`, `caso_detalle.html` | Discrepancias resaltadas y botones de resolución |
| **2** | **F2-03** Pantallas de radicación y reconocimiento (T-33) | `js/caso/radicacion.js`, `js/caso/cobro.js` | Radicar con evidencia y ver desglose |
| **2** | **F2-04** Banner de modo manual y estado de IA | `js/caso/ia.js`, `GET /ia/estado/` | `IAIndisponible` visible sin perder datos |
| **2** | **F2-05** E2E del flujo crítico (T-41) | `tests/e2e/test_flujo_critico.py` (hoy en `skip`) | CA-01..CA-08 |
| **2** | **F2-06** Guion de demo técnico | `docs/DEMO.md` | 8 pasos reproducibles |
| **2** | **F2-07** Congelar `develop` y tag `v0.3-nucleo` | — | Demo interna aprobada |
| **3** | **RF-005** Subsanación completa y 2.º aviso | `incapacidades/services/subsanacion.py`, `api/views/checklist.py`, job `subsanacion.py` | Aviso 1 automático al detectar faltantes y aviso 2 al vencer |
| **3** | **RF-012** Rechazo y resubsanación | `incapacidades/services/rechazo.py`, `radicacion/services/radicar.py` | Causal persistida y resubsanación trazable |
| **3** | **RF-014/015** Umbrales y rehabilitación | `incapacidades/services/{alertas,rehabilitacion}.py`, `jobs/umbrales.py` | Alertas 90/120/150/180 y concepto de rehabilitación |
| **3** | **RF-016** Seguimiento semanal de cobro | `cobro/services/seguimiento.py`, `cobro/api/*` | Registro de seguimiento y plazo de 3 años |
| **3** | **RF-021** Reporte mensual de ausentismo | `reportes/services/ausentismo.py`, `jobs/reportes.py` | Reporte generado y enviado al SG-SST |
| **3** | **RF-022** Conciliación contable | `conciliacion/services/conciliar.py`, `conciliacion/api/*` | Cruce de pagos y pendientes por identificar |
| **3** | **RNF-008** Configuración editable desde UI | `core/api/views.py` (PUT/PATCH), `frontend/public/admin_config.*` | Editar plazos, tramos y umbrales sin redeploy |
| **3** | Pantallas restantes de gestión | `frontend/public/js/{alertas,cobro,conciliacion,reportes}.js` | Pantallas funcionales, no placeholders |
| **Post-MVP** | **RF-018/019/020** Cobro persuasivo, Cartera y Jurídica | `cobro/services/{persuasivo,escalamiento}.py` | Requerimientos y escalamiento |
| **Post-MVP** | **RF-023** Archivo y destrucción no recuperable | `documentos/services/almacenamiento.py` (destrucción ya lista), flujo de archivo | Caso `ARCHIVADA` con documentos clínicos destruidos |
| **4** | **T-42..T-45** Carga, seguridad, documentación y release | `docs/`, `tests/e2e/`, infraestructura | Tag `v0.3-mvp` y demo ≤ 10 min |

**Pendientes de operación (no de código):**

- Configurar la **protección de ramas** `main`/`develop` y los usuarios reales de `CODEOWNERS` en GitHub.
- **Publicar** las ramas/tags en el remoto y ejecutar el CI por primera vez (hoy solo existe localmente).
- Configurar **Gemini real** (`IA_PROVEEDOR=gemini` + `GEMINI_API_KEY`): hoy la demo usa `FakeExtractor`.
- Configurar **SMTP real**: hoy el correo se imprime en consola (`EMAIL_BACKEND=console`).
- Terminar TLS en el proxy para producción (RNF-001).


### 1.3 Conclusión del diagnóstico

El repositorio **ya tiene implementado el núcleo del MVP**:

1. **Contratos cerrados y archivos partidos** (Fase 0, tag `v0.3-fase0`).
2. **Servicios de negocio A–H implementados** y conectados a la API (Fase 1).
3. **Frontend del núcleo** (login, tablero, casos y registro) consumiendo APIs reales.
4. **Suite de 88 pruebas verdes** + verificación del flujo completo por HTTP con Docker.

El trabajo restante ya no es “construir el esqueleto”, sino **integrar la UI del detalle**, completar los RF *Should* de Fase 3 y cerrar seguridad/carga/documentación en Fase 4. El riesgo de conflictos en archivos compartidos ya se mitigó con el split de Fase 0.


---

## 2. Principios para paralelizar sin conflictos

Estas reglas son obligatorias para todo el equipo:

1. **Contrato primero, implementación después.** Las firmas de servicios, los enums, las excepciones y los esquemas se congelan en Fase 0. Cambiar un contrato requiere PR al dueño del contrato y aviso al equipo.
2. **Un dueño por archivo, por app y por fase.** Si dos frentes necesitan el mismo archivo, **no lo editan ambos**: uno espera al merge del otro o solicita el cambio al dueño.
3. **Partir antes de paralelizar.** Los archivos "calientes" se convierten en paquetes con un archivo por responsabilidad durante la Fase 0 (ver §4.5). Así cada frente edita archivos distintos.
4. **Una migración, un dueño.** Solo el dueño de la app ejecuta `makemigrations`. Nunca se edita una migración ya mergeada.
5. **Ramas cortas y rebase diario.** Una rama por persona/frente, vida máxima de 3–5 días, rebase sobre `develop` antes de cada push.
6. **Orden de merge fijo.** El integrador mergea en el orden definido en §5.4, no en el orden en que llegan los PR.
7. **Fakes y flags para desbloquear.** IA puede avanzar con `FakeExtractor`; frontend puede avanzar con JSON de ejemplo; nadie espera a que otro termine para empezar.
8. **Pruebas por dueño.** Cada frente crea sus propios archivos `test_*.py`. Nadie edita tests de otro frente.
9. **Un integrador por fase.** En Fase 2 hay un único responsable de merges y de resolver contratos.
10. **CODEOWNERS + CI como red de seguridad.** GitHub bloquea merges sin revisión del dueño y el CI bloquea migraciones faltantes, lint o tests rojos.

---

## 3. Vista general de fases

| Fase | Criticidad | Paralelismo | Objetivo | Salida | Estado |
|---|---|---|---|---|---|
| **Fase 0** | 🔴 **CRÍTICA / bloqueante** | **Secuencial (1 rama)** | Contratos congelados, archivos calientes partidos, CI, factories, baseline | Tag `v0.3-fase0` | ✅ Completada |
| **Fase 1** | 🟠 Alta | **6–8 frentes** | Núcleo: registro, documentos, IA, radicación, cobro, frontend base, QA | Flujo crítico implementado por partes | ✅ Completada |
| **Fase 2** | 🔴 **Crítica de integración** | **Limitado (2 ramas)** | Unir frentes, panel IA, e2e del flujo crítico | Demo del flujo crítico funcionando | ⏳ Pendiente |
| **Fase 3** | 🟡 Media | **5–6 frentes** | RF Should: subsanación, rechazo, umbrales, cobro, reportes, conciliación, configuración | Ciclo completo | 🟡 Parcial |
| **Fase 4** | 🟠 Alta | **Secuencial + revisión** | Seguridad, carga, documentación, demo, release | Tag `v0.3-mvp` | ⏳ Pendiente |

```mermaid
flowchart LR
    F0["Fase 0 — CRÍTICA<br/>Contratos + refactor<br/>1 sola rama"] --> A["F1-A<br/>Registro y checklist"]
    F0 --> B["F1-B<br/>Documentos"]
    F0 --> C["F1-C<br/>IA"]
    F0 --> D["F1-D<br/>Entidades y radicación"]
    F0 --> E["F1-E<br/>Cobro"]
    F0 --> F["F1-F<br/>Frontend base"]
    F0 --> G["F1-G<br/>QA / CI"]
    F0 --> H["F1-H<br/>Notificaciones y scheduler"]

    A --> F2["Fase 2 — INTEGRACIÓN<br/>Flujo crítico + panel IA + e2e"]
    B --> F2
    C --> F2
    D --> F2
    E --> F2
    F --> F2
    G --> F2
    H --> F2

    F2 --> F3["Fase 3 — Should<br/>5-6 frentes paralelos"]
    F3 --> F4["Fase 4 — Cierre<br/>Seguridad, carga, docs, release"]
```

**Por qué la Fase 0 es la más crítica:** si se salta, los frentes de Fase 1 chocarán en los mismos 12 archivos compartidos y el equipo gastará más tiempo resolviendo conflictos que escribiendo código. La Fase 0 cuesta ~3–4 días; saltarla cuesta ~1–2 semanas en Fase 2.

---

## 4. Fase 0 — CRÍTICA: contratos, refactor y cimientos

### 4.1 Objetivo

Dejar el repositorio en un estado **estable, probado y "paralelizable"**: cada frente futuro debe poder trabajar sin tocar los archivos de otro.

### 4.2 Reglas de la fase

- **Una sola rama:** `fase0/contratos-y-refactor`.
- **Todo el equipo trabaja junto** (pair/mob) o con un líder que mergea.
- **No se abre ninguna rama `feat/*` hasta el tag `v0.3-fase0`.**
- **No se agregan funcionalidades nuevas**: solo contratos, refactor, CI y verificación.

### 4.3 Tareas de la Fase 0

| ID | Tarea | Dueño sugerido | Estimación | Entregable | Estado |
|---|---|---|---|---|---|
| **F0-01** | Crear CI (`.github/workflows/ci.yml`): `ruff`, `black --check`, `pytest`, `makemigrations --check --dry-run` | QA/DevOps | 0.5 d | CI verde en `develop` | ✅ Archivo creado y validado localmente; ⏳ falta ejecutarlo en GitHub |
| **F0-02** | Crear `CODEOWNERS`, plantilla de PR y protección de `main`/`develop` | Líder técnico | 0.5 d | Merge bloqueado sin revisión | ✅ `CODEOWNERS` + plantilla; ⏳ protección de ramas en GitHub |
| **F0-03** | Partir archivos calientes en paquetes (§4.5) | Líder + backend | 1 d | Archivos con dueño único | ✅ Completado |
| **F0-04** | Congelar contratos: enums, excepciones, firmas de servicios, esquema OpenAPI (§4.6) | Líder técnico | 0.5 d | `docs/CONTRATOS.md` + tag | ✅ Completado (`docs/CONTRATOS.md`) |
| **F0-05** | Implementar `core/services/parametros.py` (T-05) y la interfaz de notificaciones | Backend core | 0.5 d | Parámetros tipados + `notificar()` | ✅ Completado |
| **F0-06** | Crear infraestructura de pruebas: `tests/factories.py`, fixtures por app, fixture `FakeExtractor`, documentos ficticios | QA | 1 d | Factories y fixtures reutilizables | ✅ Completado |
| **F0-07** | Separar semillas por app (`apps/<app>/seeds.py`) y dejar el comando como orquestador | Backend core | 0.5 d | Sin conflictos en `cargar_semillas.py` | ✅ Completado |
| **F0-08** | Verificación de baseline: `docker compose up --build`, migraciones, semillas, `pytest`, schema OpenAPI | Todos | 0.5 d | Checklist firmado | ✅ Completado (3 servicios + flujo HTTP) |
| **F0-09** | Crear tag `v0.3-fase0` y publicar la lista de archivos congelados | Líder | 0.1 d | Tag + aviso al equipo | ✅ Tag creado |

> Las tareas T-01 a T-09 del plan MVP ya están en gran parte cubiertas por el scaffold. En Fase 0 se **verifican**, no se rehacen.

### 4.4 Criterio de salida de la Fase 0

- [x] `docker compose up --build` levanta exactamente 3 servicios.
- [x] `python manage.py migrate` y `python manage.py cargar_semillas` corren sin errores (idempotente).
- [x] `pytest` pasa (88 pruebas verdes + 1 `skip` de Fase 2).
- [x] `ruff check .` y `black --check .` pasan.
- [x] `python manage.py makemigrations --check --dry-run` no detecta cambios.
- [x] `/api/docs/` genera el esquema OpenAPI (0 errores).
- [ ] `CODEOWNERS` y CI activos en GitHub → archivos creados; falta publicar y proteger ramas.
- [x] Tag `v0.3-fase0` creado.
- [x] Lista de archivos congelados publicada (`docs/CONTRATOS.md`).

### 4.5 Refactor de archivos calientes (lo más importante de la fase)

Estos archivos hoy concentran responsabilidades de varios frentes. Se parten **antes** de abrir ramas:

| Archivo actual | Nuevo paquete | Dueño futuro |
|---|---|---|
| `backend/apps/incapacidades/models.py` | `models/__init__.py`, `models/incapacidad.py`, `models/checklist.py`, `models/alertas.py`, `models/rehabilitacion.py` | Un archivo por frente |
| `backend/apps/incapacidades/api/views.py` | `api/views/__init__.py`, `api/views/incapacidades.py`, `api/views/checklist.py`, `api/views/estados.py`, `api/views/alertas.py` | Frente A / D |
| `backend/apps/incapacidades/api/serializers.py` | `api/serializers/__init__.py`, `api/serializers/incapacidad.py`, `api/serializers/checklist.py`, `api/serializers/alerta.py` | Frente A / D |
| `backend/apps/scheduler/jobs.py` | `jobs/__init__.py`, `jobs/transcripcion.py`, `jobs/umbrales.py`, `jobs/subsanacion.py`, `jobs/reportes.py`, `jobs/escalamiento.py` | Frente H |
| `backend/apps/core/management/commands/cargar_semillas.py` | `apps/<app>/seeds.py` + comando orquestador | Fase 0 / core |
| `backend/tests/conftest.py` | `tests/conftest.py` mínimo + `tests/factories.py` + `tests/<app>/conftest.py` | QA |
| `frontend/public/js/caso_detalle.js` | `js/caso/index.js` (orquestador), `js/caso/checklist.js`, `js/caso/documentos.js`, `js/caso/ia.js`, `js/caso/radicacion.js`, `js/caso/cobro.js` | Frente F / C / D / E |
| `frontend/public/*.html` (nav duplicado) | `js/layout.js` que inyecta la navegación común | Frente F |

**Regla:** el refactor **no cambia comportamiento ni firmas públicas**. Solo mueve código y ajusta imports. Se hace con tests verdes antes y después.

### 4.6 Contratos que se congelan en Fase 0

Estos son los acuerdos entre apps. Cualquier cambio posterior requiere PR al dueño y aviso en el canal del equipo.

| Productor | Consumidor | Contrato congelado | Archivo |
|---|---|---|---|
| `usuarios` | Todos | `Usuario.rol`, `Colaborador.identificacion`, RBAC `TienePermisoRol` | `usuarios/models.py`, `core/permissions.py` |
| `auditoria` | Todos | `registrar(usuario=, accion=, incapacidad=, detalle=)` | `auditoria/services/registrar.py` |
| `incapacidades` | Todos | `cambiar_estado(incapacidad, nuevo_estado, usuario, motivo)` | `incapacidades/services/estados.py` |
| `incapacidades` | `documentos` | `vincular_documento(incapacidad, documento)` | `incapacidades/services/checklist.py` |
| `documentos` | `ia` | `DocumentoSoporte` con `archivo`, `tipo_documento`, `es_clinico`, `hash_sha256` | `documentos/models.py` |
| `ia` | `documentos` / `incapacidades` | `extraer_datos(documento, usuario) -> DatosExtraidos` | `ia/services/extraccion.py` |
| `ia` | API | `comparar(DatosRegistrados, DatosIA)`, `decidir_estado(...)` | `ia/services/consistencia.py` |
| `entidades` | `incapacidades` | `asociar_entidad(incapacidad, entidad, usuario)`, `calcular_fecha_limite(incapacidad)` | `entidades/services/plazos.py` |
| `radicacion` | `incapacidades` | `registrar_radicacion(...)`, `registrar_respuesta_entidad(...)` | `radicacion/services/radicar.py` |
| `cobro` | `core` | `obtener_tramos_configurados()`, `calcular_desglose(...)` | `cobro/services/reconocimiento.py` |
| `notificaciones` | Todos | `notificar(destinatarios, mensaje, incapacidad=None, asunto="DMS Workflow") -> int` | `notificaciones/services/enviar.py` |
| `scheduler` | Servicios | Cada job llama a un servicio de dominio; el job no contiene lógica de negocio | `scheduler/jobs/*` |

### 4.7 Lista de archivos congelados después del tag

Estos archivos **no se tocan** en Fase 1 sin PR aprobado por el líder:

```text
backend/config/settings/base.py
backend/config/settings/dev.py
backend/config/settings/prod.py
backend/config/urls.py
backend/apps/core/enums.py
backend/apps/core/exceptions.py
backend/apps/core/permissions.py
backend/apps/core/models.py
backend/apps/incapacidades/services/estados.py
backend/apps/auditoria/models.py
backend/apps/auditoria/services/registrar.py
backend/tests/conftest.py
backend/requirements.txt
backend/requirements-dev.txt
backend/pytest.ini
backend/pyproject.toml
docker-compose.yml
backend/Dockerfile
frontend/Dockerfile
frontend/nginx.conf
Makefile
.env.example
frontend/public/js/api.js
frontend/public/js/guard.js
frontend/public/css/base.css
```

> Si un frente necesita cambiar uno de estos archivos, **no lo hace directamente**: abre un issue/PR pequeño al dueño y espera el merge. Es más barato esperar 1 hora que resolver un conflicto en 6 ramas.

---

## 5. Fase 1 — Frentes paralelos del núcleo

### 5.1 Matriz de frentes

| Frente | Objetivo | RF | Rama | Archivos de propiedad exclusiva | Depende de | Riesgo de conflicto | Estado |
|---|---|---|---|---|---|---|---|
| **A** | Registro y checklist | RF-001, 002, 004 | `feat/RF-001-002-registro-checklist` | `incapacidades/services/{registro,checklist}.py`, `api/views/incapacidades.py`, `api/views/checklist.py`, serializers de esos recursos, tests propios | Fase 0 | 🟢 Bajo (tras split) | ✅ Mergeado |
| **B** | Documentos y etiquetado | RF-003, 006 | `feat/RF-003-006-documentos` | `documentos/services/almacenamiento.py`, `documentos/api/*`, tests propios | Contrato de A | 🟢 Bajo | ✅ Mergeado |
| **C** | IA: extracción, consistencia, resolución, uso | RF-007, 008; RNF-001/007 | `feat/RF-007-008-ia` | `ia/services/{extraccion,resolucion,uso}.py`, `ia/api/*`, `ia/gemini_client.py`, `ia/schemas.py`, `ia/prompts.py`, tests propios | Contrato de B; puede usar `FakeExtractor` | 🟢 Bajo | ✅ Mergeado |
| **D** | Entidades, plazos, radicación y estados | RF-009, 010, 011 | `feat/RF-009-011-radicacion` | `entidades/services/plazos.py`, `entidades/api/*`, `radicacion/services/radicar.py`, `radicacion/api/*`, `incapacidades/api/views/estados.py`, tests propios | A y C (para `VALIDADA`) | 🟠 Medio (usa `estados.py` congelado) | ✅ Mergeado |
| **E** | Reconocimiento económico y cobro base | RF-017 | `feat/RF-017-reconocimiento` | `cobro/services/reconocimiento.py` (persistencia), `cobro/api/*`, tests propios | Modelo de `cobro` | 🟢 Bajo | ✅ Mergeado |
| **F** | Frontend base | RF-001..004 (UI) | `feat/frontend-base` | `index.html`, `dashboard.html`, `casos.html`, `caso_nuevo.html`, `js/{login,dashboard,casos,caso_nuevo}.js`, CSS de página | APIs de A/B (puede usar mocks) | 🟠 Medio (`caso_detalle` se reserva para Fase 2) | ✅ Mergeado |
| **G** | QA, CI y e2e | Transversal | `chore/qa-ci` | `.github/workflows/`, `tests/e2e/*`, `tests/factories.py`, `tests/<app>/conftest.py`, `docs/api/README.md` | Fase 0 | 🟢 Bajo | ✅ Mergeado (e2e queda para Fase 2) |
| **H** | Notificaciones y scheduler | RF-013, RNF-002 | `feat/RF-013-notificaciones-scheduler` | `notificaciones/services/enviar.py`, `notificaciones/api/*`, `scheduler/jobs/*`, tests propios | Contratos de A/D | 🟠 Medio (jobs únicos por archivo) | ✅ Mergeado |

### 5.2 Detalle por frente

#### Frente A — Registro y checklist

- **Tareas:** T-10 (`registrar_incapacidad`, `generar_checklist`), T-13 (`validar_completitud`), T-14 parcial (formulario de registro).
- **Implementa:**
  - Validar colaborador activo y lanzar `ColaboradorNoEncontrado`.
  - Calcular `remision_tardia` (RN-003) sin bloquear.
  - Crear `Incapacidad` en `REGISTRADA` y checklist desde `ReglaDocumental` (RN-004).
  - `validar_completitud`: marcar `DOC_INCOMPLETA` si faltan ítems.
  - Auditar cada escritura con `registrar(...)`.
- **Pruebas:** colaborador inexistente, remisión tardía, checklist por tipo, tipo sin reglas, completitud.
- **Criterio de aceptación:** CA-01 y parte de CA-02.

#### Frente B — Documentos

- **Tareas:** T-12 (`validar_archivo`, `guardar_documento`), T-19 (`etiquetar_tipo`).
- **Implementa:**
  - Validar tamaño y MIME real con `filetype` (no extensión).
  - Calcular SHA-256, almacenar en `STORAGE_ROOT`, vincular al ítem del checklist.
  - Marcar `es_clinico` para epicrisis/historia clínica y **no** enviarlos a IA.
  - Auditar la carga.
- **Pruebas:** `.exe`/`.docx` rechazados, PDF/JPG/PNG aceptados, vínculo al ítem, hash, clínico no extraíble.
- **Criterio de aceptación:** CA-02.

#### Frente C — IA

- **Tareas:** T-18 (`extraer_datos`), T-20 (`evaluar_caso`), T-21 (`resolver_discrepancia`), T-22 (`uso` y `/ia/estado/`), T-24 (test de campos clínicos, ya existe), T-25 (documentos ficticios).
- **Implementa:**
  - Flujo RF-006 → RF-007 → RF-008 con `ExtractorIA`.
  - Descarte de campos no declarados y no persistencia de respuesta cruda.
  - `IAIndisponible`/`IARespuestaInvalida` → `VERIFICACION_MANUAL` en < 2 s.
  - Bloqueo `EN_REVISION_INCONSISTENCIA` hasta resolución humana.
  - Contador diario de uso y endpoint de estado.
- **Pruebas:** coincidencia total, discrepancia 3 vs 30, confianza 0.70, campo clínico inyectado, timeout, respuesta inválida.
- **Criterio de aceptación:** CA-03, CA-04, CA-05.

#### Frente D — Entidades y radicación

- **Tareas:** T-26 (`calcular_fecha_limite`, `asociar_entidad`, `canal_transcripcion`), T-27 (verificar `estados.py` ya implementado), T-28 (`registrar_radicacion`), T-29 (`registrar_respuesta_entidad`).
- **Implementa:**
  - Plazo por entidad/tipo y `PlazoNoParametrizado` si falta.
  - Precondiciones: checklist completo y caso `VALIDADA`; si no, `CasoBloqueado`.
  - Radicación con evidencia → `TRANSCRITA`.
  - Respuesta: `COBRADA`, `PAGADA`, `RECHAZADA` con causal.
  - RN-006: `por_correo` para SOS/Sanitas/Famisanar.
- **Pruebas:** Sanitas 1095 días, Salud Total tránsito 15 días, sin plazo, radicación bloqueada, transiciones inválidas.
- **Criterio de aceptación:** CA-06 y parte de CA-04.

#### Frente E — Reconocimiento económico

- **Tareas:** T-30 (persistencia + endpoint de desglose).
- **Implementa:**
  - Guardar `ReconocimientoEconomico` con `desglose` JSON.
  - Leer tramos editables de `ParametroReconocimiento` (RNF-008).
  - Endpoint `/incapacidades/{id}/reconocimiento/`.
- **Pruebas:** días 1, 2, 3, 90, 91, 180, 181; cambio de porcentaje se refleja sin redeploy.
- **Criterio de aceptación:** CA-07.

#### Frente F — Frontend base

- **Tareas:** T-14 (login, dashboard, casos, caso nuevo), parte de T-33.
- **Implementa:**
  - Login funcional con JWT y guardas por rol.
  - Dashboard con conteos por estado y alertas abiertas.
  - Tabla de casos con filtros.
  - Formulario de registro en ≤ 5 pasos (RNF-004).
- **Regla:** no tocar `api.js`, `guard.js`, `base.css` ni `caso_detalle.*`; consumir las APIs de A/B con datos reales o mocks.
- **Criterio de aceptación:** RNF-004 y navegación completa del núcleo.

#### Frente G — QA / CI

- **Tareas:** mantener CI, factories, fixtures, e2e; T-41 se prepara aquí pero se cierra en Fase 2.
- **Implementa:**
  - Workflow con lint, format, tests y `makemigrations --check`.
  - Factories de `Usuario`, `Colaborador`, `Incapacidad`, `DocumentoSoporte`, `DatosExtraidos`.
  - Fixtures de documentos ficticios.
  - Pruebas de contrato entre apps.
- **Regla:** no implementa funcionalidad de negocio; solo pruebas e infraestructura.

#### Frente H — Notificaciones y scheduler

- **Tareas:** T-31 (notificaciones duales con reintentos), T-32 (comando `runscheduler` y jobs base).
- **Implementa:**
  - `notificar(destinatarios, mensaje, incapacidad=None, asunto=...)` → `Notificacion` + correo con 3 reintentos y backoff.
  - Jobs idempotentes por archivo: `jobs/transcripcion.py`, `jobs/umbrales.py`, etc.
  - Auditoría como "Sistema".
- **Regla:** ningún otro frente edita `scheduler/jobs/*`; si necesita un job, lo solicita a H.

### 5.3 Qué se puede y qué no se puede paralelizar

#### ✅ Sí se puede paralelizar (después de Fase 0)

| Elemento | Por qué |
|---|---|
| Apps completas distintas (`ia`, `documentos`, `radicacion`, `entidades`, `cobro`, `conciliacion`, `reportes`) | Cada una tiene su propio `models.py`, `api/`, `services/` y migraciones |
| Servicios distintos dentro de una misma app (tras split) | Cada servicio vive en su propio archivo |
| Pantallas de frontend distintas | Cada pantalla tiene su HTML/JS/CSS |
| Archivos de test distintos | Nombres únicos por frente |
| Documentos y fixtures | Carpetas separadas |
| Tareas de solo lectura (revisión, pruebas, documentación) | No escriben código compartido |

#### ❌ No se puede paralelizar sin conflicto

| Archivo / zona | Motivo | Mitigación |
|---|---|---|
| `backend/config/settings/base.py` | Todos agregan variables | Congelado; usar `ParametroSistema` |
| `backend/config/urls.py` | Todos agregan rutas | Ya incluye todas las apps; congelado |
| `backend/apps/core/enums.py` | Todos agregan estados/tipos | Congelado; cambio solo por PR al líder |
| `backend/apps/core/exceptions.py` | Todos agregan excepciones | Congelado |
| `backend/apps/incapacidades/models.py` | A, D, H agregan campos | Partido en paquete en Fase 0 |
| `backend/apps/incapacidades/api/views.py` | A y D agregan acciones | Partido en paquete en Fase 0 |
| `backend/apps/incapacidades/api/serializers.py` | A y D agregan serializers | Partido en paquete en Fase 0 |
| `backend/apps/scheduler/jobs.py` | H y Fase 3 agregan jobs | Partido en paquete en Fase 0 |
| `backend/apps/core/management/commands/cargar_semillas.py` | Todos agregan datos demo | Semillas por app en Fase 0 |
| `backend/tests/conftest.py` | Todos agregan fixtures | Congelado; factories + conftest por app |
| `frontend/public/js/caso_detalle.js` | F, C, D y E agregan paneles | Partido en módulos en Fase 0; orquestador en Fase 2 |
| `frontend/public/css/base.css` | Todos agregan estilos | Congelado; CSS por página |
| `frontend/public/js/api.js` / `guard.js` | Todos agregan helpers | Congelados |
| `docker-compose.yml`, `requirements*.txt`, `.env.example`, `Makefile` | Infraestructura compartida | Congelados |
| `docs/api/README.md` | Todos documentan endpoints | Generar desde OpenAPI; un solo dueño |
| Migraciones de una misma app | Dos ramas crean `0003_*` | Un dueño por app; ver §11.4 |

### 5.4 Orden de merge recomendado en Fase 1

El integrador mergea en este orden, aunque los PR lleguen en otro orden:

1. **A** — Registro y checklist (base del dominio).
2. **B** — Documentos (depende del contrato de A).
3. **C** — IA (depende de B).
4. **D** — Entidades y radicación (depende de A y C).
5. **E** — Reconocimiento (independiente, pero se integra después de D).
6. **F** — Frontend base (consume APIs ya mergeadas).
7. **H** — Notificaciones y scheduler (consume A/D).
8. **G** — QA/CI se mergea de forma continua; no bloquea.

**Regla:** después de cada merge, el integrador corre la suite completa y avisa al equipo. Si un PR rompe `develop`, se revierte antes de mergear el siguiente.

---

## 6. Fase 2 — Integración del flujo crítico

### 6.1 Objetivo

Unir los frentes en el flujo **Registro → Checklist → Carga → Extracción IA → Validación de consistencia → Radicación → TRANSCRITA → Alertas**, con panel de IA y prueba e2e.

### 6.2 Por qué es una fase aparte

Aquí es donde se concentran los conflictos "semánticos": dos frentes pueden haber implementado cosas compatibles por separado pero que no encajan (por ejemplo, A devuelve un `Incapacidad` y C espera otro formato de fechas). Por eso:

- **Máximo 2 ramas abiertas:** `integration/flujo-critico` y, como mucho, una rama de frontend para el panel IA.
- **Un solo integrador** con autoridad para pedir cambios.
- **Merge secuencial**, nunca en paralelo.
- **Prueba e2e después de cada merge.**

### 6.3 Tareas de la Fase 2

| ID | Tarea | Archivos | Criterio |
|---|---|---|---|
| **F2-01** | Integrar A+B+C+D en `develop` y resolver contratos | Servicios y APIs de los frentes | Suite completa verde |
| **F2-02** | Panel de validación IA lado a lado (T-23) | `frontend/public/caso_detalle.html`, `js/caso/ia.js`, `js/caso_detalle.js` | Discrepancias resaltadas; botones de resolución |
| **F2-03** | Pantalla de radicación y reconocimiento (T-33) | `js/caso/radicacion.js`, `js/caso/cobro.js` | Radicar y ver desglose |
| **F2-04** | Banner de modo manual y estado de IA | `js/caso/ia.js` | `IAIndisponible` visible sin perder datos |
| **F2-05** | E2E del flujo crítico (T-41) | `tests/e2e/test_flujo_critico.py` | CA-01..CA-08 |
| **F2-06** | Guion de demo técnico | `docs/DEMO.md` | 8 pasos reproducibles |
| **F2-07** | Congelar `develop` y tag `v0.3-nucleo` | — | Demo interna aprobada |

### 6.4 Reglas de convergencia

- El integrador **no acepta PRs que toquen archivos de otro frente** sin aprobación del dueño.
- Si dos frentes chocan en un contrato, **gana el contrato congelado en Fase 0**; el cambio se discute y se aplica en un PR único.
- Los conflictos de merge se resuelven **en la rama del frente**, no en `develop`.
- Después de cada merge: `pytest`, `ruff`, `black --check`, `makemigrations --check`.

---

## 7. Fase 3 — Should en paralelo

### 7.1 Frentes

| Frente | RF | Rama | Archivos | Dueño | Conflicto potencial |
|---|---|---|---|---|---|
| **I** | RF-005: subsanación y 2.º aviso | `feat/RF-005-subsanacion` | `incapacidades/services/subsanacion.py`, `scheduler/jobs/subsanacion.py`, `api/views/checklist.py` | Dueño de `incapacidades` | 🟠 Comparte app con J/K; se secuencia |
| **J** | RF-012: rechazo y resubsanación | `feat/RF-012-rechazo` | `incapacidades/services/rechazo.py`, `radicacion/services/radicar.py` | Dueño de `incapacidades` | 🟠 Mismo dueño que I |
| **K** | RF-014/015: umbrales y rehabilitación | `feat/RF-014-015-umbrales` | `incapacidades/services/alertas.py`, `rehabilitacion.py`, `scheduler/jobs/umbrales.py` | Dueño de `incapacidades` | 🟠 Mismo dueño que I/J |
| **L** | RF-016: seguimiento semanal de cobro | `feat/RF-016-seguimiento-cobro` | `cobro/services/seguimiento.py`, `cobro/api/*` | Dueño de `cobro` | 🟢 Bajo |
| **M** | RF-021: reporte de ausentismo | `feat/RF-021-reportes` | `reportes/services/ausentismo.py`, `reportes/api/*`, `scheduler/jobs/reportes.py` | Dueño de `reportes` | 🟢 Bajo |
| **N** | RF-022: conciliación contable | `feat/RF-022-conciliacion` | `conciliacion/services/conciliar.py`, `conciliacion/api/*` | Dueño de `conciliacion` | 🟢 Bajo |
| **O** | RNF-008: configuración editable | `feat/RNF-008-configuracion` | `core/api/views.py`, `frontend/public/admin_config.*` | Líder/core | 🟠 `core` compartido |

### 7.2 Regla de secuenciación en `incapacidades`

Los frentes I, J y K viven en la misma app. Para no chocar:

- **Un solo dueño de la app `incapacidades` durante Fase 3** (puede ser la misma persona para I+J+K).
- Si son personas distintas, se mergean en orden **I → J → K** y cada una rebasea antes de abrir PR.
- Los jobs de scheduler se editan **solo** por el dueño del scheduler (H), en archivos separados.

### 7.3 Criterio de salida

- Ciclo completo: registro → subsanación → rechazo → resubsanación → umbrales → cobro → conciliación → reporte.
- Cada RF Should con al menos una prueba de servicio y una de API.
- Sin conflictos abiertos en `develop`.

---

## 8. Fase 4 — Cierre y release

| ID | Tarea | Dueño | Criterio |
|---|---|---|---|
| **T-42** | Prueba de carga ligera (50 casos / 10 usuarios) y medición RNF-004 | QA | Degradación ≤ 20 % |
| **T-43** | README final, `docs/` actualizado, diagramas con "Backend Django" | Líder + todos | Documentación coherente |
| **T-44** | Revisión de seguridad: secretos, cabeceras, tamaños, logs sin contenido clínico | Líder + revisor externo | Checklist firmado |
| **T-45** | Congelamiento, tag `v0.3-mvp`, ensayo de demo | Todos | Demo ≤ 10 min sin fallos |

**Reglas:** no se abre ninguna funcionalidad nueva; solo correcciones. Rama única `release/v0.3-mvp`; los fixes entran por PR pequeño y revisado.

---

## 9. Post-MVP

Documentar y dejar stubs, sin implementar en el MVP:

| ID | RF | Rama futura | Nota |
|---|---|---|---|
| T-46 | RF-018/019/020: cobro persuasivo, Cartera, Jurídica | `feat/RF-018-020-cobro-juridico` | Modelos ya existen; servicios en stub |
| T-47 | RF-023: archivo y destrucción no recuperable | `feat/RF-023-archivo` | `destruir_documentos_clinicos` ya tiene firma |
| T-48 | IA para FURIPS y registro civil | `feat/RF-048-ia-furips` | Extensión de esquemas y prompts |

---

## 10. Matriz de propiedad de archivos

Leyenda: 🔴 alto riesgo de conflicto · 🟠 medio · 🟢 bajo.

| Archivo / carpeta | Riesgo | Dueño | Fase | Regla |
|---|---|---|---|---|
| `backend/config/settings/*` | 🔴 | Líder | 0 | Congelado; cambios solo por PR al líder |
| `backend/config/urls.py` | 🔴 | Líder | 0 | Congelado; ya incluye todas las apps |
| `backend/apps/core/enums.py` | 🔴 | Líder | 0 | Congelado; cambio con aviso |
| `backend/apps/core/exceptions.py` | 🔴 | Líder | 0 | Congelado |
| `backend/apps/core/permissions.py` | 🔴 | Líder | 0 | Congelado |
| `backend/apps/core/models.py` | 🟠 | Líder | 0 | Congelado; parámetros nuevos vía `ParametroSistema` |
| `backend/apps/core/services/parametros.py` | 🟠 | Líder | 0 | Implementar en Fase 0 |
| `backend/apps/core/api/views.py` | 🟠 | Líder | 3 | Frente O; no tocar antes |
| `backend/apps/incapacidades/models/*` | 🟢 | A / D / K | 1–3 | Un archivo por modelo tras split |
| `backend/apps/incapacidades/services/estados.py` | 🔴 | Líder | 0 | Congelado; solo lectura |
| `backend/apps/incapacidades/services/registro.py` | 🟢 | A | 1 | Dueño único |
| `backend/apps/incapacidades/services/checklist.py` | 🟢 | A | 1 | Dueño único |
| `backend/apps/incapacidades/services/subsanacion.py` | 🟢 | I | 3 | Dueño único |
| `backend/apps/incapacidades/services/rechazo.py` | 🟢 | J | 3 | Dueño único |
| `backend/apps/incapacidades/services/alertas.py` | 🟢 | K | 3 | Dueño único |
| `backend/apps/incapacidades/services/rehabilitacion.py` | 🟢 | K | 3 | Dueño único |
| `backend/apps/incapacidades/api/views/*` | 🟠 | A / D | 1 | Un archivo por recurso tras split |
| `backend/apps/incapacidades/api/serializers/*` | 🟠 | A / D | 1 | Un archivo por recurso tras split |
| `backend/apps/documentos/**` | 🟢 | B | 1 | App completa |
| `backend/apps/ia/**` | 🟢 | C | 1 | App completa |
| `backend/apps/entidades/**` | 🟢 | D | 1 | App completa |
| `backend/apps/radicacion/**` | 🟢 | D | 1 | App completa |
| `backend/apps/cobro/**` | 🟢 | E / L | 1–3 | E en Fase 1; L en Fase 3 |
| `backend/apps/conciliacion/**` | 🟢 | N | 3 | App completa |
| `backend/apps/reportes/**` | 🟢 | M | 3 | App completa |
| `backend/apps/notificaciones/**` | 🟠 | H | 1 | App completa; interfaz congelada |
| `backend/apps/scheduler/jobs/*` | 🟠 | H | 1–3 | Un archivo por job; nadie más edita |
| `backend/apps/scheduler/management/commands/runscheduler.py` | 🔴 | H | 0 | Congelado tras Fase 0 |
| `backend/apps/auditoria/**` | 🟢 | Líder | 0 | Congelado; solo lectura |
| `backend/apps/usuarios/**` | 🟠 | Líder | 0 | Base estable; cambios por PR |
| `backend/tests/conftest.py` | 🔴 | G | 0 | Congelado; fixtures por app |
| `backend/tests/factories.py` | 🟠 | G | 0 | Solo G agrega factories |
| `backend/tests/e2e/**` | 🟢 | G | 1–2 | Solo G |
| `backend/tests/unit/test_<tema>.py` | 🟢 | Frente dueño | 1–3 | Archivo nuevo por frente |
| `backend/tests/integration/test_<tema>.py` | 🟢 | Frente dueño | 1–3 | Archivo nuevo por frente |
| `frontend/public/js/api.js` | 🔴 | Líder frontend | 0 | Congelado |
| `frontend/public/js/guard.js` | 🔴 | Líder frontend | 0 | Congelado |
| `frontend/public/css/base.css` | 🔴 | Líder frontend | 0 | Congelado; CSS por página |
| `frontend/public/js/caso_detalle.js` | 🔴 | Integrador | 2 | Orquestador; módulos por frente |
| `frontend/public/js/caso/*.js` | 🟢 | F / C / D / E | 1–2 | Un módulo por panel |
| `frontend/public/<pantalla>.html` | 🟠 | F | 1 | Una pantalla por dueño |
| `frontend/public/js/<pantalla>.js` | 🟢 | F | 1 | Una pantalla por dueño |
| `docker-compose.yml`, `Dockerfile`, `nginx.conf` | 🔴 | Líder | 0 | Congelados |
| `backend/requirements*.txt`, `pytest.ini`, `pyproject.toml` | 🔴 | Líder | 0 | Congelados |
| `.env.example`, `Makefile` | 🔴 | Líder | 0 | Congelados |
| `docs/api/README.md` | 🟠 | G | 1+ | Generado desde OpenAPI; un dueño |
| `docs/PLAN_TRABAJO_FASES.md` | 🟢 | Líder | — | Este documento |

---

## 11. Protocolo de ramas, merges y migraciones

### 11.1 Modelo de ramas

```text
main          ← solo releases (tags v0.3-fase0, v0.3-nucleo, v0.3-mvp)
  └── develop ← integración continua
        ├── fase0/contratos-y-refactor
        ├── feat/RF-001-002-registro-checklist
        ├── feat/RF-003-006-documentos
        ├── feat/RF-007-008-ia
        ├── feat/RF-009-011-radicacion
        ├── feat/RF-017-reconocimiento
        ├── feat/frontend-base
        ├── feat/RF-013-notificaciones-scheduler
        └── chore/qa-ci
```

Reglas:

- `main` protegida: solo merges desde `develop` en cierres de fase.
- `develop` protegida: solo PRs con CI verde y revisión.
- Ramas de funcionalidad: `feat/RF-xxx-descripcion`.
- Ramas de infraestructura: `chore/descripcion`.
- Ramas de integración: `integration/descripcion`.
- Ramas de release: `release/v0.3-mvp`.
- **Vida máxima de una rama: 5 días.** Si no está lista, se parte en PRs más pequeños.

### 11.2 Reglas de PR

- Un PR = un frente = un objetivo.
- Tamaño recomendado: ≤ 400 líneas cambiadas.
- Título: `feat(ia): extracción estructurada (RF-007)`.
- Descripción obligatoria: RF/RN que implementa, archivos tocados, cómo probarlo, capturas si es UI.
- Revisor: alguien de **otro frente** (revisión cruzada).
- No se auto-mergea.
- No se mergea con CI rojo.
- No se mergea si toca archivos congelados sin aprobación del dueño.

### 11.3 Merge train

1. El integrador revisa el PR y confirma que no toca archivos de otro dueño.
2. El autor rebasea sobre `develop` (`git fetch && git rebase origin/develop`).
3. CI corre de nuevo.
4. El integrador mergea (squash) en el orden de §5.4.
5. Se corre la suite completa en `develop`.
6. Se avisa al equipo: "mergeado X, rebaseen".

### 11.4 Protocolo de migraciones

Las migraciones son la fuente más común de conflictos silenciosos. Reglas:

1. **Solo el dueño de la app ejecuta `makemigrations <app>`.**
2. **Nunca se edita una migración ya mergeada.** Si hay un error, se corrige con una migración nueva.
3. **Nunca se renombra una migración después del merge.**
4. Si dos ramas tocan la misma app:
   - La primera mergea su migración.
   - La segunda rebasea, **borra su migración no mergeada**, corre `makemigrations <app>` de nuevo y renombra al siguiente número.
   - La segunda vuelve a correr todos los tests.
5. **No usar `makemigrations --merge`** salvo que el integrador lo haga con ambas ramas ya en `develop`.
6. Migraciones de datos: archivo separado, idempotente (`get_or_create`), nunca en la misma migración que un cambio de esquema.
7. CI ejecuta `python manage.py makemigrations --check --dry-run`; si falla, el PR no mergea.
8. Referencias entre apps: usar strings (`"incapacidades.Incapacidad"`) y `settings.AUTH_USER_MODEL`; evitar imports de modelos de otras apps a nivel de módulo.

### 11.5 Ejemplo de `CODEOWNERS`

```gitignore
# .github/CODEOWNERS
# Ajustar los usuarios de GitHub del equipo.

# Contratos e infraestructura (congelados)
/backend/config/                    @lider-tecnico
/backend/apps/core/                 @lider-tecnico
/backend/apps/incapacidades/services/estados.py @lider-tecnico
/backend/apps/auditoria/            @lider-tecnico
/backend/tests/conftest.py          @qa-owner
/backend/tests/factories.py         @qa-owner
/docker-compose.yml                 @lider-tecnico
/backend/requirements*.txt          @lider-tecnico
/.env.example                       @lider-tecnico
/Makefile                           @lider-tecnico

# Frentes
/backend/apps/ia/                   @ia-owner
/backend/apps/documentos/           @documentos-owner
/backend/apps/entidades/            @radicacion-owner
/backend/apps/radicacion/           @radicacion-owner
/backend/apps/cobro/                @cobro-owner
/backend/apps/reportes/             @reportes-owner
/backend/apps/conciliacion/         @reportes-owner
/backend/apps/notificaciones/       @scheduler-owner
/backend/apps/scheduler/            @scheduler-owner

# Frontend
/frontend/public/js/api.js          @frontend-lead
/frontend/public/js/guard.js        @frontend-lead
/frontend/public/css/base.css       @frontend-lead
/frontend/public/js/caso_detalle.js @frontend-lead
```

---

## 12. Asignación de equipos

### 12.1 Equipo actual de 3 personas

| Persona | Fase 0 | Fase 1 | Fase 2 | Fase 3 | Fase 4 |
|---|---|---|---|---|---|
| **P1 — Líder backend/IA** | Lidera contratos, refactor y CI | Frente C (IA) + apoyo a D | Integrador del flujo crítico | Frente O (configuración) + apoyo | Seguridad y release |
| **P2 — Backend dominio** | Refactor de modelos y semillas | Frentes A + B | Correcciones de servicios | Frentes I + J + K (dueño de `incapacidades`) | Pruebas de carga |
| **P3 — Frontend/QA** | CI, factories, split de frontend | Frentes F + E + G | Panel IA (F2-02) + e2e | Frentes L + M + N | Documentación y demo |

**Nota:** con 3 personas, la Fase 1 es la más cargada. Si el tiempo aprieta, se recorta primero Frente E (reconocimiento) y se mantiene IA + registro + radicación.

### 12.2 Equipo ampliado de 6 personas

| Rol | Fase 0 | Fase 1 | Fase 3 |
|---|---|---|---|
| Líder técnico / integrador | Contratos, CODEOWNERS, merges | Apoyo + revisión | Integración |
| Backend 1 | Refactor modelos | Frente A | Frentes I/J/K |
| Backend 2 | Semillas, parámetros | Frentes B + D | Frentes L + N |
| Especialista IA | Tests IA, fixtures | Frente C | Frente O + apoyo IA |
| Frontend | Split de `caso_detalle` | Frente F | Admin config UI |
| QA/DevOps | CI, factories, baseline | Frente G + H | E2E y regresión |

### 12.3 Reglas de trabajo en grupo

- **Pair programming** en tareas de contrato o migración.
- **Revisión cruzada obligatoria:** nadie mergea su propio PR.
- **Daily de 10 minutos:** qué mergeé, qué voy a mergear, qué archivo compartido necesito.
- **Canal único de avisos:** "mergeé X", "congelé Y", "necesito cambio en Z".
- **Si dos personas necesitan el mismo archivo, se habla antes de escribir.** No se resuelve con `git merge`.

---

## 13. Backlog consolidado

| Fase | Frente | Tareas del plan MVP | IDs nuevos | Rama | Estado |
|---|---|---|---|---|---|
| 0 | — | T-01..T-09 (verificar), T-11 (verificar) | F0-01..F0-09 | `fase0/contratos-y-refactor` | ✅ Tag `v0.3-fase0` |
| 1 | A | T-10, T-13, T-14 (parcial) | — | `feat/RF-001-002-registro-checklist` | ✅ Mergeado |
| 1 | B | T-12, T-19 | — | `feat/RF-003-006-documentos` | ✅ Mergeado |
| 1 | C | T-15..T-18, T-20..T-22, T-24, T-25 | — | `feat/RF-007-008-ia` | ✅ Mergeado |
| 1 | D | T-26, T-27, T-28, T-29 | — | `feat/RF-009-011-radicacion` | ✅ Mergeado |
| 1 | E | T-30 | — | `feat/RF-017-reconocimiento` | ✅ Mergeado |
| 1 | F | T-14, parte de T-33 | — | `feat/frontend-base` | ✅ Mergeado |
| 1 | G | T-08 (mantener), T-41 (preparar) | — | `chore/qa-ci` | ✅ Mergeado |
| 1 | H | T-31, T-32 | — | `feat/RF-013-notificaciones-scheduler` | ✅ Mergeado |
| 2 | Integración | T-23, T-33, T-41 | F2-01..F2-07 | `integration/flujo-critico` | ⏳ Pendiente |
| 3 | I | T-34 | — | `feat/RF-005-subsanacion` | 🟡 Parcial (aviso 1/2 y job base) |
| 3 | J | T-35 | — | `feat/RF-012-rechazo` | ⏳ Pendiente |
| 3 | K | T-36 | — | `feat/RF-014-015-umbrales` | 🟡 Parcial (alertas de umbral) |
| 3 | L | T-37 | — | `feat/RF-016-seguimiento-cobro` | ⏳ Pendiente |
| 3 | M | T-38 | — | `feat/RF-021-reportes` | ⏳ Pendiente |
| 3 | N | T-39 | — | `feat/RF-022-conciliacion` | ⏳ Pendiente |
| 3 | O | T-40 | — | `feat/RNF-008-configuracion` | 🟡 Parcial (lectura y parámetros) |
| 4 | Cierre | T-42..T-45 | — | `release/v0.3-mvp` | ⏳ Pendiente |
| Post | — | T-46..T-48 | — | `feat/post-mvp-*` | ⏳ Pendiente |

---

## 14. Calidad: CI, DoR, DoD y checklist de PR

### 14.1 CI mínimo (Fase 0)

```yaml
# .github/workflows/ci.yml (resumen)
name: CI
on: [push, pull_request]
jobs:
  calidad:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -r backend/requirements-dev.txt
      - run: cd backend && ruff check .
      - run: cd backend && black --check .
      - run: cd backend && python manage.py makemigrations --check --dry-run
      - run: cd backend && pytest
```

### 14.2 Definition of Ready (DoR) para abrir una rama

- [ ] El contrato de la tarea está congelado y documentado.
- [ ] El modelo y la migración existen (o no se necesitan).
- [ ] Existe factory/fixture para probar.
- [ ] Los criterios de aceptación (CA) están identificados.
- [ ] El dueño del archivo está de acuerdo.

### 14.3 Definition of Done (DoD) de un frente

- [ ] Servicio implementado con docstring `RF-xxx` / `RN-xxx`.
- [ ] Pruebas unitarias y de API en verde.
- [ ] Auditoría registrada en cada escritura.
- [ ] Sin datos clínicos en BD, logs ni respuestas.
- [ ] `ruff`, `black --check`, `pytest`, `makemigrations --check` en verde.
- [ ] Endpoint documentado en OpenAPI.
- [ ] Revisado por alguien de otro frente.
- [ ] Demo del paso funciona en `docker compose up` limpio.

### 14.4 Checklist de PR

- [ ] Título con `tipo(alcance): descripción (RF-xxx)`.
- [ ] Descripción con RF/RN, archivos tocados y cómo probar.
- [ ] No toca archivos congelados (o tiene aprobación).
- [ ] No edita migraciones mergeadas.
- [ ] No edita tests de otro frente.
- [ ] CI verde.
- [ ] Un solo revisor de otro frente aprobó.
- [ ] Se rebaseó sobre `develop` antes de mergear.

---

## 15. Riesgos de la paralelización

| Riesgo | Prob. | Impacto | Mitigación |
|---|---|---|---|
| Dos frentes editan el mismo archivo | Alta sin Fase 0 | Alto | Split de archivos + CODEOWNERS + regla de dueño |
| Dos migraciones con el mismo número | Media | Alto | Un dueño por app + protocolo §11.4 + CI |
| Contratos incompatibles entre frentes | Media | Alto | Contratos congelados + pruebas de contrato + integrador |
| Duplicación de utilidades (normalizar, notificar) | Media | Medio | Fase 0 define utilidades compartidas; prohibido duplicar |
| Frontend bloqueado por backend | Alta | Medio | Mocks/JSON de ejemplo + `FakeExtractor` |
| `develop` roto por un merge | Media | Alto | Merge train + suite completa después de cada merge |
| Conflictos en `cargar_semillas.py` | Alta sin split | Medio | Semillas por app |
| Conflictos en `conftest.py` | Alta sin split | Medio | Factories + conftest por app |
| Job de scheduler duplicado | Media | Medio | Un archivo por job + idempotencia (`UNIQUE`) |
| Rama de larga vida | Alta | Alto | Vida máxima 5 días; PRs pequeños |
| IA real no disponible en demo | Media | Alto | `FakeExtractor` + contador + modo manual probado |
| Fuga de datos clínicos | Baja | Muy alto | Esquema `extra="forbid"`, test de columnas, sin logs de contenido |
| Desalineación diagramas/código (FastAPI→Django) | Media | Bajo | Nota en README y diagramas; nombres de dominio idénticos |

---

## 16. Primeros pasos accionables

### Semana 0 (Fase 0) — ✅ completada

1. ~~Reunión de 1 hora, asignación de dueños y calendario.~~
2. ~~Rama `fase0/contratos-y-refactor`.~~
3. ~~CI, CODEOWNERS, plantilla de PR y protección de ramas.~~ (protección pendiente en GitHub)
4. ~~Split de archivos calientes con tests verdes.~~
5. ~~Contratos, parámetros, factories y semillas por app.~~
6. ~~Baseline con `docker compose up --build`.~~
7. ~~Tag `v0.3-fase0`.~~

### Semana 1 (Fase 1) — ✅ completada

8. ~~Ramas por frente y PR con checklist.~~
9. ~~Merges en orden A → B → C → D → E → F → H; G continuo.~~
10. ~~Suite completa después de cada merge.~~

### Siguiente paso inmediato (Fase 2)

1. **Publicar** `develop`, las ramas y el tag en el remoto; activar CI y protección de ramas.
2. **F2-01:** verificar contratos A–H en `integration/flujo-critico`.
3. **F2-02/F2-03/F2-04:** implementar el detalle del caso (`js/caso/*`): panel IA, radicación y reconocimiento.
4. **F2-05:** convertir el e2e de `skip` en una prueba real del flujo crítico.
5. **F2-06:** escribir `docs/DEMO.md`.
6. **F2-07:** tag `v0.3-nucleo`.

### Después (Fase 3 y 4)

- Fase 3: RF-005, RF-012, RF-014/015, RF-016, RF-021, RF-022 y RNF-008.
- Fase 4: carga, seguridad, documentación final y tag `v0.3-mvp`.

### Regla de escalamiento

Si un frente lleva **más de 2 días bloqueado** por otro:

- Se habla en el daily.
- El integrador decide: se cambia el contrato, se hace un stub temporal o se reordena el merge.
- **No se deja crecer la rama** esperando.

---

## 17. Apéndices: comandos y convenciones

### 17.1 Comandos útiles

```bash
# Crear rama desde develop actualizado
git switch develop
git pull --rebase
git switch -c feat/RF-007-008-ia

# Rebase diario antes de push
git fetch origin
git rebase origin/develop

# Migraciones (solo el dueño de la app)
cd backend
python manage.py makemigrations ia
python manage.py makemigrations --check --dry-run

# Calidad
cd backend
ruff check .
black --check .
pytest
pytest tests/unit/test_consistencia.py -q

# Docker
docker compose up --build
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py cargar_semillas
docker compose logs -f backend

# Ver archivos tocados por la rama (para detectar congelados)
git diff --name-only origin/develop...HEAD
```

### 17.2 Convención de commits

```text
feat(ia): extracción estructurada con descarte de campos (RF-007)
fix(estados): bloquear radicación con inconsistencia (RF-008)
test(checklist): cubrir tipo de caso sin reglas (RN-004)
refactor(incapacidades): partir models en paquete
chore(ci): agregar makemigrations --check
docs(plan): actualizar matriz de propiedad
```

### 17.3 Nombres de ramas

```text
fase0/contratos-y-refactor
feat/RF-001-002-registro-checklist
feat/RF-003-006-documentos
feat/RF-007-008-ia
feat/RF-009-011-radicacion
feat/RF-017-reconocimiento
feat/frontend-base
feat/RF-013-notificaciones-scheduler
chore/qa-ci
integration/flujo-critico
feat/RF-005-subsanacion
feat/RF-012-rechazo
feat/RF-014-015-umbrales
feat/RF-016-seguimiento-cobro
feat/RF-021-reportes
feat/RF-022-conciliacion
feat/RNF-008-configuracion
release/v0.3-mvp
```

### 17.4 Resumen en una frase

> **Fase 0 congela contratos y parte archivos compartidos; Fase 1 trabaja en frentes con dueños exclusivos; Fase 2 integra el flujo crítico con un solo merge conductor; Fase 3 paraleliza los Should por app; Fase 4 cierra y libera.**

---

*Documento vivo: si cambia un contrato, un dueño o una fase, se actualiza este archivo en el mismo PR del cambio.*
