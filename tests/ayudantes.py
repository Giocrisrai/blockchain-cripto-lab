"""
ayudantes.py — Utilidades compartidas por las pruebas.

Dos ideas:

1. `cargar(nombre)` importa el módulo que se va a probar. Normalmente es
   el archivo del repositorio (p. ej. ``encriptador.py``). Si existe una
   carpeta de soluciones de referencia (``soluciones/`` en la raíz, o la
   ruta de la variable de entorno ``BCLAB_SOLUCIONES``) con un archivo en
   la misma ruta relativa, se usa ese archivo en su lugar. Esa carpeta
   está en .gitignore y NO se publica (ver docs/NOTA_DOCENTE.md).

2. `llamar(funcion, ...)` ejecuta una función con TODO. Si la función
   todavía lanza ``NotImplementedError``, la prueba se marca como
   SKIPPED con el mensaje "pendiente: ...". Si la función está
   implementada pero hace algo incorrecto, la prueba FALLA.
   En modo estricto (``BCLAB_ESTRICTO=1`` o soluciones activas) un
   pendiente se cuenta como falla.
"""

from __future__ import annotations

import importlib
import importlib.util
import os
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
DIR_SOLUCIONES = Path(os.environ.get("BCLAB_SOLUCIONES", RAIZ / "soluciones")).resolve()
SOLUCIONES_ACTIVAS = DIR_SOLUCIONES.is_dir()
ESTRICTO = os.environ.get("BCLAB_ESTRICTO", "") not in ("", "0") or SOLUCIONES_ACTIVAS


def ruta_solucion(nombre: str) -> Path:
    """'laboratorios.merkle.ejercicio' -> <soluciones>/laboratorios/merkle/ejercicio.py"""
    return DIR_SOLUCIONES / (nombre.replace(".", "/") + ".py")


def cargar(nombre: str):
    """Importa el módulo `nombre`, o su versión de referencia si existe."""
    ruta = ruta_solucion(nombre)
    if SOLUCIONES_ACTIVAS and ruta.is_file():
        spec = importlib.util.spec_from_file_location(f"_referencia_.{nombre}", ruta)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        return modulo
    return importlib.import_module(nombre)


def llamar(funcion, *args, **kwargs):
    """Llama a `funcion`; si sigue pendiente (NotImplementedError) hace skip."""
    try:
        return funcion(*args, **kwargs)
    except NotImplementedError as e:
        detalle = str(e) or f"{funcion.__name__}()"
        archivo = Path(funcion.__code__.co_filename)
        try:
            archivo = archivo.relative_to(RAIZ)
        except ValueError:
            pass
        pendiente(f"{detalle} en {archivo}")


def pendiente(detalle: str):
    """Marca la prueba como pendiente (skip), o como falla en modo estricto."""
    mensaje = f"pendiente: completa {detalle}"
    if ESTRICTO:
        pytest.fail(mensaje + " (modo estricto)")
    pytest.skip(mensaje)
