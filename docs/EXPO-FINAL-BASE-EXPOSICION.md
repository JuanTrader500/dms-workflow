# EXPO FINAL — Base de exposición

## DMS Workflow · Gestión de incapacidades

> Documento de contenido para preparar la exposición. No es el guion literal.
> El guion cronometrado está en [`EXPO-FINAL-GUION-7MIN.md`](EXPO-FINAL-GUION-7MIN.md).

---

## 0. Resumen en 30 segundos

DMS Workflow es un sistema para gestionar el ciclo completo de una incapacidad médica: desde que el colaborador la reporta hasta que la EPS/ARL responde, se reconoce el pago, se concilia y se archiva el caso. El proyecto convierte un proceso disperso en un flujo con estados, reglas, evidencia documental, auditoría y controles de privacidad.

La idea que debe quedar al final de la exposición es:

> **La IA acelera la operación, pero la confianza del sistema está en el estado, la trazabilidad y la decisión humana.**

---

## 1. Mapa de la exposición

Seis momentos, 6:40 minutos de contenido y 20 segundos de margen para no pasar de 7 minutos.

| # | Momento | Tiempo | Idea que debe quedar |
|---|---|---|---|
| 1 | Problema y propuesta | 0:00–0:45 | Un proceso fragmentado se convierte en un flujo trazable. |
| 2 | Arquitectura y estrategia de trabajo | 0:45–1:35 | Monolito modular + contratos congelados para avanzar en paralelo sin romper el sistema. |
| 3 | Flujo crítico del negocio | 1:35–2:55 | El caso avanza por estados con reglas y guardas, no por formularios aislados. |
| 4 | IA segura y decisión humana | 2:55–4:05 | La IA propone; una persona valida; los datos clínicos quedan protegidos. |
| 5 | Integridad, trazabilidad y operación | 4:05–5:20 | Cada cambio queda auditado y los procesos automáticos son repetibles. |
| 6 | Resultados, límites y cierre | 5:20–6:40 | MVP completo y demostrable, con pendientes claros de producción. |

---

## 2. Momento 1 — Problema y propuesta

### Contexto

Una incapacidad médica parece un documento, pero en realidad activa una cadena de trabajo:

- El colaborador reporta una incapacidad.
- Administración de personal valida documentos y datos.
- Se cargan certificados, epicrisis, historia clínica, FURIPS o registro civil.
- Se radica ante la EPS/ARL y se controla un plazo de transcripción.
- Se reconocen valores económicos por tramos de días.
- Se hace seguimiento de cobro, conciliación contable y reporte de ausentismo.
- Todo debe quedar auditado y proteger datos de salud.

### Dolor del proceso manual

- Información repartida entre correos, carpetas y hojas de cálculo.
- Documentos incompletos o radicaciones sin evidencia.
- Errores de digitación que solo se detectan al final.
- Plazos vencidos sin alerta.
- Poca claridad sobre quién hizo cada cambio.
- Riesgo de exponer datos clínicos innecesariamente.

### Propuesta

Un sistema con:

- **Un caso como entidad central**, no un formulario.
- **Estados explícitos** que representan el avance real.
- **Checklist documental dinámico** por tipo de incapacidad.
- **Validación asistida por IA** con revisión humana.
- **Radicación, cobro, conciliación y reportes** en el mismo flujo.
- **Auditoría inmutable** y minimización de datos clínicos.

### Alcance del MVP

- 7 roles: colaborador, auxiliar administrativo, líder, cartera, jurídica, contabilidad y gestión documental.
- 5 tipos de caso: enfermedad general, accidente laboral, accidente de tránsito, licencia de maternidad y licencia de paternidad.
- 10 estados del caso: `REGISTRADA`, `DOC_INCOMPLETA`, `PENDIENTE_DECISION_ADMIN`, `EN_REVISION_INCONSISTENCIA`, `VALIDADA`, `TRANSCRITA`, `COBRADA`, `PAGADA`, `RECHAZADA` y `ARCHIVADA`.
- Flujo demostrable de punta a punta con datos ficticios.

### Evidencia para la pantalla

- Tablero de resumen con casos por estado y alertas.
- Pantalla de casos con badges de estado.
- Detalle del caso con checklist, documentos, IA, radicación y auditoría.

---

## 3. Momento 2 — Arquitectura y estrategia de trabajo

### Arquitectura implementada

```text
Navegador
   │  HTML + CSS + JavaScript modular
   ▼
Nginx  ──────────────►  Django + DRF  ──────────────►  PostgreSQL
   │                        │
   │                        ├── Servicios de dominio
   │                        ├── API REST + JWT + RBAC
   │                        ├── Scheduler de jobs
   │                        └── Integración IA (Gemini o FakeExtractor)
   │
   └── storage/ para documentos
```

- **3 servicios Docker**: `db`, `backend` y `frontend`.
- **Backend**: Django + Django REST Framework.
- **Base de datos**: PostgreSQL 16.
- **Frontend**: HTML, CSS y JavaScript modular, servido por Nginx.
- **Autenticación**: JWT con access token en memoria y refresh en `sessionStorage`.
- **Autorización**: RBAC por rol en API y guardas de navegación en el frontend.

### Decisión: monolito modular, no microservicios

Se eligió un monolito modular con apps separadas por dominio:

- `usuarios`
- `incapacidades`
- `documentos`
- `ia`
- `entidades`
- `radicacion`
- `cobro`
- `conciliacion`
- `reportes`
- `notificaciones`
- `auditoria`
- `core`

**Por qué:**

- El equipo era pequeño y el alcance era un MVP académico con demo en vivo.
- Un monolito reduce puntos de fallo y simplifica transacciones entre dominios.
- Las apps separadas conservan límites claros y permiten paralelizar el trabajo.
- Migrar después a servicios sería posible si el volumen lo justificara.

**Trade-off:** no se obtiene escalado independiente por módulo, pero se gana velocidad, consistencia transaccional y facilidad de despliegue.

### Decisión: Django/DRF aunque el SRS nombraba FastAPI

El SRS original y el diagrama de secuencia mencionaban FastAPI. El equipo adoptó Django/DRF y lo documentó explícitamente.

**Por qué:**

- Django aporta ORM, migraciones, autenticación, permisos, admin y ecosistema de pruebas.
- DRF permite exponer la API y documentarla con OpenAPI sin construir toda la infraestructura.
- El modelo de dominio y los requisitos no cambian por el framework.

**Cómo se comunica:** no se oculta la diferencia; se presenta como una decisión de implementación documentada en el README y en los diagramas.

### Decisión: Fase 0 antes de paralelizar

La decisión de gestión más importante fue **congelar contratos antes de abrir frentes de trabajo**.

En la Fase 0 se hizo:

- Congelar enums, excepciones, firmas de servicios y esquema OpenAPI.
- Partir archivos “calientes” en paquetes con un archivo por responsabilidad.
- Crear `CODEOWNERS`, plantilla de PR y CI con `ruff`, `black`, migraciones, OpenAPI y `pytest`.
- Separar semillas por app.
- Crear factories y fixtures reutilizables.
- Publicar el tag `v0.3-fase0`.

Después se abrieron 8 frentes paralelos (A–H) y una fase de integración.

**Por qué:** sin contratos, varios frentes habrían editado los mismos archivos y el equipo habría gastado más tiempo resolviendo conflictos que escribiendo código. El plan estima que la Fase 0 cuesta 3–4 días; saltarla puede costar 1–2 semanas en integración.

### Flujo de desarrollo

```text
Fase 0: contratos + refactor + CI
   ↓
Fase 1: frentes A–H en paralelo
   ↓
Fase 2: integración del flujo crítico + e2e
   ↓
Fase 3: funcionalidades “Should” y pantallas de gestión
   ↓
Fase 4: seguridad, carga, documentación y release
```

**Evidencia:** tags `v0.3-fase0`, `v0.3-nucleo` y `v0.3-mvp`; 131 pruebas verdes; CI definido; Docker Compose con exactamente 3 servicios.

---

## 4. Momento 3 — Flujo crítico del negocio

### Recorrido principal

```mermaid
flowchart TD
    A[Registrar caso] --> B[Generar checklist documental]
    B --> C{¿Checklist completo?}
    C -- No --> D[DOC_INCOMPLETA + aviso de subsanación]
    D --> C
    C -- Sí --> E[Cargar documentos]
    E --> F[Extracción con IA]
    F --> G{¿Confianza y datos coherentes?}
    G -- No --> H[EN_REVISION_INCONSISTENCIA]
    H --> I[Resolución humana]
    I --> G
    G -- Sí --> J[VALIDADA]
    J --> K[Asociar entidad y calcular plazo]
    K --> L[Radicar con evidencia]
    L --> M[TRANSCRITA]
    M --> N{Respuesta de la entidad}
    N -- Aceptada --> O[COBRADA]
    N -- Pagada --> P[PAGADA]
    N -- Rechazada --> Q[RECHAZADA]
    Q --> R[Resubsanar]
    R --> C
    O --> P
    P --> S[Archivar y destruir documentos clínicos]
```

### Paso a paso

1. **Registro**
   - Se busca un colaborador activo.
   - Se elige tipo de caso, canal y fechas.
   - El sistema calcula días de incapacidad y remisión tardía.
   - El caso nace en `REGISTRADA` y se genera el checklist.

2. **Checklist documental**
   - Las reglas documentales dependen del tipo de caso.
   - Si falta un documento obligatorio, el caso pasa a `DOC_INCOMPLETA`.
   - Se emite un aviso de subsanación con plazo.

3. **Carga de documentos**
   - Solo se aceptan PDF, JPG y PNG.
   - Se valida el MIME real, no solo la extensión.
   - Se calcula SHA-256.
   - Se etiqueta el documento y se vincula al checklist.
   - Los documentos clínicos se almacenan, pero no se envían a la IA.

4. **Validación con IA**
   - El certificado se envía a un extractor con un esquema cerrado.
   - La IA devuelve solo campos operativos.
   - Se compara lo extraído contra lo registrado.
   - Si hay discrepancia, el caso se bloquea en `EN_REVISION_INCONSISTENCIA`.
   - Si la confianza es baja o la IA falla, se pasa a verificación manual.
   - Solo cuando checklist y extracciones son válidas, el caso llega a `VALIDADA`.

5. **Radicación**
   - Se asocia la entidad EPS/ARL.
   - Se calcula la fecha límite de transcripción según entidad y tipo de caso.
   - Se registra la radicación con evidencia.
   - El caso pasa a `TRANSCRITA`.

6. **Respuesta de la entidad**
   - `ACEPTADA` → `COBRADA`.
   - `PAGADA` → `PAGADA` (pasando por `COBRADA` si la máquina de estados lo exige).
   - `RECHAZADA` → `RECHAZADA`, con causal obligatoria.
   - Un caso rechazado puede resubsanarse.

7. **Cierre**
   - Se registra reconocimiento económico por tramos.
   - Se hace seguimiento de cobro.
   - Se concilian consignaciones contra casos pagados.
   - Se generan reportes de ausentismo sin datos clínicos.
   - Al archivar un caso pagado se destruyen los documentos clínicos.

### Por qué este flujo es el corazón del proyecto

- No es una colección de pantallas: es una **máquina de estados con reglas de negocio**.
- Cada transición tiene precondiciones.
- Cada escritura deja auditoría.
- Cada paso genera evidencia para el siguiente.
- El caso puede bloquearse de forma segura y reanudarse sin perder información.

### Estados que conviene explicar en la exposición

| Estado | Significado para el negocio |
|---|---|
| `REGISTRADA` | Caso creado, checklist generado. |
| `DOC_INCOMPLETA` | Falta documentación obligatoria. |
| `EN_REVISION_INCONSISTENCIA` | La IA detectó una diferencia que requiere decisión humana. |
| `VALIDADA` | Checklist y validación completos; listo para radicar. |
| `TRANSCRITA` | Radicado ante la EPS/ARL con evidencia. |
| `COBRADA` | La entidad aceptó; inicia gestión de cobro. |
| `PAGADA` | Pago confirmado. |
| `RECHAZADA` | La entidad rechazó; requiere causal y resubsanación. |
| `ARCHIVADA` | Caso cerrado y documentos clínicos destruidos. |

---

## 5. Momento 4 — IA segura y decisión humana

### Qué hace la IA

- Extrae datos operativos del certificado de incapacidad:
  - nombre,
  - identificación,
  - fechas,
  - días,
  - entidad emisora.
- Compara esos datos contra lo registrado por el auxiliar.
- Calcula una confianza y detecta discrepancias.

### Qué NO hace la IA

- No recibe historia clínica ni epicrisis.
- No extrae diagnóstico ni código CIE.
- No guarda la respuesta cruda del proveedor.
- No cambia el estado del caso sin reglas del dominio.
- No reemplaza la decisión de una persona.

### Decisiones críticas

1. **Lista blanca de documentos extraíbles**
   - Solo el certificado de incapacidad se envía a la IA en el MVP.
   - `EPICRISIS` e `HISTORIA_CLINICA` son documentos clínicos: se almacenan, pero nunca se envían.
   - Al archivar el caso, se destruyen de forma no recuperable.

2. **Esquema cerrado y minimización**
   - El esquema Pydantic usa `extra="forbid"`.
   - Si el modelo devuelve campos no declarados, se descartan.
   - No se persiste la respuesta cruda: solo los campos operativos permitidos.

3. **Umbral de confianza y bloqueo**
   - Confianza menor a `0.85` → verificación manual.
   - Cualquier discrepancia → `EN_REVISION_INCONSISTENCIA`.
   - El caso bloqueado no se puede radicar hasta que una persona lo resuelva.

4. **Salida segura si la IA falla**
   - Sin cupo diario, sin API o con respuesta inválida → `VERIFICACION_MANUAL`.
   - El sistema no pierde los datos ya registrados.
   - La operación puede continuar sin Gemini.

5. **Modo demo reproducible**
   - `FakeExtractor` permite demostrar el flujo sin depender de una API externa.
   - Gemini real se activa por configuración.
   - Esto hace que la demo y las pruebas sean deterministas.

6. **Resolución humana explícita**
   - “Corregir registro con lo extraído”.
   - “Marcar extracción errónea”.
   - Ambas acciones confirman manualmente y dejan auditoría.

### Frase para la exposición

> **La IA propone; el dominio valida; la persona decide.**

### Trade-off

Se sacrifica automatización total para proteger datos sensibles y evitar que un error de la IA cierre o radique un caso incorrectamente. En un dominio de salud, ese sacrificio es deliberado.

---

## 6. Momento 5 — Integridad, trazabilidad y operación

### 1. Una sola máquina de estados

- `TRANSICIONES` define qué estados son válidos.
- `cambiar_estado()` es el único lugar donde se modifica `Incapacidad.estado`.
- Una transición inválida lanza `TransicionInvalida` y responde 409.
- No hay cambios “por fuera” del flujo.

**Por qué:** evita saltos imposibles, como pasar de `REGISTRADA` a `PAGADA`, o radicar un caso bloqueado.

### 2. Auditoría inmutable

- Cada escritura relevante llama a `registrar()`.
- `AuditoriaGestion` solo permite inserciones.
- Actualizar o eliminar registros lanza `AuditoriaInmutableError`.
- `usuario=None` significa “Sistema” para los jobs.
- El detalle nunca incluye contenido clínico.

**Por qué:** permite responder quién cambió qué, cuándo y por qué. La línea de tiempo del caso es una funcionalidad visible, no un log oculto.

### 3. Operaciones críticas en transacción

- El registro crea el caso, genera el checklist y audita dentro de `transaction.atomic()`.
- La radicación guarda evidencia, cambia estado y audita de forma atómica.
- Si falla un paso, no queda un caso a medio crear.

### 4. Jobs idempotentes

- Alertas de transcripción, umbrales, subsanación, reportes y escalamiento corren en scheduler.
- Usan `get_or_create` y restricciones únicas para no duplicar alertas.
- Cada job llama a un servicio de dominio; no contiene lógica de negocio propia.
- Se pueden ejecutar manualmente para la demo.

### 5. Notificaciones con canal dual

- Primero se crea la notificación en sistema.
- Luego se intenta el correo con 3 reintentos y backoff.
- Si el correo falla, la notificación en sistema no se pierde.

### 6. Configuración sin redeploy

- Parámetros y tramos viven en base de datos.
- Se leen con caché corta de 5 minutos.
- Al guardar, se invalida la caché.
- El cambio se aplica sin reiniciar el backend y queda auditado.

**Por qué:** los plazos, umbrales y porcentajes cambian con la operación real; no deberían requerir un despliegue.

### 7. Cálculo económico determinista

- Los tramos por defecto son:
  - días 1–2: 100 %, SERTESA;
  - días 3–90: 67 %, EPS;
  - días 91–180: 50 %, EPS;
  - días 181+: 0 %, COLABORADOR.
- El cálculo es una función pura y se prueba con casos límite.
- El supuesto `IBC / 30` está documentado porque el SRS no define la fórmula monetaria exacta.

**Por qué:** separar el cálculo puro de Django permite probarlo sin base de datos y explicar claramente qué es regla y qué es supuesto.

---

## 7. Momento 6 — Resultados, límites y cierre

### Lo que está entregado

- MVP funcional de punta a punta.
- 3 servicios Docker.
- 131 pruebas verdes.
- `ruff`, `black`, migraciones y OpenAPI en verde.
- E2E del flujo crítico.
- Datos de demostración en un comando.
- Pantallas de resumen, casos, registro, detalle, alertas, cobro, conciliación, reportes y configuración.
- Documentación de operación y seguridad.

### Verificación técnica

| Control | Resultado |
|---|---|
| `pytest` | 131 pruebas verdes |
| Lint / formato | `ruff` y `black` sin errores |
| Migraciones | Sin pendientes |
| OpenAPI | 0 errores |
| Docker Compose | 3 servicios levantados |
| Flujo HTTP real | Registro → checklist → IA → radicación → pago |
| Prueba de carga local | 50 casos / 10 usuarios; p95 ~1,29 ms en SQLite |
| UI headless | Pantallas principales sin errores JavaScript |

> La prueba de carga es una referencia local, no una garantía de capacidad en producción.

### Límites actuales

- La demo usa `FakeExtractor`; Gemini real se configura por entorno.
- El correo usa backend de consola; SMTP real queda para producción.
- No hay TLS/HSTS ni backups automáticos en el entorno local.
- La integración contable real con ERP/tesorería es Post-MVP.
- La extracción de FURIPS y registro civil es una extensión futura.
- La autenticación y los permisos están implementados, pero la protección de ramas y el CI remoto dependen de GitHub.

### Cierre

DMS Workflow no es solo un CRUD de incapacidades. Es un flujo con:

- estados que representan reglas,
- evidencia documental,
- validación asistida,
- decisiones humanas,
- auditoría inmutable,
- y límites claros para los datos de salud.

**Frase final sugerida:**

> **Un caso no es un formulario: es una cadena de custodia.**

---

## 8. Tabla resumen de decisiones críticas

| Decisión | Alternativa descartada | Por qué se tomó | Costo / límite |
|---|---|---|---|
| Monolito modular Django/DRF | Microservicios o FastAPI puro | Menos puntos de fallo, transacciones simples, equipo pequeño | No hay escalado independiente por módulo |
| Contratos congelados y Fase 0 | Empezar funcionalidades de inmediato | Permite 8 frentes en paralelo sin conflictos | Inversión inicial de 3–4 días |
| Máquina de estados central | Cambiar `estado` desde cualquier vista | Evita transiciones ilegales y centraliza reglas | Requiere pasar por el servicio en todo cambio |
| Auditoría inmutable | Logs o borrado lógico | Trazabilidad fuerte y defendible | Más escrituras y almacenamiento |
| IA con lista blanca y esquema cerrado | Enviar todos los documentos a la IA | Protege datos clínicos y reduce riesgo legal | Menos automatización |
| Humano en el bucle | Auto-validar siempre | La IA puede equivocarse; el dominio exige control | Más pasos operativos |
| Configuración en BD con caché | Parámetros hardcodeados | Cambios operativos sin redeploy | Complejidad de caché e invalidación |
| Jobs idempotentes | Jobs que crean alertas sin control | Evita duplicados al reintentar | Requiere claves únicas y `get_or_create` |
| Frontend vanilla modular | SPA con React/Vue | Menos dependencias y despliegue simple | Menos ecosistema para UI compleja |

---

## 9. Preguntas probables y respuestas cortas

### ¿Por qué Django y no FastAPI, si el SRS decía FastAPI?

Fue una decisión de implementación documentada. Django/DRF aporta ORM, migraciones, autenticación, permisos, admin y pruebas; el modelo de dominio y los requisitos se mantuvieron. El SRS y el diagrama se actualizaron para reflejarlo.

### ¿Por qué no microservicios?

El equipo y el alcance no justificaban la complejidad operativa. Un monolito modular con apps por dominio permite avanzar rápido, mantener transacciones y dividir responsabilidades. La separación en apps deja una ruta de migración futura.

### ¿Cómo evitan que la IA vea datos clínicos?

Solo el certificado de incapacidad está en la lista de documentos extraíbles. Epicrisis e historia clínica se almacenan, pero nunca se envían a la IA. Además, el esquema es cerrado y no se guarda la respuesta cruda.

### ¿Qué pasa si la IA falla o se acaba el cupo?

El caso pasa a `VERIFICACION_MANUAL` sin perder datos. La operación continúa con revisión humana. La demo usa `FakeExtractor` para ser reproducible.

### ¿Cómo garantizan que no se dupliquen alertas?

Los jobs usan `get_or_create` y restricciones únicas; son idempotentes y se pueden reintentar sin crear registros repetidos.

### ¿Cómo saben quién cambió un caso?

Toda escritura relevante pasa por `registrar()` y deja una entrada inmutable en `AuditoriaGestion`. El detalle del caso muestra la línea de tiempo.

### ¿Qué falta para producción?

TLS/HSTS, SMTP real, Gemini real, backups, usuario no root en contenedores y endurecimiento de infraestructura. Está documentado en el checklist de seguridad.

### ¿Por qué el frontend no usa React?

El alcance no requería una SPA. HTML/CSS/JS modular mantiene el despliegue simple y suficiente para las pantallas del MVP. La API está separada, así que una SPA podría agregarse después.

---

## 10. Checklist antes de exponer

- [ ] Stack levantado con `docker compose up --build -d`.
- [ ] Datos demo cargados con `cargar_demo_mvp`.
- [ ] Usuario `demo` / `Demo2026!` probado.
- [ ] Caso `EN_REVISION_INCONSISTENCIA` listo para mostrar el bloqueo.
- [ ] Caso `PAGADA` listo para mostrar auditoría y archivo.
- [ ] Alertas y reporte precargados.
- [ ] Capturas de respaldo por si falla la demo en vivo.
- [ ] Swagger disponible en `/api/docs/` como evidencia de API.
- [ ] Diagramas de clases y secuencia listos.
- [ ] Cronómetro visible y guion a la mano.

---

## 11. Fuentes internas

- [`README.md`](../README.md)
- [`docs/CIERRE_MVP.md`](CIERRE_MVP.md)
- [`docs/CONTRATOS.md`](CONTRATOS.md)
- [`docs/PLAN_TRABAJO_FASES.md`](PLAN_TRABAJO_FASES.md)
- [`docs/DEMO.md`](DEMO.md)
- [`docs/SEGURIDAD.md`](SEGURIDAD.md)
- [`docs/OPERACION.md`](OPERACION.md)
- [`docs/diagramas/diagrama_clases.mmd`](diagramas/diagrama_clases.mmd)
- [`docs/diagramas/diagrama_secuencia.mmd`](diagramas/diagrama_secuencia.mmd)
