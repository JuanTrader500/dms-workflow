# GUION DE DEMOSTRACIÓN — DMS Workflow

> **Objetivo:** presentar en vivo, paso por paso, las funcionalidades completas del MVP.
> Duración recomendada: **20–25 minutos** (versión corta de 10 minutos al final).
> Todos los datos son ficticios y la IA usa `FakeExtractor`, por lo que **no se necesita internet ni API key**.

---

## 0. Ficha técnica para la introducción

| Componente | Tecnología |
|---|---|
| Backend | Django + Django REST Framework |
| Base de datos | PostgreSQL 16 |
| Frontend | HTML/CSS/JavaScript (ES modules), servido por Nginx |
| Autenticación | JWT (access + refresh) |
| IA | Gemini en producción; `FakeExtractor` en demo |
| Despliegue | Docker Compose con 3 servicios (`db`, `backend`, `frontend`) |
| Calidad | 131 pruebas, auditoría inmutable, RBAC, e2e del flujo crítico |

**Frase de apertura sugerida:**

> “DMS Workflow digitaliza el ciclo completo de una incapacidad laboral: registro, documentos,
> validación con IA, radicación ante la EPS/ARL, reconocimiento económico, cobro, conciliación
> y reporte de ausentismo. Todo queda auditado y los datos clínicos nunca se envían a la IA.”

---

## 1. Antes de comenzar (checklist del presentador)

- [ ] Docker corriendo y aplicación arriba en <http://localhost:8080>.
- [ ] Navegador con sesión limpia (o ventana incógnita).
- [ ] Carpeta `reportes demo/` disponible con los PDF de prueba.
- [ ] Terminal abierta en la raíz del proyecto (para mostrar comandos si hace falta).
- [ ] Datos de demo cargados.

### Preparar el entorno desde cero

La preparación completa, incluida la creación de los usuarios `demo` y `admin`, está en
[**2.1 Preparación limpia del entorno**](#21-preparación-limpia-del-entorno).

El comando `cargar_demo_mvp` crea **5 casos ficticios**:

| Caso | Estado | Para demostrar |
|---|---|---|
| Ana Demo (`2000000001`) | `PAGADA` | Reconocimiento, radicación, archivo y destrucción clínica |
| Luis Demo (`2000000002`) | `COBRADA` | Seguimiento de cobro y requerimientos |
| Marta Demo (`2000000003`) | `VALIDADA` | Concepto de rehabilitación y radicación |
| Carlos Demo (`2000000004`) | `EN_REVISION_INCONSISTENCIA` | Panel de discrepancias IA |
| Ana Demo (caso antiguo) | `VALIDADA`, 150 días | Alertas de transcripción, umbral y rehabilitación |

Además crea alertas, una conciliación identificada y un reporte del periodo actual.

### Documentos para cargar

La carpeta [`reportes demo/`](reportes%20demo/) contiene PDF ficticios listos para subir:

| Archivo | Uso recomendado |
|---|---|
| `certificado-incapacidad-demo.pdf` | Checklist y extracción con IA |
| `certificado-incapacidad-demo-2.pdf` | Segundo certificado de prueba |
| `soporte-radicacion-demo.pdf` | Evidencia al radicar |
| `epicrisis-clinica-demo.pdf` | Documento clínico: no se envía a IA y se destruye al archivar |

### Credenciales

| Usuario | Contraseña | Uso |
|---|---|---|
| `demo` | `Demo2026!` | **Recomendado para la demo** (auxiliar administrativo) |
| `admin` | `Admin2026!` | Superusuario para `/admin/` |
| `auxiliar_admin_personal` | `cambiar-en-demo` | Usuario sembrado por `SEED_DEMO` |
| `colaborador` | `cambiar-en-demo` | Para demostrar restricciones de rol |

> Si se reinició con `down -v` y `demo` no existe, recrearlo:
>
> ```bash
> docker compose exec -T backend python manage.py shell -c "from apps.usuarios.models import Usuario; from apps.core.enums import RolUsuario; u,_=Usuario.objects.get_or_create(username='demo', defaults={'email':'demo@demo.local'}); u.rol=RolUsuario.AUXILIAR_ADMIN_PERSONAL; u.is_active=True; u.set_password('Demo2026!'); u.save(); print('demo listo')"
> ```

---

## 2. Datos completos para generar las pruebas desde cero

### 2.1 Preparación limpia del entorno

```bash
cd /ruta/al/proyecto/dms_workflow
docker compose down -v
docker compose up --build -d
docker compose ps
```

Espera a que `db` esté `healthy` y el backend responda. Luego crea los usuarios de la demo:

```bash
docker compose exec -T backend python manage.py shell -c "
from apps.usuarios.models import Usuario
from apps.core.enums import RolUsuario

demo, _ = Usuario.objects.get_or_create(
    username='demo', defaults={'email': 'demo@demo.local'}
)
demo.rol = RolUsuario.AUXILIAR_ADMIN_PERSONAL
demo.is_active = True
demo.is_staff = False
demo.is_superuser = False
demo.set_password('Demo2026!')
demo.save()

admin, _ = Usuario.objects.get_or_create(
    username='admin', defaults={'email': 'admin@demo.local'}
)
admin.rol = RolUsuario.AUXILIAR_ADMIN_PERSONAL
admin.is_active = True
admin.is_staff = True
admin.is_superuser = True
admin.set_password('Admin2026!')
admin.save()
print('usuarios demo listos')
"
```

Finalmente carga los casos, alertas, conciliación y reporte:

```bash
docker compose exec -T backend python manage.py cargar_demo_mvp
```

Salida esperada:

```text
Datos demo cargados: PAGADA, COBRADA, VALIDADA, EN_REVISION y caso de alerta al día 150.
```

> `cargar_demo_mvp --force` recrea los casos demo y borra los que usan las identificaciones
> `2000000001` a `2000000004`. Úsalo solo si quieres reiniciar la demo.

### 2.2 Credenciales y roles

| Usuario | Contraseña | Rol | Uso |
|---|---|---|---|
| `demo` | `Demo2026!` | `AUXILIAR_ADMIN_PERSONAL` | Recorrido completo |
| `admin` | `Admin2026!` | Superusuario | `/admin/` |
| `auxiliar_admin_personal` | `cambiar-en-demo` | `AUXILIAR_ADMIN_PERSONAL` | Usuario sembrado |
| `colaborador` | `cambiar-en-demo` | `COLABORADOR` | Probar restricciones |
| `lider` | `cambiar-en-demo` | `LIDER` | Consulta y alertas |

### 2.3 Casos que crea `cargar_demo_mvp`

Las fechas se calculan con la fecha del día de ejecución; los ID pueden cambiar.

| Caso | Identificación | Tipo | Días | Entidad | Estado | Datos para probar |
|---|---|---:|---:|---|---|---|
| Ana Demo | `2000000001` | Enfermedad general | 2 | Sanitas | `PAGADA` | Reconocimiento, radicación `R-DEMO-1`, seguimiento y epicrisis clínica |
| Luis Demo | `2000000002` | Accidente de tránsito | 2 | Salud Total | `COBRADA` | Radicación `R-DEMO-2`, IBC `2.400.000`, saldo `2.400.000` y requerimiento |
| Marta Demo | `2000000003` | Enfermedad general | 3 | Sanitas | `VALIDADA` | Concepto de rehabilitación `FAVORABLE` |
| Ana Demo (antiguo) | `2000000001` | Enfermedad general | 150 | Sanitas | `VALIDADA` | Alertas de umbral, rehabilitación y transcripción |
| Carlos Demo | `2000000004` | Enfermedad general | 4 | Sanitas | `EN_REVISION_INCONSISTENCIA` | Discrepancia de días: registrado vs. extraído `30` |

También quedan **3 alertas abiertas**, **1 conciliación** y **1 reporte** del periodo actual.

### 2.4 Datos para crear un caso nuevo desde la UI

| Campo | Valor de prueba |
|---|---|
| Colaborador | `1000000001` · Colaborador Ficticio Uno |
| Tipo de caso | `ENFERMEDAD_GENERAL` |
| Canal | `RECEPCION_FISICA` |
| Fecha de inicio | Hoy − 2 días |
| Fecha de fin | Hoy |
| Fecha de remisión | Hoy |
| Entidad | `Sanitas` |
| IBC para reconocimiento | `3000000` |
| Número de radicado | `R-PRUEBA-001` |
| Evidencia de radicación | `reportes demo/soporte-radicacion-demo.pdf` |
| Respuesta de la entidad | `ACEPTADA` para cobrar; `RECHAZADA` para probar resubsanación |
| Saldo final en cobro | `0` |
| Línea de conciliación | `1000000001,300000` |
| Periodo de reporte | Mes actual, formato `YYYY-MM` |

### 2.5 Ruta de pruebas paso a paso

| # | Acción | Resultado esperado |
|---:|---|---|
| 1 | Entrar con `demo` / `Demo2026!` | Abre **Resumen** y muestra 5 casos |
| 2 | **Registrar caso** con los datos de la tabla 2.4 | Caso en `REGISTRADA`, checklist pendiente |
| 3 | Pulsar **Validar completitud** sin subir documento | Estado `DOC_INCOMPLETA` y aviso de subsanación 1 |
| 4 | Subir `certificado-incapacidad-demo.pdf` | Ítem `CARGADO`, checklist completo, caso `REGISTRADA` |
| 5 | Pulsar **Extraer con IA** | Estado `VALIDADO`, confianza `0.95` y campos extraídos visibles |
| 6 | Asociar `Sanitas`, radicar con `soporte-radicacion-demo.pdf` y `R-PRUEBA-001` | Caso `TRANSCRITA`, plazo de 1095 días y canal correo |
| 7 | Calcular reconocimiento con IBC `3000000` | Desglose por tramos y responsables |
| 8 | Responder `RECHAZADA`, pulsar **Resubsanar**, volver a radicar y responder `ACEPTADA` | Pasa por `RECHAZADA` → `VALIDADA` → `TRANSCRITA` → `COBRADA` |
| 9 | En **Cobro**, registrar estado `Pagado` y saldo `0` | Caso `PAGADA` |
| 10 | Abrir el caso de **Carlos Demo** y corregir la discrepancia | `EN_REVISION_INCONSISTENCIA` → `VALIDADA` |
| 11 | Abrir **Alertas** y atender una alerta | La alerta desaparece de las abiertas |
| 12 | En **Conciliación**, usar `1000000001,300000` | Consignación identificada y vinculada |
| 13 | En **Reportes**, generar y descargar el mes actual | CSV sin datos clínicos |
| 14 | En **Configuración**, cambiar un parámetro y guardarlo | Cambio aplicado sin reiniciar |
| 15 | En el caso `PAGADA`, subir `epicrisis-clinica-demo.pdf` como `EPICRISIS` y archivar | Documento clínico sin IA y destruido al archivar |

### 2.6 Verificación rápida por API

```bash
# Salud
curl -s http://localhost:8080/api/v1/salud/

# Login
curl -s -X POST http://localhost:8080/api/v1/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"demo","password":"Demo2026!"}'

# Resumen esperado: 5 casos y 3 alertas
curl -s -H "Authorization: Bearer <ACCESS>" \
  http://localhost:8080/api/v1/incapacidades/resumen/
```

### 2.7 Personas y guías de presentación

Estas cinco personas ya están creadas para ensayar la validación con IA. Cada una tiene
su PDF y su guía paso a paso en `reportes demo/`:

| # | Persona | Identificación | PDF | Guía |
|---:|---|---|---|---|
| 1 | Laura Restrepo | `3000000001` | `PRESENTACION1.pdf` | [`PRESENTACION1.md`](reportes%20demo/PRESENTACION1.md) |
| 2 | Andrés Molina | `3000000002` | `PRESENTACION2.pdf` | [`PRESENTACION2.md`](reportes%20demo/PRESENTACION2.md) |
| 3 | Camila Torres | `3000000003` | `PRESENTACION3.pdf` | [`PRESENTACION3.md`](reportes%20demo/PRESENTACION3.md) |
| 4 | Julián Herrera | `3000000004` | `PRESENTACION4.pdf` | [`PRESENTACION4.md`](reportes%20demo/PRESENTACION4.md) |
| 5 | Valentina Ríos | `3000000005` | `PRESENTACION5.pdf` | [`PRESENTACION5.md`](reportes%20demo/PRESENTACION5.md) |

Si recreas los volúmenes, vuelve a crear estas personas con:

```bash
docker compose exec -T backend python manage.py shell -c "
from apps.usuarios.models import Colaborador
personas = [
    ('3000000001', 'Laura Restrepo', 'Analista financiera'),
    ('3000000002', 'Andrés Molina', 'Operario de producción'),
    ('3000000003', 'Camila Torres', 'Auxiliar administrativa'),
    ('3000000004', 'Julián Herrera', 'Conductor'),
    ('3000000005', 'Valentina Ríos', 'Coordinadora de logística'),
]
for identificacion, nombre, cargo in personas:
    Colaborador.objects.update_or_create(
        identificacion=identificacion,
        defaults={
            'nombre': nombre,
            'cargo': cargo,
            'email': f'{identificacion}@demo.local',
            'activo': True,
        },
    )
print('personas de presentación listas')
"
```

Los PDF fueron probados con Gemini real: los cinco devuelven nombre, identificación,
fechas, días y entidad correctamente, con confianza `1.0`.

---

## 3. Mapa de la demostración

| Escena | Funcionalidad | RF / RNF |
|---|---|---|
| 1 | Login, JWT y RBAC | RF-025 |
| 2 | Tablero de resumen | RF-001 |
| 3 | Registro del caso y checklist | RF-001/002/004, RN-001..004 |
| 4 | Subsanación y avisos | RF-005, RN-005 |
| 5 | Carga y validación de documentos | RF-003/006, RN-016 |
| 6 | Extracción y consistencia con IA | RF-007/008, RNF-001/007 |
| 7 | Resolución de discrepancias | RF-008 |
| 8 | Entidad, plazo y radicación | RF-009/010/011, RN-006/007 |
| 9 | Reconocimiento económico | RF-017, RN-013 |
| 10 | Rechazo, resubsanación y pago | RF-012/016, RN-009 |
| 11 | Rehabilitación | RF-015, RN-014 |
| 12 | Alertas y notificaciones | RF-013/014, RNF-002 |
| 13 | Cobro y seguimiento | RF-016/018/019 |
| 14 | Conciliación contable | RF-022, RN-012 |
| 15 | Reporte de ausentismo | RF-021, RN-017 |
| 16 | Configuración sin redeploy | RNF-008 |
| 17 | Archivo y auditoría | RF-023/024 |

---

## 4. Guion paso a paso

### Escena 1 — Login y control de acceso (1 min)

**Haz:**
1. Abrir <http://localhost:8080>.
2. Iniciar sesión con `demo` / `Demo2026!`.

**Di:**
> “El acceso usa JWT. El backend valida el rol en cada petición; el frontend además aplica una guarda
> por rol como defensa en profundidad. Un colaborador no puede entrar a módulos administrativos.”

**Esperado:** entra al **Resumen** y la barra superior muestra `demo (AUXILIAR_ADMIN_PERSONAL)`.

**Opcional RBAC (1 min):** abrir una ventana incógnita, entrar con `colaborador` / `cambiar-en-demo`
e intentar abrir **Configuración** o **Registrar caso**. La aplicación redirige al tablero y la API
respondería `403` si se intentara directamente.

---

### Escena 2 — Tablero de resumen (1 min)

**Haz:** mostrar la pantalla **Resumen**.

**Di:**
> “El tablero consolida casos por estado, casos en revisión y alertas abiertas. Es la vista de control
> diario del auxiliar administrativo.”

**Esperado:** tarjetas de total, estados, cobrados, pagados, rechazados y alertas abiertas.

---

### Escena 3 — Registro de un caso (3 min)

**Haz:**
1. Ir a **Registrar caso**.
2. **Paso 1:** buscar `1000000001`, elegir **Colaborador Ficticio Uno**.
3. **Paso 2:** tipo `Enfermedad general`, canal `Recepción física`, fecha de inicio (hoy − 2 días), fecha de fin (hoy).
4. **Paso 3:** dejar la fecha de remisión de hoy y pulsar **Registrar caso**.

**Di:**
> “El registro valida que el colaborador exista y esté activo, calcula la remisión tardía según RN-003
> sin bloquear el caso, crea el checklist desde las reglas documentales y deja auditoría de la creación.
> Todo ocurre en una transacción.”

**Esperado:** se abre el detalle del caso con estado `REGISTRADA`, checklist pendiente y evento
`REGISTRO_INCAPACIDAD` en la línea de tiempo.

---

### Escena 4 — Checklist, subsanación y avisos (2 min)

**Haz:**
1. En **Checklist documental**, **antes de subir nada**, pulsar **Validar completitud**.
2. Observar el mensaje de documentos faltantes y el bloque **Avisos de subsanación** con el aviso 1.
3. Luego subir `reportes demo/certificado-incapacidad-demo.pdf` en el ítem `CERTIFICADO_INCAPACIDAD` y pulsar **Subir**.

**Di:**
> “Si falta documentación, el caso pasa a DOC_INCOMPLETA y se emite el primer aviso con plazo de
> 3 días hábiles. Un job diario emite el segundo aviso y, si también vence, deja el caso en decisión
> administrativa. Nunca se da de baja automáticamente.”

**Esperado:** el aviso 1 aparece con fecha límite; al subir el documento el ítem pasa a `CARGADO`,
el checklist queda completo y el caso vuelve a `REGISTRADA`.

---

### Escena 5 — Documentos y datos de salud (1 min)

**Haz:** mostrar el panel **Documentos**.

**Di:**
> “El sistema valida el MIME real con `filetype`, no la extensión; rechaza ejecutables y documentos
> que no sean PDF/JPG/PNG; controla el tamaño y calcula SHA-256. Epicrisis e historia clínica se
> almacenan, pero nunca se envían a la IA. Al archivar se destruyen de forma no recuperable.”

**Esperado:** el documento aparece con formato `application/pdf`, tipo `CERTIFICADO_INCAPACIDAD` y
“Clínico: No”.

**Opcional:** intentar subir un `.exe` y mostrar el error `DocumentoInvalido`.

---

### Escena 6 — Extracción y validación con IA (2 min)

**Haz:** en **Documentos**, pulsar **Extraer con IA**.

**Di:**
> “El servicio arma un esquema estricto, descarta campos no declarados y no guarda la respuesta cruda.
> Si la confianza es baja o hay discrepancias, el caso se bloquea para revisión humana. Si la IA falla
> o se agota el cupo, cae a verificación manual sin perder datos.”

**Esperado:** extracción `VALIDADO` con confianza 0.95; el panel **Validación de IA** muestra la
comparación campo a campo y el caso pasa a `VALIDADA`.

**Opcional:** mostrar `GET /api/v1/ia/estado/` con proveedor, cupo y disponibilidad.

---

### Escena 7 — Discrepancia y resolución humana (2 min)

**Haz:**
1. Ir a **Casos**, filtrar por `EN REVISION INCONSISTENCIA`.
2. Abrir el caso de **Carlos Demo**.
3. Mostrar la fila resaltada de días (registrado vs extraído) y el mensaje de bloqueo.
4. Pulsar **Corregir registro con lo extraído** (o **Marcar extracción errónea**).

**Di:**
> “Una discrepancia no se resuelve sola: bloquea la radicación hasta que un auxiliar confirma
> explícitamente. La decisión queda auditada y el caso se libera.”

**Esperado:** el caso pasa de `EN_REVISION_INCONSISTENCIA` a `VALIDADA`; la auditoría registra
`RESOLVER_DISCREPANCIA`. Si se intenta radicar antes, la API responde `409`.

---

### Escena 8 — Entidad, plazo y radicación (2 min)

**Haz:**
1. Volver al caso creado en la escena 3 (o abrir un caso `VALIDADA`).
2. En **Radicación**, elegir entidad `Sanitas` y pulsar **Asociar entidad y calcular plazo**.
3. Mostrar el canal `Correo` (RN-006) y la fecha límite.
4. Adjuntar `reportes demo/soporte-radicacion-demo.pdf`, poner número de radicado `R-PRUEBA-001` y pulsar **Radicar caso**.
5. En la tabla de radicaciones, columna **Evidencia**, pulsar **Ver** para abrir el comprobante.

**Di:**
> “La radicación exige checklist completo y caso VALIDADA. El plazo se calcula por entidad y tipo de
> caso; si no está parametrizado, el sistema pide configurarlo. La evidencia es obligatoria y el caso
> pasa a TRANSCRITA.”

**Esperado:** estado `TRANSCRITA`, radicación registrada y auditoría `RADICAR`.

---

### Escena 9 — Reconocimiento económico (1,5 min)

**Haz:**
1. En el detalle, ir a **Reconocimiento económico**.
2. Escribir IBC `3000000` y pulsar **Calcular reconocimiento**.

**Di:**
> “El reconocimiento se calcula por tramos de días y responsable de pago. Los porcentajes son
> configurables sin redeploy y el desglose queda persistido como JSON.”

**Esperado:** tramos con días, porcentaje, responsable y valor. Ejemplo: días 1–2 al 100 % de SERTESA,
días 3–90 al 67 % de EPS, etc.

---

### Escena 10 — Rechazo, resubsanación y pago (3 min)

**Haz:**
1. En **Radicación → Respuesta de la entidad**, elegir `Rechazada`, escribir una causal y registrar.
2. Mostrar el estado `RECHAZADA` y la auditoría.
3. Pulsar **Resubsanar caso**.
4. Verificar que vuelve a `VALIDADA`.
5. Radicar de nuevo con nueva evidencia (`soporte-radicacion-demo.pdf`).
6. Responder `Aceptada` → `COBRADA`.
7. Ir a **Cobro**, seleccionar el caso, estado `Pagado`, saldo `0` y guardar.

**Di:**
> “El rechazo conserva la causal y obliga a resubsanar. La máquina de estados impide saltos inválidos:
> no se puede radicar sin validar ni pagar sin cobrar. El seguimiento de cobro cierra el caso.”

**Esperado:** el caso termina en `PAGADA`; cada transición y el seguimiento quedan auditados.

---

### Escena 11 — Concepto de rehabilitación (1,5 min)

**Haz:**
1. Abrir el caso de **Ana Demo** con **150 días** (el que tiene alertas).
2. Mostrar el panel **Concepto de rehabilitación**.
3. Registrar fecha de hoy y resultado `Favorable`.

**Di:**
> “Al día 150 sin concepto, el sistema genera alerta y notifica a EPS/ARL/AFP y al trabajador.
> Al registrar el concepto, la alerta se marca atendida. Si llega antes del día 150, queda constancia
> de remisión al AFP.”

**Esperado:** concepto guardado, alerta de rehabilitación atendida y auditoría del concepto.

---

### Escena 12 — Alertas y notificaciones (1 min)

**Haz:** ir a **Alertas**.
1. Mostrar alertas de transcripción, umbral y rehabilitación.
2. Pulsar **Atender** en una alerta.
3. Mostrar la sección de notificaciones y marcar una como leída.

**Di:**
> “Los jobs diarios generan alertas idempotentes: una por caso, tipo y umbral. Las notificaciones
> son duales: siempre quedan en sistema y se intenta correo con reintentos; un fallo de correo no
> pierde el aviso.”

**Esperado:** la alerta desaparece de las abiertas y la notificación queda leída.

---

### Escena 13 — Cobro y seguimiento (2 min)

**Haz:**
1. Ir a **Cobro**.
2. Mostrar casos en `TRANSCRITA`, `COBRADA` y `PAGADA`.
3. Registrar un seguimiento con saldo y evidencia.
4. Mostrar el historial en **Seguimientos recientes**.

**Di:**
> “El seguimiento es semanal, conserva saldo y evidencia, y controla el plazo máximo de cobro de
> 3 años. Si se marca Pagado, el caso se cierra. Cartera y Jurídica tienen su propio escalamiento
> por API.”

**Esperado:** nuevo registro con fecha, caso, estado y saldo; el caso se actualiza si corresponde.

---

### Escena 14 — Conciliación contable (1,5 min)

**Haz:**
1. Ir a **Conciliación**.
2. Mostrar la conciliación creada por los datos demo: valor, estado y caso vinculado.
3. Agregar una línea nueva con el periodo actual:
   `2000000001,300000`
4. Pulsar **Conciliar**.

**Di:**
> “Contabilidad cruza consignaciones con casos PAGADA del periodo usando identificación y entidad.
> Las consignaciones que no se pueden identificar quedan pendientes y notifican a Contabilidad.”

**Esperado:** la consignación aparece como **Identificada** y vinculada al caso. Si se usa una
identificación inexistente, aparece **Pendiente por identificar**.

---

### Escena 15 — Reporte de ausentismo (1,5 min)

**Haz:**
1. Ir a **Reportes**.
2. Elegir el periodo actual y pulsar **Generar reporte**.
3. Pulsar **Descargar** y luego **Enviar**.

**Di:**
> “El reporte mensual se genera en CSV para el SG-SST, sin datos clínicos. Incluye caso, colaborador,
> tipo, entidad, fechas, días y estado. El envío es idempotente y queda auditado.”

**Esperado:** archivo CSV descargado y reporte marcado como enviado.

---

### Escena 16 — Configuración sin redeploy (1,5 min)

**Haz:**
1. Ir a **Configuración**.
2. Cambiar `DIAS_ALERTA_PREVIA_TRANSCRIPCION` de `5` a `7` y pulsar **Guardar**.
3. Mostrar los tramos de reconocimiento y editar un porcentaje.
4. Volver a calcular un reconocimiento para ver el cambio.

**Di:**
> “Los parámetros y tramos viven en base de datos. Al guardar se invalida la caché de 5 minutos y el
> cambio aplica sin reiniciar el backend; cada edición queda auditada.”

**Esperado:** mensaje de actualización y valores nuevos en la UI.

---

### Escena 17 — Archivo, destrucción clínica y auditoría (1 min)

**Haz:**
1. Abrir el caso **PAGADA** de Ana Demo (tiene un certificado y una epicrisis clínica).
2. Pulsar **Archivar y destruir clínicos** y confirmar.
3. Mostrar el estado `ARCHIVADA` y la línea de tiempo de auditoría.

**Di:**
> “Al archivar, los documentos clínicos se sobrescriben y eliminan del almacenamiento de forma no
> recuperable. La auditoría es inmutable: no se puede editar ni borrar.”

**Esperado:** estado `ARCHIVADA`, mensaje con documentos clínicos destruidos y eventos de auditoría
de registro, carga, IA, radicación, reconocimiento, pago y archivo.

---

### Cierre (30 s)

**Di:**
> “Con esto queda demostrado el ciclo completo: registro, documentación, IA con control humano,
> radicación, reconocimiento, cobro, conciliación, reporte y archivo seguro. Todo con RBAC,
> auditoría y datos de salud protegidos. El MVP está listo para evolucionar a producción.”

---

## 5. Versión corta de 10 minutos

| Minuto | Escena |
|---|---|
| 0–1 | Login y resumen |
| 1–3 | Registrar caso y subir documento |
| 3–5 | Extraer IA y validar |
| 5–6 | Caso en revisión (Carlos Demo) y resolución |
| 6–8 | Radicar, reconocimiento y pago |
| 8–9 | Alertas y rehabilitación |
| 9–10 | Conciliación, reporte y cierre |

---

## 6. Preguntas que puede hacer el jurado

| Pregunta | Respuesta corta |
|---|---|
| ¿Qué pasa si la IA falla? | El caso cae a `VERIFICACION_MANUAL`, conserva los datos registrados y un humano resuelve. |
| ¿Se guardan diagnósticos? | No. El esquema prohíbe campos clínicos y no se persiste la respuesta cruda. |
| ¿Quién puede cambiar un estado? | Solo el servicio de estados; la API valida transiciones y rol. |
| ¿Cómo evitan duplicados en jobs? | Restricciones únicas y `get_or_create`; los jobs son idempotentes. |
| ¿Cómo prueban el sistema? | 131 pruebas, e2e del flujo crítico, contrato entre apps y smoke de UI. |
| ¿Cómo se configura un plazo? | En **Configuración** o `config/plazos`; aplica sin redeploy. |
| ¿Qué pasa con los documentos clínicos? | Se almacenan, no se envían a IA y se destruyen al archivar. |

---

## 7. Solución de problemas durante la demo

| Síntoma | Acción |
|---|---|
| Login falla | Verificar `demo`/`Demo2026!` o recrear el usuario con el comando de la sección 1. |
| No hay datos demo | `docker compose exec backend python manage.py cargar_demo_mvp` |
| No hay alertas | Ejecutar los jobs: `docker compose exec backend python manage.py shell -c "from apps.scheduler import jobs; jobs.alertas_transcripcion(); jobs.alertas_umbral_dias()"` |
| Error 400 al asociar entidad | La entidad no tiene plazo configurado; usar Sanitas o configurarlo. |
| El correo no llega | En demo el correo se imprime en `docker compose logs backend`. |
| El caso no radica | Verificar checklist completo y estado `VALIDADA`. |
| La IA cae a “verificación manual” | Revisar `docker compose logs backend` por `Fallo Gemini`; puede ser cuota, red, API key o modelo retirado. |
| Gemini responde 404 | Usar `GEMINI_MODEL=gemini-3.5-flash-lite` en `.env` y reiniciar: `docker compose up -d --build backend`. |
| Gemini responde 400 por `response_schema` | El cliente usa `response_json_schema` + validación Pydantic; reconstruir el backend con los cambios actuales. |
| Se perdió la sesión | Volver a `index.html` e iniciar sesión; el refresh token vive en `sessionStorage`. |

---

## 8. Comandos de apoyo (opcional)

```bash
# Estado de servicios
docker compose ps
docker compose logs -f backend

# Recrear datos demo
docker compose exec backend python manage.py cargar_demo_mvp --force

# Verificar salud y login
curl -s http://localhost:8080/api/v1/salud/
curl -s -X POST http://localhost:8080/api/v1/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"demo","password":"Demo2026!"}'
```

> **Nota:** el guion usa datos ficticios. No cargar documentos reales de colaboradores en la demo.
