# Guion de demo — MVP completo (Fases 0–3)

> Objetivo: demostrar en **≤ 15 minutos** el ciclo completo:
> **Registro → Checklist → Carga → IA → Validación → Radicación → Cobro → Conciliación → Reporte**.
> Todo con datos ficticios y `FakeExtractor` (no requiere API key de Gemini).

## 0. Preparación (2 minutos)

```bash
cp .env.example .env          # solo la primera vez
docker compose up --build -d
docker compose ps             # deben verse db, backend y frontend
```

- Aplicación: <http://localhost:8080>
- Swagger: <http://localhost:8080/api/docs/>
- Usuario demo: `demo`
- Contraseña: `Demo2026!`
- Usuario sembrado alternativo: `auxiliar_admin_personal` / `cambiar-en-demo`
- Guion completo y datos de prueba: [`GUION_DEMO.md`](../GUION_DEMO.md)

Cargar datos de demostración (cinco casos en distintos estados, una conciliación y un reporte):

```bash
docker compose exec backend python manage.py cargar_demo_mvp
# Si ya existen y quiere recrearlos:
docker compose exec backend python manage.py cargar_demo_mvp --force
```

El comando es idempotente y crea:

| Caso | Estado | Para mostrar |
|---|---|---|
| Colaborador 2000000001 | `PAGADA` | Cobro, conciliación y reporte |
| Colaborador 2000000002 | `COBRADA` | Seguimiento de cobro y alertas |
| Colaborador 2000000003 | `VALIDADA` | Detalle, concepto de rehabilitación y radicación |
| Colaborador 2000000001 (antiguo) | `VALIDADA` con alertas | Alertas de transcripción, umbral 150 y rehabilitación |
| Colaborador 2000000004 | `EN_REVISION_INCONSISTENCIA` | Panel de discrepancias y resolución humana |

## 1. Ingresar

1. Abra <http://localhost:8080>.
2. Inicie sesión con `demo` / `Demo2026!`.
3. Se abre el **Resumen** con conteos por estado y alertas.

**Esperado:** el nombre y el rol aparecen en la barra superior.

## 2. Registrar un caso desde cero

1. Ir a **Registrar caso**.
2. **Paso 1:** buscar `1000000001` y elegir al colaborador ficticio.
3. **Paso 2:** tipo `Enfermedad general`, canal `Recepción física`, fecha de inicio (hoy − 2 días).
4. **Paso 3:** confirmar y pulsar **Registrar caso**.

**Esperado:** se abre el detalle con estado `REGISTRADA` y checklist pendiente.

## 3. Cargar el certificado

1. En **Checklist documental**, subir `reportes demo/certificado-incapacidad-demo.pdf` en el ítem `CERTIFICADO_INCAPACIDAD`.
2. Verificar que el ítem pasa a `CARGADO`.

La carpeta [`reportes demo/`](../reportes%20demo/) también contiene:

- `certificado-incapacidad-demo-2.pdf`
- `soporte-radicacion-demo.pdf`
- `epicrisis-clinica-demo.pdf` (clínico: no se envía a IA y se destruye al archivar)

## 4. Extraer con IA y validar

1. En **Documentos**, pulsar **Extraer con IA**.
2. Con `FakeExtractor` la extracción termina en `VALIDADO` con confianza 0.95.
3. Revisar en **Validación de IA** la comparación campo a campo.

**Esperado:** el caso pasa a `VALIDADA`.

> Para ver una discrepancia use el caso preparado **Carlos Demo**: queda en
> `EN_REVISION_INCONSISTENCIA` y se desbloquea con **Corregir registro** o **Marcar extracción errónea**.

## 5. Asociar entidad y radicar

1. En **Radicación**, elegir la entidad `Sanitas` y pulsar **Asociar entidad y calcular plazo**.
2. Verificar el canal `Correo` (RN-006) y la fecha límite.
3. Completar fecha, número de radicado y adjuntar la evidencia.
4. Pulsar **Radicar caso**.
5. En la tabla de radicaciones, columna **Evidencia**, pulsar **Ver**.

**Esperado:** el caso pasa a `TRANSCRITA`.

## 6. Reconocimiento económico

1. En **Reconocimiento económico**, escribir un IBC (por ejemplo `3000000`).
2. Pulsar **Calcular reconocimiento**.
3. Verificar el desglose: días 1–2 al 100 % (SERTESA), días 3–90 al 67 % (EPS), etc.

## 7. Respuesta de la entidad y archivo

1. En **Radicación → Respuesta de la entidad**, elegir `Pagada` y registrar.
2. Verificar la **Línea de tiempo** de auditoría.
3. Si el caso queda `PAGADA`, aparece **Archivar y destruir clínicos**.

**Esperado:** estado `PAGADA` y auditoría completa.

## 8. Rechazo y resubsanación (RF-012)

1. En un caso `TRANSCRITA`, responder `Rechazada` con causal.
2. Verificar el estado `RECHAZADA`.
3. Pulsar **Resubsanar caso**.

**Esperado:** vuelve a `VALIDADA` o `DOC_INCOMPLETA` según el checklist y la IA.

## 9. Concepto de rehabilitación (RF-015)

1. Abrir un caso con 90 días o más (los datos demo incluyen uno con alerta al día 150).
2. En **Concepto de rehabilitación**, elegir resultado y fecha.
3. Guardar.

**Esperado:** el concepto queda registrado y la alerta de rehabilitación se marca atendida.

## 10. Alertas y notificaciones (RF-013/014/015)

1. Ir a **Alertas**.
2. Revisar alertas abiertas (transcripción, umbral, rehabilitación).
3. Pulsar **Atender** en una alerta y **Marcar leída** en una notificación.

**Esperado:** la alerta desaparece de la lista de abiertas.

## 11. Cartera y seguimiento de cobro (RF-016/018/019)

1. Ir a **Cobro**.
2. Ver los casos en `TRANSCRITA`, `COBRADA` y `PAGADA`.
3. Registrar un seguimiento con saldo y evidencia.
4. Elegir estado `Pagado` para cerrar un caso `COBRADA`.

**Esperado:** el caso pasa a `PAGADA` y se crea el registro de seguimiento.

## 12. Conciliación contable (RF-022)

1. Ir a **Conciliación**.
2. Escribir el periodo actual y una línea con la identificación del caso pagado y un valor:
   `2000000001,300000`.
3. Pulsar **Conciliar**.

**Esperado:** la consignación aparece como **Identificada** y vinculada al caso.

## 13. Reporte de ausentismo (RF-021)

1. Ir a **Reportes**.
2. Elegir el periodo actual y pulsar **Generar reporte**.
3. Pulsar **Descargar** (CSV) y **Enviar**.

**Esperado:** reporte generado, descargable y marcado como enviado al SG-SST.

## 14. Configuración sin redeploy (RNF-008)

1. Ir a **Configuración**.
2. Cambiar `DIAS_ALERTA_PREVIA_TRANSCRIPCION` o el porcentaje de un tramo.
3. Guardar y recalcular un reconocimiento para ver el efecto.

**Esperado:** el cambio se aplica sin reiniciar el backend y queda auditado.

## Verificación rápida por API (opcional)

```bash
curl -s http://localhost:8080/api/v1/salud/
# {"estado":"ok"}

TOKEN=$(curl -s -X POST http://localhost:8080/api/v1/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"demo","password":"Demo2026!"}' \
  | python -c 'import sys,json; print(json.load(sys.stdin)["access"])')

curl -s -H "Authorization: Bearer $TOKEN" \
  http://localhost:8080/api/v1/incapacidades/resumen/
```

## Solución de problemas

| Síntoma | Causa probable | Acción |
|---|---|---|
| “Credenciales inválidas” | `SEED_DEMO`/`DEMO_PASSWORD` no cargados | `docker compose exec backend python manage.py cargar_semillas` |
| No hay casos demo | No se ejecutó el comando | `docker compose exec backend python manage.py cargar_demo_mvp` |
| “Faltan documentos” al radicar | Checklist incompleto | Subir los ítems pendientes y **Validar completitud** |
| “IA no disponible / cupo agotado” | `IA_LIMITE_DIARIO=0` o extractor caído | Continuar en verificación manual; es el comportamiento esperado |
| El correo no llega | `EMAIL_BACKEND` de consola | Ver `docker compose logs backend` |
| El caso no pasa a `VALIDADA` | Extracción en revisión | Resolver la discrepancia en el panel IA |
| Error 400 al asociar entidad | Entidad sin plazo configurado | Configurar `config/plazos` o usar Sanitas/Salud Total |
