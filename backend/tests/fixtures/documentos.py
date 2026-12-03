"""Documentos ficticios generados en memoria para pruebas y demos (T-25).

Nunca se versionan documentos reales. Los bytes se generan al vuelo para no
guardar binarios en el repositorio.
"""

from __future__ import annotations

import io

from django.core.files.uploadedfile import SimpleUploadedFile


def png_bytes(color: str = "white", tamano: tuple[int, int] = (200, 300)) -> bytes:
    from PIL import Image

    salida = io.BytesIO()
    Image.new("RGB", tamano, color).save(salida, format="PNG")
    return salida.getvalue()


def jpg_bytes(color: str = "white", tamano: tuple[int, int] = (200, 300)) -> bytes:
    from PIL import Image

    salida = io.BytesIO()
    Image.new("RGB", tamano, color).save(salida, format="JPEG")
    return salida.getvalue()


def pdf_bytes(texto: str = "Certificado de incapacidad ficticio") -> bytes:
    import pymupdf as fitz

    documento = fitz.open()
    pagina = documento.new_page()
    pagina.insert_text((72, 72), texto)
    contenido = documento.tobytes()
    documento.close()
    return contenido


def archivo(nombre: str, contenido: bytes, mime: str = "application/pdf") -> SimpleUploadedFile:
    return SimpleUploadedFile(nombre, contenido, content_type=mime)


def certificado_pdf() -> SimpleUploadedFile:
    return archivo("certificado.pdf", pdf_bytes())


def certificado_png() -> SimpleUploadedFile:
    return archivo("certificado.png", png_bytes(), "image/png")


def certificado_jpg() -> SimpleUploadedFile:
    return archivo("certificado.jpg", jpg_bytes(), "image/jpeg")


def ejecutable_falso() -> SimpleUploadedFile:
    return archivo("virus.exe", b"MZ\x90\x00" + b"\x00" * 64, "application/octet-stream")


def docx_falso() -> SimpleUploadedFile:
    return archivo(
        "documento.docx",
        b"PK\x03\x04" + b"\x00" * 64,
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
