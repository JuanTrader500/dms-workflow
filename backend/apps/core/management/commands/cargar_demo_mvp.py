"""Carga datos ficticios para una demo completa del MVP (opcional).

Uso:
    python manage.py cargar_demo_mvp
    python manage.py cargar_demo_mvp --force   # borra y recrea los casos demo

No sustituye a las semillas de configuración; es solo para presentaciones.
"""

from __future__ import annotations

import base64
import datetime as dt
from decimal import Decimal

import pymupdf as fitz
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.auditoria.services.registrar import registrar
from apps.cobro.models import RequerimientoCobro, SeguimientoCobro
from apps.cobro.services.reconocimiento import guardar_reconocimiento
from apps.conciliacion.models import ConciliacionContable
from apps.conciliacion.services.conciliar import cruzar_pagos
from apps.core.enums import (
    CanalRecepcion,
    EstadoCaso,
    EstadoItem,
    EstadoValidacion,
    ResultadoConcepto,
    TipoCaso,
    TipoDocumento,
)
from apps.documentos.models import DocumentoSoporte
from apps.entidades.models import EntidadEPSARL
from apps.ia.models import DatosExtraidos
from apps.incapacidades.models import Incapacidad
from apps.incapacidades.services.checklist import generar_checklist
from apps.incapacidades.services.rehabilitacion import registrar_concepto
from apps.reportes.services.ausentismo import generar_reporte
from apps.scheduler.jobs import alertas_transcripcion, alertas_umbral_dias
from apps.usuarios.models import Colaborador

IDENTIFICACIONES = ("2000000001", "2000000002", "2000000003", "2000000004")
PNG_DEMO = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


class Command(BaseCommand):
    help = "Carga casos ficticios en distintos estados para demostrar el MVP."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Recrea los casos demo.")

    @transaction.atomic
    def handle(self, *args, **opciones):
        call_command("cargar_semillas", verbosity=0)
        demo = Incapacidad.objects.filter(colaborador__identificacion__in=IDENTIFICACIONES)
        if demo.exists() and not opciones["force"]:
            self.stdout.write(
                self.style.WARNING("Los datos demo ya existen. Use --force para recrearlos.")
            )
            return
        if demo.exists():
            demo.delete()

        hoy = timezone.localdate()
        colaboradores = [
            self._colaborador(ident, nombre)
            for ident, nombre in zip(
                IDENTIFICACIONES,
                ("Ana Demo", "Luis Demo", "Marta Demo", "Carlos Demo"),
                strict=True,
            )
        ]
        sanitas = EntidadEPSARL.objects.get(nombre="Sanitas")
        salud_total = EntidadEPSARL.objects.get(nombre="Salud Total")

        pagada = self._caso(
            colaboradores[0],
            TipoCaso.ENFERMEDAD_GENERAL,
            hoy - dt.timedelta(days=1),
            hoy,
            EstadoCaso.PAGADA,
            sanitas,
            hoy + dt.timedelta(days=1000),
            etiqueta="PAGADA",
        )
        self._documentos(pagada, [TipoDocumento.CERTIFICADO_INCAPACIDAD, TipoDocumento.EPICRISIS])
        self._datos_ia(pagada, EstadoValidacion.VALIDADO)
        guardar_reconocimiento(pagada, ibc="3000000")
        self._radicacion(pagada, "R-DEMO-1", "PAGADA")
        self._seguimiento(pagada, "EN_GESTION", "0")
        registrar(accion="DEMO_CARGA", incapacidad=pagada, detalle={"estado": "PAGADA"})

        cobrada = self._caso(
            colaboradores[1],
            TipoCaso.ACCIDENTE_TRANSITO,
            hoy - dt.timedelta(days=1),
            hoy,
            EstadoCaso.COBRADA,
            salud_total,
            hoy + dt.timedelta(days=10),
            etiqueta="COBRADA",
        )
        self._documentos(cobrada, [TipoDocumento.CERTIFICADO_INCAPACIDAD, TipoDocumento.FURIPS])
        self._datos_ia(cobrada, EstadoValidacion.VALIDADO)
        guardar_reconocimiento(cobrada, ibc="2400000")
        self._radicacion(cobrada, "R-DEMO-2", "ACEPTADA")
        self._seguimiento(cobrada, "EN_GESTION", "2400000")
        self._requerimiento(
            cobrada, "La entidad no ha conciliado el pago.", "Artículo 2 Ley 776 de 2002."
        )

        validada = self._caso(
            colaboradores[2],
            TipoCaso.ENFERMEDAD_GENERAL,
            hoy - dt.timedelta(days=2),
            hoy,
            EstadoCaso.VALIDADA,
            sanitas,
            hoy + dt.timedelta(days=1000),
            etiqueta="VALIDADA",
        )
        self._documentos(validada, [TipoDocumento.CERTIFICADO_INCAPACIDAD])
        self._datos_ia(validada, EstadoValidacion.VALIDADO)

        alerta = self._caso(
            colaboradores[0],
            TipoCaso.ENFERMEDAD_GENERAL,
            hoy - dt.timedelta(days=149),
            hoy,
            EstadoCaso.VALIDADA,
            sanitas,
            hoy - dt.timedelta(days=1),
            etiqueta="ALERTA",
        )
        self._documentos(alerta, [TipoDocumento.CERTIFICADO_INCAPACIDAD])
        self._datos_ia(alerta, EstadoValidacion.VALIDADO)

        revision = self._caso(
            colaboradores[3],
            TipoCaso.ENFERMEDAD_GENERAL,
            hoy - dt.timedelta(days=3),
            hoy,
            EstadoCaso.EN_REVISION_INCONSISTENCIA,
            sanitas,
            hoy + dt.timedelta(days=1000),
            etiqueta="REVISION",
        )
        self._documentos(revision, [TipoDocumento.CERTIFICADO_INCAPACIDAD])
        self._datos_ia(
            revision,
            EstadoValidacion.EN_REVISION,
            dias=30,
            discrepancias=[
                {
                    "campo": "dias",
                    "registrado": str(revision.dias_incapacidad),
                    "extraido": "30",
                    "motivo": "no coincide",
                }
            ],
        )

        registrar_concepto(validada, hoy, ResultadoConcepto.FAVORABLE, None)
        alertas_transcripcion()
        alertas_umbral_dias()
        ConciliacionContable.objects.filter(periodo=hoy.strftime("%Y-%m")).delete()
        cruzar_pagos(
            hoy.strftime("%Y-%m"),
            [{"identificacion": pagada.colaborador.identificacion, "valor": "300000"}],
            None,
        )
        generar_reporte(hoy.strftime("%Y-%m"))
        self.stdout.write(
            self.style.SUCCESS(
                "Datos demo cargados: PAGADA, COBRADA, VALIDADA, EN_REVISION y caso de alerta al día 150."
            )
        )

    def _colaborador(self, identificacion: str, nombre: str) -> Colaborador:
        colaborador, _ = Colaborador.objects.get_or_create(
            identificacion=identificacion,
            defaults={
                "nombre": nombre,
                "cargo": "Operario",
                "email": f"{identificacion}@demo.local",
            },
        )
        return colaborador

    def _caso(self, colaborador, tipo, inicio, fin, estado, entidad, limite, etiqueta):
        existente = Incapacidad.objects.filter(
            colaborador=colaborador, fecha_inicio=inicio, tipo_caso=tipo
        ).first()
        if existente:
            return existente
        caso = Incapacidad.objects.create(
            colaborador=colaborador,
            tipo_caso=tipo,
            canal=CanalRecepcion.RECEPCION_FISICA,
            estado=estado,
            fecha_inicio=inicio,
            fecha_fin=fin,
            dias_incapacidad=(fin - inicio).days + 1,
            fecha_expedicion=inicio,
            fecha_remision=inicio,
            entidad=entidad,
            fecha_limite_transcripcion=limite,
            fecha_inicio_cobro=(
                inicio + dt.timedelta(days=3)
                if estado in (EstadoCaso.COBRADA, EstadoCaso.PAGADA)
                else None
            ),
        )
        generar_checklist(caso)
        registrar(accion="REGISTRO_INCAPACIDAD", incapacidad=caso, detalle={"demo": True})
        return caso

    def _documentos(self, caso, tipos):
        for indice, tipo in enumerate(tipos):
            documento = DocumentoSoporte(
                incapacidad=caso,
                nombre_archivo=f"{tipo.lower()}-demo-{indice}.png",
                formato="image/png",
                tipo_documento=tipo,
                hash_sha256="0" * 64,
            )
            documento.archivo.save(documento.nombre_archivo, ContentFile(PNG_DEMO), save=False)
            documento.save()
            for item in caso.checklist.items.filter(tipo_requerido=tipo):
                item.estado = EstadoItem.CARGADO
                item.documento = documento
                item.save(update_fields=["estado", "documento", "actualizado_en"])
        caso.checklist.completo = True
        caso.checklist.save(update_fields=["completo", "actualizado_en"])

    def _datos_ia(self, caso, estado, dias=None, discrepancias=None):
        documento = caso.documentos.filter(es_clinico=False).first()
        if documento is None:
            return
        DatosExtraidos.objects.update_or_create(
            documento=documento,
            defaults={
                "nombre_colaborador": caso.colaborador.nombre,
                "numero_identificacion": caso.colaborador.identificacion,
                "fecha_inicio": caso.fecha_inicio,
                "fecha_fin": caso.fecha_fin,
                "dias_incapacidad": dias if dias is not None else caso.dias_incapacidad,
                "entidad_emisora": caso.entidad.nombre if caso.entidad_id else None,
                "confianza": 0.95,
                "estado": estado,
                "discrepancias": discrepancias or [],
            },
        )

    def _pdf_evidencia(self, caso, numero: str) -> bytes:
        """Comprobante ficticio para que la radicación demo tenga evidencia visible."""
        hoy = timezone.localdate()
        documento = fitz.open()
        pagina = documento.new_page(width=595, height=842)
        cafe = (0.31, 0.20, 0.14)
        gris = (0.36, 0.30, 0.25)

        pagina.draw_rect(fitz.Rect(40, 40, 555, 802), color=cafe, width=2)
        pagina.insert_text((60, 88), "DMS WORKFLOW", fontsize=18, fontname="hebo", color=cafe)
        pagina.insert_text(
            (60, 112), "Comprobante de radicación", fontsize=15, fontname="helv", color=gris
        )
        pagina.draw_line(fitz.Point(60, 126), fitz.Point(535, 126), color=cafe, width=1)

        pagina.draw_rect(
            fitz.Rect(60, 144, 535, 182),
            color=(0.68, 0.12, 0.10),
            fill=(1, 0.96, 0.94),
            width=1,
        )
        pagina.insert_text(
            (74, 166),
            "DOCUMENTO FICTICIO - SOLO PARA DEMOSTRACION",
            fontsize=10,
            fontname="hebo",
            color=(0.62, 0.06, 0.05),
        )
        pagina.insert_text(
            (74, 178),
            "No contiene datos reales ni información clínica de personas.",
            fontsize=8,
            fontname="helv",
            color=gris,
        )

        filas = [
            ("Radicado:", numero),
            ("Colaborador:", caso.colaborador.nombre),
            ("Identificación:", caso.colaborador.identificacion),
            ("Entidad:", caso.entidad.nombre if caso.entidad_id else "Sin entidad"),
            ("Fecha:", hoy.strftime("%d/%m/%Y")),
            ("Caso:", f"#{caso.pk}"),
            (
                "Canal:",
                "Correo" if caso.entidad and caso.entidad.transcripcion_por_correo else "Portal",
            ),
        ]
        y = 230
        for etiqueta, valor in filas:
            pagina.insert_text((70, y), etiqueta, fontsize=10, fontname="hebo")
            pagina.insert_text((215, y), str(valor), fontsize=10, fontname="helv")
            y += 24

        pagina.insert_text(
            (70, 450),
            "Constancia de radicación de la incapacidad ante la entidad.",
            fontsize=10,
            fontname="helv",
        )
        pagina.insert_text(
            (70, 472),
            "Este archivo es un soporte de ejemplo para pruebas del sistema.",
            fontsize=10,
            fontname="helv",
        )

        pagina.draw_line(fitz.Point(60, 720), fitz.Point(535, 720), color=cafe, width=1)
        pagina.insert_text(
            (60, 744),
            "DMS Workflow - Demostración MVP",
            fontsize=8,
            fontname="hebo",
            color=cafe,
        )
        contenido = documento.tobytes()
        documento.close()
        return contenido

    def _radicacion(self, caso, numero, respuesta):
        from apps.radicacion.models import Radicacion

        hoy = timezone.localdate()

        radicacion, _ = Radicacion.objects.get_or_create(
            incapacidad=caso,
            numero_radicado=numero,
            defaults={
                "fecha_radicacion": hoy,
                "por_correo": bool(caso.entidad and caso.entidad.transcripcion_por_correo),
                "respuesta_entidad": respuesta,
                "fecha_respuesta": hoy,
            },
        )
        if not radicacion.evidencia:
            radicacion.evidencia.save(
                f"evidencia-{numero}.pdf",
                ContentFile(self._pdf_evidencia(caso, numero)),
                save=True,
            )

    def _seguimiento(self, caso, estado, saldo):
        hoy = timezone.localdate()
        SeguimientoCobro.objects.get_or_create(
            incapacidad=caso,
            fecha=hoy,
            defaults={"estado": estado, "saldo_adeudado": Decimal(saldo)},
        )

    def _requerimiento(self, caso, hecho, derecho):
        hoy = timezone.localdate()
        RequerimientoCobro.objects.get_or_create(
            incapacidad=caso,
            numero=1,
            defaults={
                "fecha": hoy,
                "fundamento_hecho": hecho,
                "fundamento_derecho": derecho,
            },
        )
