"""
test_hash.py — Pruebas de verificador_hash.py (Actividad 1.1)
=============================================================
Ejecutar:  uv run pytest tests/test_hash.py

PASSED = correcto · SKIPPED "pendiente" = faltan TODO · FAILED = incorrecto.
"""

import hashlib

from ayudantes import cargar, llamar

vh = cargar("verificador_hash")

# Vectores de prueba conocidos (FIPS 180-4, ejemplos de NIST)
SHA256_ABC = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
SHA256_VACIO = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


def test_vector_conocido_abc(tmp_path):
    archivo = tmp_path / "abc.txt"
    archivo.write_bytes(b"abc")
    assert llamar(vh.calcular_hash, str(archivo)) == SHA256_ABC


def test_archivo_vacio(tmp_path):
    archivo = tmp_path / "vacio.txt"
    archivo.write_bytes(b"")
    assert llamar(vh.calcular_hash, str(archivo)) == SHA256_VACIO


def test_formato_hex_de_64_caracteres(tmp_path):
    archivo = tmp_path / "a.txt"
    archivo.write_text("Contenido de prueba", encoding="utf-8")
    h = llamar(vh.calcular_hash, str(archivo))
    assert isinstance(h, str), "Retorna el hexdigest() (str), no el digest() (bytes)"
    assert len(h) == 64 and all(c in "0123456789abcdef" for c in h)


def test_archivo_grande_y_binario(tmp_path):
    """Más de 4096 bytes: verifica que se lean TODOS los bloques, en binario."""
    datos = bytes(range(256)) * 50  # 12 800 bytes, incluye bytes no UTF-8
    archivo = tmp_path / "grande.bin"
    archivo.write_bytes(datos)
    assert llamar(vh.calcular_hash, str(archivo)) == hashlib.sha256(datos).hexdigest()


def test_mismo_contenido_mismo_hash_y_distinto_contenido_distinto_hash(tmp_path):
    a, b, c = tmp_path / "a.txt", tmp_path / "b.txt", tmp_path / "c.txt"
    a.write_text("Contenido idéntico", encoding="utf-8")
    b.write_text("Contenido idéntico", encoding="utf-8")
    c.write_text("Contenido idéntico.", encoding="utf-8")
    ha, hb, hc = (llamar(vh.calcular_hash, str(x)) for x in (a, b, c))
    assert vh.comparar_hashes(ha, hb)
    assert not vh.comparar_hashes(ha, hc)
