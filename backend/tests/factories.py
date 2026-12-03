"""Factories reutilizables para todas las pruebas (Fase 0, Frente G).

Regla: solo el dueño de QA agrega factories. Los frentes crean sus propios
archivos `test_*.py` y usan estas factorías.
"""

from __future__ import annotations

import datetime as dt
from decimal import Decimal

import factory
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.core.enums import (
    CanalRecepcion,
    EstadoCaso,
    EstadoItem,
    EstadoValidacion,
    ResponsablePago,
    RolUsuario,
    TipoAlerta,
    TipoCaso,
    TipoDocumento,
    TipoEntidad,
)

Usuario = get_user_model()


class UsuarioFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Usuario
        skip_postgeneration_save = True

    username = factory.Sequence(lambda n: f"usuario{n}")
    email = factory.LazyAttribute(lambda o: f"{o.username}@demo.local")
    rol = RolUsuario.AUXILIAR_ADMIN_PERSONAL

    @factory.post_generation
    def password(obj, create, extracted, **kwargs):
        if not create:
            return
        obj.set_password(extracted or "x")
        obj.save(update_fields=["password"])


class ColaboradorFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "usuarios.Colaborador"

    identificacion = factory.Sequence(lambda n: f"100000{n:04d}")
    nombre = factory.Sequence(lambda n: f"Colaborador Ficticio {n}")
    cargo = "Operario"
    activo = True


class EntidadFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "entidades.EntidadEPSARL"

    nombre = factory.Sequence(lambda n: f"Entidad {n}")
    tipo = TipoEntidad.EPS
    transcripcion_por_correo = False


class PlazoTranscripcionFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "entidades.PlazoTranscripcion"

    entidad = factory.SubFactory(EntidadFactory)
    tipo_caso = None
    plazo_dias = 30


class IncapacidadFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "incapacidades.Incapacidad"

    colaborador = factory.SubFactory(ColaboradorFactory)
    tipo_caso = TipoCaso.ENFERMEDAD_GENERAL
    canal = CanalRecepcion.RECEPCION_FISICA
    estado = EstadoCaso.REGISTRADA
    fecha_inicio = factory.LazyFunction(lambda: timezone.localdate() - dt.timedelta(days=2))
    fecha_fin = None
    fecha_remision = None


class ReglaDocumentalFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "incapacidades.ReglaDocumental"

    tipo_caso = TipoCaso.ENFERMEDAD_GENERAL
    tipo_documento = TipoDocumento.CERTIFICADO_INCAPACIDAD
    obligatorio = True


class ChecklistDocumentalFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "incapacidades.ChecklistDocumental"

    incapacidad = factory.SubFactory(IncapacidadFactory)
    completo = False


class ItemChecklistFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "incapacidades.ItemChecklist"

    checklist = factory.SubFactory(ChecklistDocumentalFactory)
    tipo_requerido = TipoDocumento.CERTIFICADO_INCAPACIDAD
    estado = EstadoItem.PENDIENTE


class DocumentoSoporteFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "documentos.DocumentoSoporte"

    incapacidad = factory.SubFactory(IncapacidadFactory)
    nombre_archivo = "certificado.pdf"
    formato = "application/pdf"
    tipo_documento = TipoDocumento.CERTIFICADO_INCAPACIDAD
    hash_sha256 = "0" * 64


class DatosExtraidosFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "ia.DatosExtraidos"

    documento = factory.SubFactory(DocumentoSoporteFactory)
    nombre_colaborador = factory.LazyAttribute(lambda o: o.documento.incapacidad.colaborador.nombre)
    numero_identificacion = factory.LazyAttribute(
        lambda o: o.documento.incapacidad.colaborador.identificacion
    )
    fecha_inicio = factory.LazyAttribute(lambda o: o.documento.incapacidad.fecha_inicio)
    dias_incapacidad = 3
    confianza = 0.95
    estado = EstadoValidacion.PENDIENTE


class ParametroReconocimientoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "core.ParametroReconocimiento"

    dia_desde = 1
    dia_hasta = None
    porcentaje = Decimal("100")
    responsable = ResponsablePago.SERTESA


class AlertaPlazoFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "incapacidades.AlertaPlazo"

    incapacidad = factory.SubFactory(IncapacidadFactory)
    tipo = TipoAlerta.UMBRAL_DIAS
    umbral_dias = 90
