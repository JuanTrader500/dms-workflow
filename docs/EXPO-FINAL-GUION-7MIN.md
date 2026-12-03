# EXPO FINAL — Guion cronometrado

## DMS Workflow · Gestión de incapacidades

**Duración objetivo:** 6:40 · **Máximo:** 7:00 · **Momentos:** 6
**Documento de apoyo:** [`EXPO-FINAL-BASE-EXPOSICION.md`](EXPO-FINAL-BASE-EXPOSICION.md)

> El texto hablado son ~650 palabras (≈5 minutos a 130 palabras por minuto). Los 6:40 incluyen pausas, señalamientos de pantalla y transiciones. Si hablas rápido, acorta las pausas; no agregues contenido nuevo.
>
> Regla de oro: no leer la pantalla. Usar la interfaz como evidencia y mantener el ritmo.
> Las frases entre corchetes son indicaciones de escena; no se leen.

---

## Preparación previa

- Stack levantado y datos demo cargados.
- Pestañas abiertas: Resumen, Casos, un caso `EN_REVISION_INCONSISTENCIA`, un caso `PAGADA`, Alertas y Configuración.
- Usuario demo probado.
- Capturas de respaldo listas por si falla la demo en vivo.
- Cronómetro visible.

---

## Mapa de tiempos

| Momento | Tema | Inicio | Fin | Duración |
|---|---|---|---|---|
| 1 | Problema y propuesta | 0:00 | 0:45 | 45 s |
| 2 | Arquitectura y estrategia | 0:45 | 1:35 | 50 s |
| 3 | Flujo crítico | 1:35 | 2:55 | 80 s |
| 4 | IA segura y decisión humana | 2:55 | 4:05 | 70 s |
| 5 | Integridad y operación | 4:05 | 5:20 | 75 s |
| 6 | Resultados y cierre | 5:20 | 6:40 | 80 s |

---

## Momento 1 — Problema y propuesta

**0:00–0:45**

**Pantalla:** Resumen, con casos por estado y alertas.

**Guion:**

> Una incapacidad médica parece un documento. En realidad, es un proceso que puede durar semanas y pasar por siete roles: el colaborador, administración de personal, la EPS o ARL, cartera, contabilidad, jurídica y gestión documental.
>
> En el camino se pierden documentos, se vencen plazos y nadie sabe con certeza quién cambió qué. DMS Workflow convierte ese proceso disperso en un flujo único, trazable y auditable.
>
> Nuestra meta no fue hacer un formulario más grande, sino una **cadena de custodia alrededor del caso**.

**Transición:**

> Para sostener ese flujo, veamos cómo está construido.

---

## Momento 2 — Arquitectura y estrategia de trabajo

**0:45–1:35**

**Pantalla:** Diagrama de arquitectura o Swagger; si no hay diagrama, el Resumen.

**Guion:**

> La arquitectura tiene tres servicios: PostgreSQL, Django con DRF y Nginx sirviendo HTML, CSS y JavaScript modular. Es un **monolito modular**: cada dominio es una app y los límites son claros, pero las transacciones siguen siendo simples.
>
> La decisión de gestión más importante fue la **Fase 0**. Antes de programar funcionalidades, congelamos contratos, partimos los archivos compartidos y creamos CI y CODEOWNERS. Solo entonces abrimos ocho frentes en paralelo. Eso evitó que el equipo se bloqueara resolviendo merges.
>
> También documentamos un cambio respecto al SRS: el SRS hablaba de FastAPI y usamos Django/DRF. Los requisitos y el modelo de dominio no cambiaron; fue una decisión de implementación explícita.

**Transición:**

> Con esa base, el siguiente paso es entender el recorrido real de un caso.

---

## Momento 3 — Flujo crítico del negocio

**1:35–2:55**

**Pantalla:** Casos → detalle de un caso. Señalar estados, checklist y botones principales.

**Guion:**

> El corazón del sistema es el ciclo de vida del caso.
>
> Todo empieza en **REGISTRADA**, con un checklist dinámico según el tipo de incapacidad. Si falta un documento, el caso pasa a **DOC_INCOMPLETA** y se emite un aviso de subsanación.
>
> Cuando el checklist está completo, se cargan los documentos y empieza la validación con IA. Si los datos coinciden y la confianza es suficiente, el caso pasa a **VALIDADA**. Luego se asocia la entidad, se calcula el plazo de transcripción, se radica con evidencia y el caso queda **TRANSCRITA**.
>
> La respuesta de la entidad decide el resto: aceptada pasa a **COBRADA**, pagada a **PAGADA** y rechazada a **RECHAZADA**, desde donde se puede resubsanar.
>
> Cada estado tiene reglas y guardas. No se puede saltar de REGISTRADA a PAGADA. Al final se calcula el reconocimiento, se hace seguimiento de cobro, se concilia y se archiva. Al archivar, se destruyen los documentos clínicos.

**Transición:**

> Y aquí aparece la decisión más sensible: qué hace la IA y qué no.

---

## Momento 4 — IA segura y decisión humana

**2:55–4:05**

**Pantalla:** Panel de Validación de IA de un caso con discrepancia.

**Guion:**

> Solo el certificado de incapacidad se envía al modelo. La historia clínica y la epicrisis se almacenan, pero nunca salen hacia la IA.
>
> El esquema es cerrado: si el modelo devuelve un campo que no declaramos, se descarta; y no guardamos la respuesta cruda. Si la confianza baja de 0.85 o aparece una discrepancia, el caso se bloquea en **EN_REVISION_INCONSISTENCIA** y no se puede radicar hasta que una persona lo resuelva.
>
> Si la IA falla o se agota el cupo, el caso sigue por verificación manual, sin perder datos. En la demo usamos `FakeExtractor` para que todo sea reproducible.
>
> La regla es simple: **la IA propone, el dominio valida y la persona decide**.

**Transición:**

> Esa decisión solo funciona si el resto del sistema es igual de confiable.

---

## Momento 5 — Integridad, trazabilidad y operación

**4:05–5:20**

**Pantalla:** Línea de tiempo de auditoría y pantalla de Configuración.

**Guion:**

> Cada cambio pasa por una sola máquina de estados y por un registro de auditoría inmutable. No se puede actualizar ni borrar una entrada de auditoría; la línea de tiempo del caso es una funcionalidad, no un log oculto.
>
> Las operaciones críticas van en transacciones. Los jobs de alertas, reportes y escalamiento son idempotentes: si se reintentan, no duplican alertas. Las notificaciones primero se guardan en sistema y luego intentan correo con reintentos; si el correo falla, el aviso no se pierde.
>
> Y los parámetros de plazos, umbrales y tramos se editan desde la interfaz sin redeploy, con caché invalidada al guardar.

**Transición:**

> Con eso, llegamos al resultado y a lo que todavía falta.

---

## Momento 6 — Resultados, límites y cierre

**5:20–6:40**

**Pantalla:** Alertas, Cobro/Reportes y, si se alcanza, Configuración.

**Guion:**

> El resultado es un MVP completo y demostrable: tres servicios, flujo de punta a punta, 131 pruebas verdes, CI con lint, formato, migraciones, OpenAPI y pruebas, y datos de demo en un comando. También probamos carga ligera y revisamos seguridad.
>
> Lo que falta es operación real: TLS, SMTP, Gemini real y backups. No lo escondemos: el MVP está listo para demostrar, no para producción sin ese endurecimiento.
>
> La idea final es que DMS Workflow no es un CRUD: es una cadena de custodia.
>
> **La IA acelera, pero el estado, la auditoría y la persona sostienen la confianza.**
>
> Gracias.

---

## Plan B si falla la demo en vivo

1. No detenerse a depurar frente al público.
2. Cambiar a capturas de respaldo y mantener el mismo guion.
3. Si falla la IA, decir: “este es exactamente el escenario de verificación manual que el sistema soporta”.
4. Si falla el backend, explicar la arquitectura y el flujo con el diagrama; el contenido de los momentos 2 a 5 no depende de la pantalla.

---

## Control de tiempo

| Si vas en... | Deberías estar en... |
|---|---|
| 1:35 | Momento 3 |
| 2:55 | Momento 4 |
| 4:05 | Momento 5 |
| 5:20 | Momento 6 |
| 6:40 | Cierre |

Si te retrasas:

- Acorta el paso a paso del momento 3; conserva estados y guardas.
- No elimines el momento 4: es la decisión más importante.
- En el momento 6, reduce la lista de pendientes a una frase.

---

## Preguntas frecuentes fuera del tiempo

**¿Por qué Django y no FastAPI?**
Fue una decisión de implementación documentada. Django/DRF aporta ORM, migraciones, auth, permisos, admin y pruebas; el dominio y los requisitos se mantuvieron.

**¿Por qué monolito y no microservicios?**
El equipo y el alcance no justificaban la complejidad. El monolito modular conserva límites por app, transacciones simples y una ruta de migración futura.

**¿La IA puede ver datos clínicos?**
No. Solo el certificado es extraíble; historia clínica y epicrisis nunca se envían. Además, el esquema es cerrado y no se guarda la respuesta cruda.

**¿Qué pasa si la IA falla?**
El caso pasa a verificación manual sin perder datos. La demo usa `FakeExtractor` para ser reproducible.

**¿Cómo evitan alertas duplicadas?**
Jobs idempotentes con `get_or_create` y restricciones únicas.

**¿Qué falta para producción?**
TLS/HSTS, SMTP real, Gemini real, backups, usuario no root y endurecimiento de infraestructura.

**¿Por qué no React?**
El alcance no requería una SPA. HTML/CSS/JS modular mantiene el despliegue simple; la API está separada y una SPA podría agregarse después.
