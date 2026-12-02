#!/usr/bin/env python
"""Prueba de carga ligera del MVP (RF-004, RNF-004).

Crea 50 casos y mide 10 usuarios contra los endpoints de lectura del tablero.
Usar sobre una base de datos desechable:

    cd backend
    python manage.py migrate
    python ../scripts/carga_ligera.py

No es una prueba de CI; imprime métricas para el acta de Fase 4.
"""

from __future__ import annotations

import os
import statistics
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

import django  # noqa: E402

django.setup()

from rest_framework.test import APIClient  # noqa: E402

from tests.factories import IncapacidadFactory, UsuarioFactory  # noqa: E402

CASOS = 50
USUARIOS = 10
REPETICIONES = 10


def medir(cliente: APIClient, ruta: str) -> float:
    inicio = time.perf_counter()
    respuesta = cliente.get(ruta)
    assert respuesta.status_code < 400, respuesta.status_code
    return (time.perf_counter() - inicio) * 1000


def resumen(nombre: str, tiempos: list[float]) -> dict:
    ordenados = sorted(tiempos)
    return {
        "escenario": nombre,
        "n": len(tiempos),
        "media_ms": round(statistics.mean(tiempos), 2),
        "p95_ms": round(ordenados[int(len(ordenados) * 0.95) - 1], 2),
        "max_ms": round(max(tiempos), 2),
    }


def main() -> None:
    for _ in range(CASOS):
        IncapacidadFactory()
    usuarios = [UsuarioFactory() for _ in range(USUARIOS)]

    base = APIClient()
    base.force_authenticate(usuarios[0])
    for _ in range(5):
        medir(base, "/api/v1/incapacidades/resumen/")
    tiempos_base = [medir(base, "/api/v1/incapacidades/resumen/") for _ in range(20)]

    clientes = []
    for usuario in usuarios:
        cliente = APIClient()
        cliente.force_authenticate(usuario)
        clientes.append(cliente)
    for cliente in clientes:
        medir(cliente, "/api/v1/incapacidades/resumen/")
    tiempos_multi = [
        medir(clientes[indice % USUARIOS], "/api/v1/incapacidades/resumen/")
        for indice in range(USUARIOS * REPETICIONES)
    ]

    filas = [resumen("1 usuario", tiempos_base), resumen(f"{USUARIOS} usuarios", tiempos_multi)]
    for fila in filas:
        print(fila)
    degradacion = (
        (filas[1]["media_ms"] - filas[0]["media_ms"]) / filas[0]["media_ms"] * 100
        if filas[0]["media_ms"]
        else 0
    )
    print(f"Degradación media: {degradacion:.1f}% (criterio Orientativo: <= 20%)")


if __name__ == "__main__":
    main()
