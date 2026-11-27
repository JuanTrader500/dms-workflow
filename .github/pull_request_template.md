## Descripción

<!-- Qué hace este PR y por qué. -->

## Requisitos

- RF/RN:
- Frente / fase:
- Criterios de aceptación (CA):

## Archivos tocados

<!-- Lista corta. Recuerda que los archivos congelados requieren aprobación del dueño. -->

## Cómo probarlo

```bash
cd backend
pytest tests/...
```

## Checklist

- [ ] Título con `tipo(alcance): descripción (RF-xxx)`.
- [ ] No toca archivos congelados (o tiene aprobación del dueño).
- [ ] No edita migraciones ya mergeadas.
- [ ] No edita tests de otro frente.
- [ ] `ruff check .`, `black --check .`, `pytest` y `makemigrations --check --dry-run` en verde.
- [ ] Auditoría registrada en cada escritura.
- [ ] Sin datos clínicos en BD, logs ni respuestas.
- [ ] Revisado por alguien de otro frente.
