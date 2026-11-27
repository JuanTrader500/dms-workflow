# Guion de demo — flujo crítico (Fase 2)

> Objetivo: demostrar en **≤ 10 minutos** el ciclo
> **Registro → Checklist → Carga → Extracción IA → Validación → Radicación → TRANSCRITA → Pago**.
> Todo con datos ficticios y `FakeExtractor` (no requiere API key de Gemini).

## 0. Preparación (2 minutos)

```bash
cp .env.example .env          # solo la primera vez
docker compose up --build -d
docker compose ps             # deben verse db, backend y frontend
```

- Aplicación: <http://localhost:8080>
- Swagger: <http://localhost:8080/api/docs/>
- Usuario demo: `auxiliar_admin_personal`
- Contraseña: el valor de `DEMO_PASSWORD` en `.env` (`cambiar-en-demo` por defecto)
- Colaborador ficticio: identificación `1000000001`

> Si no hay usuarios demo, verifique `SEED_DEMO=1` y `DEMO_PASSWORD` en `.env`.

Documento de prueba (PNG ficticio):

```bash
docker compose exec backend python -c "from PIL import Image; Image.new('RGB', (600, 800), 'white').save('/tmp/certificado-demo.png')"
docker compose cp backend:/tmp/certificado-demo.png /tmp/certificado-demo.png
```

## 1. Ingresar

1. Abra <http://localhost:8080>.
2. Inicie sesión con `auxiliar_admin_personal`.
3. Se abre el **Resumen** con los conteos por estado.

**Esperado:** el nombre y el rol aparecen en la barra superior.

## 2. Registrar el caso

1. Ir a **Registrar caso**.
2. **Paso 1:** buscar `1000000001` y elegir al colaborador ficticio.
3. **Paso 2:** tipo `Enfermedad general`, canal `Recepción física`, fecha de inicio (por ejemplo hoy − 2 días).
4. **Paso 3:** confirmar y pulsar **Registrar caso**.

**Esperado:** se abre el detalle del caso con estado `REGISTRADA` y checklist pendiente.

## 3. Cargar el certificado

1. En el panel **Checklist documental**, subir `/tmp/certificado-demo.png` en el ítem `CERTIFICADO_INCAPACIDAD`.
2. Verificar que el ítem pasa a `CARGADO` y el checklist queda completo.

**Esperado:** el panel **Documentos** muestra el archivo, formato `image/png` y “Clínico: No”.

## 4. Extraer con IA y validar

1. En **Documentos**, pulsar **Extraer con IA**.
2. Con `FakeExtractor` la extracción termina en `VALIDADO` con confianza 0.95.
3. Verificar en **Validación de IA** la comparación campo a campo y el aviso “Sin discrepancias operativas”.

**Esperado:** el estado del caso pasa a `VALIDADA`.

> Para simular una discrepancia, cambie `IA_PROVEEDOR=fake` por un extractor que devuelva días distintos;
> el caso pasa a `EN_REVISION_INCONSISTENCIA` y se desbloquea con **Corregir registro** o
> **Marcar extracción errónea** (RF-008).

## 5. Asociar entidad y calcular plazo

1. En **Radicación**, elegir la entidad `Sanitas` y pulsar **Asociar entidad y calcular plazo**.
2. Verificar el canal `Correo` (RN-006) y la fecha límite de transcripción.

**Esperado:** el caso queda listo para radicar (`VALIDADA` + checklist completo).

## 6. Radicar el caso

1. En **Radicación**, completar fecha, número de radicado y adjuntar la evidencia.
2. Pulsar **Radicar caso**.

**Esperado:** el caso pasa a `TRANSCRITA`, se crea la radicación y se registra la auditoría.

## 7. Reconocimiento económico

1. En **Reconocimiento económico**, escribir un IBC (por ejemplo `3000000`) y pulsar **Calcular reconocimiento**.
2. Verificar el desglose por tramos: días 1–2 al 100 % (SERTESA), días 3–90 al 67 % (EPS), etc.

**Esperado:** se guarda el desglose y se puede recalcular sin redeploy (RNF-008).

## 8. Respuesta de la entidad y cierre

1. En **Radicación → Respuesta de la entidad**, elegir `Pagada` y registrar.
2. Revisar la **Línea de tiempo** de auditoría.

**Esperado:** el estado final es `PAGADA` y la auditoría muestra registro, carga, extracción, asociación,
reconocimiento, radicación y respuesta.

## Verificación rápida por API (opcional)

```bash
curl -s http://localhost:8080/api/v1/salud/
# {"estado":"ok"}

TOKEN=$(curl -s -X POST http://localhost:8080/api/v1/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"auxiliar_admin_personal","password":"cambiar-en-demo"}' \
  | python -c 'import sys,json; print(json.load(sys.stdin)["access"])')

curl -s -H "Authorization: Bearer $TOKEN" \
  http://localhost:8080/api/v1/incapacidades/resumen/

curl -s -H "Authorization: Bearer $TOKEN" \
  http://localhost:8080/api/v1/ia/estado/
# {"proveedor":"fake","disponible":true,...}
```

## Solución de problemas

| Síntoma | Causa probable | Acción |
|---|---|---|
| “Credenciales inválidas” | `SEED_DEMO`/`DEMO_PASSWORD` no cargados | `docker compose exec backend python manage.py cargar_semillas` |
| “Faltan documentos” al radicar | Checklist incompleto | Subir los ítems pendientes y **Validar completitud** |
| “IA no disponible / cupo agotado” | `IA_LIMITE_DIARIO=0` o extractor caído | Continuar en verificación manual; es el comportamiento esperado |
| El correo no llega | `EMAIL_BACKEND` de consola | Ver `docker compose logs backend` |
| El caso no pasa a `VALIDADA` | Extracción en revisión | Resolver la discrepancia en el panel IA |
