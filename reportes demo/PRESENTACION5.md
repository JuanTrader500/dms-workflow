# PRESENTACION5 — Valentina Ríos

> **Objetivo:** ensayar de principio a fin la validación con IA usando el PDF
> `PRESENTACION5.pdf` y los datos exactos de esta persona.
> Esta prueba está pensada para repetirla antes de la presentación en vivo.

## 1. Datos exactos

| Dato | Valor |
|---|---|
| PDF | `PRESENTACION5.pdf` |
| Código del documento | `PRES-005` |
| Nombre | Valentina Ríos |
| Identificación | `3000000005` |
| Cargo | Coordinadora de logística |
| Tipo de caso | `ENFERMEDAD_GENERAL` |
| Entidad | `Sanitas` |
| Fecha de inicio | `2026-11-20` |
| Fecha de fin | `2026-11-29` |
| Días | `10` |
| Fecha de remisión | `2026-11-21` |
| IBC para reconocimiento | `5000000` |
| Radicado de prueba | `R-PRES-005` |
| Línea de conciliación | `3000000005,5000000` |

> Todos los documentos y datos son ficticios. No cargar información real de colaboradores.

## 2. Precondiciones

- [ ] Aplicación arriba en <http://localhost:8080>.
- [ ] Usuario `demo` / `Demo2026!` funcionando.
- [ ] La persona `3000000005` existe en la base de datos.
- [ ] El archivo `reportes demo/PRESENTACION5.pdf` está disponible.
- [ ] Gemini real está configurado (`IA_PROVEEDOR=real` o `gemini`, `GEMINI_API_KEY` válida).
- [ ] Backend reiniciado con `GEMINI_MODEL=gemini-3.5-flash-lite`.

Si recreaste los volúmenes, vuelve a crear las personas y los usuarios con la sección
**“2.1 Preparación limpia”** de [`../GUION_DEMO.md`](../GUION_DEMO.md).

## 3. Ruta rápida: validar la IA (5–7 minutos)

1. Entra con `demo` / `Demo2026!`.
2. Abre **Registrar caso**.
3. Busca `3000000005` y selecciona **Valentina Ríos**.
4. Completa:
   - Tipo: `Enfermedad general`
   - Canal: `Recepción física`
   - Fecha de inicio: `20/11/2026`
   - Fecha de fin: `29/11/2026`
   - Fecha de expedición: `20/11/2026`
   - Fecha de remisión: `21/11/2026`
5. Pulsa **Registrar caso**.
6. En **Checklist documental**, sube `PRESENTACION5.pdf` en
   `CERTIFICADO_INCAPACIDAD` y pulsa **Subir**.
7. Pulsa **Validar completitud** y verifica que el checklist quede completo.
8. En **Documentos**, pulsa **Extraer con IA**.
9. Espera la respuesta de Gemini.

### Resultado esperado

| Campo | Valor extraído |
|---|---|
| Nombre | Valentina Ríos |
| Identificación | `3000000005` |
| Fecha de inicio | `2026-11-20` |
| Fecha de fin | `2026-11-29` |
| Días | `10` |
| Entidad emisora | `Sanitas EPS` |
| Estado | `VALIDADO` |
| Confianza | cercana a `1.0` |
| Discrepancias | ninguna |
| Estado del caso | `VALIDADA` |

Si el panel muestra `EN_REVISION`, revisa que las fechas y el nombre del caso coincidan
exactamente con la tabla anterior.

## 4. Ruta completa: demo de 15 minutos

1. Realiza la ruta rápida hasta dejar el caso en `VALIDADA`.
2. En **Radicación**, asocia la entidad `Sanitas`.
   - Esperado: plazo de transcripción de 1095 días y canal correo.
3. Adjunta `PRESENTACION5.pdf` como evidencia, usa el radicado `R-PRES-005` y pulsa
   **Radicar caso**.
   - Esperado: caso `TRANSCRITA`.
   - En la tabla de radicaciones, columna **Evidencia**, pulsa **Ver**.
4. En **Reconocimiento económico**, usa IBC `5000000` y calcula.
   - Esperado: desglose por tramos con responsables.
5. En **Radicación → Respuesta de la entidad**, registra `ACEPTADA`.
   - Esperado: caso `COBRADA`.
6. Abre **Cobro**, registra estado `Pagado` y saldo `0`.
   - Esperado: caso `PAGADA`.
7. En **Conciliación**, usa `3000000005,5000000` en el periodo actual.
   - Esperado: consignación identificada y vinculada al caso.
8. En **Reportes**, genera y descarga el reporte del mes actual.
9. Opcional: repite el flujo de rechazo/resubsanación antes de aceptar.

## 5. Ensayo en voz alta

**Di mientras registras:**
> “El registro valida que Valentina Ríos esté registrada y activa, calcula los días y crea el checklist
> documental. Después subimos el certificado y la IA compara los datos del documento
> contra los datos registrados.”

**Di antes de extraer:**
> “La IA solo recibe el certificado, nunca documentos clínicos. Si hay una diferencia,
> el caso se bloquea para revisión humana; no se acepta automáticamente.”

**Di al terminar:**
> “El resultado queda validado, auditado y listo para radicación, reconocimiento y cobro.”

## 6. Checklist de ensayo

- [ ] Caso creado con la persona correcta.
- [ ] PDF `PRESENTACION5.pdf` cargado.
- [ ] Checklist completo.
- [ ] Extracción IA con los seis campos correctos.
- [ ] Caso en `VALIDADA`.
- [ ] Radicación, reconocimiento y cobro probados al menos una vez.
- [ ] Conciliación y reporte probados al menos una vez.

## 7. Si algo falla

| Síntoma | Revisión |
|---|---|
| La IA cae a verificación manual | `docker compose logs backend` y buscar `Fallo Gemini` o errores 400/404. |
| Gemini responde 404 | Verificar `GEMINI_MODEL=gemini-3.5-flash-lite` y reiniciar backend. |
| Aparece una discrepancia | Comparar nombre, identificación, fechas y días con la sección 1. |
| El checklist no queda completo | Verificar que el documento se subió como `CERTIFICADO_INCAPACIDAD`. |
| No aparece la persona | Revisar que exista `3000000005` en la base y esté activa. |
| Se perdió la sesión | Volver a `index.html` e ingresar de nuevo. |
