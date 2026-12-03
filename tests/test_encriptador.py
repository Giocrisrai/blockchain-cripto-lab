"""
test_encriptador.py — Pruebas de encriptador.py (Actividad 1.1)
================================================================
Ejecutar:  uv run pytest tests/test_encriptador.py
     o:    python -m pytest tests/test_encriptador.py

Lectura de resultados:
    PASSED   → la función hace lo que se pide.
    SKIPPED  → "pendiente: ..." la función todavía tiene TODO sin completar.
    FAILED   → la función está implementada, pero hace algo incorrecto.

Las pruebas trabajan en un directorio temporal (tmp_path): no tocan tu
secret.key ni tus archivos .enc.
"""

import subprocess
import sys

import pytest
from ayudantes import cargar, llamar, pendiente
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

enc = cargar("encriptador")

MENSAJE = "Mensaje de prueba para AES-256: ñandú, canción, 100 €."


@pytest.fixture
def en_tmp(tmp_path, monkeypatch):
    """Ejecuta la prueba con tmp_path como directorio actual (ahí se crea secret.key)."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def archivo_mensaje(tmp_path):
    ruta = tmp_path / "mensaje.txt"
    ruta.write_text(MENSAJE, encoding="utf-8")
    return ruta


# ── generar_llave ────────────────────────────────────────────


def test_generar_llave_nueva_tiene_32_bytes_y_se_guarda(en_tmp):
    key = llamar(enc.generar_llave)
    assert isinstance(key, bytes), f"La llave debe ser bytes, no {type(key).__name__}"
    assert len(key) == 32, f"AES-256 usa llaves de 32 bytes; la tuya tiene {len(key)}"
    archivo = en_tmp / enc.ARCHIVO_LLAVE
    assert archivo.exists(), "generar_llave() no guardó la llave en secret.key"
    assert archivo.read_bytes() == key, "El contenido de secret.key no es la llave retornada"


def test_generar_llave_carga_la_existente(en_tmp):
    guardada = get_random_bytes(32)
    (en_tmp / enc.ARCHIVO_LLAVE).write_bytes(guardada)
    key = llamar(enc.generar_llave)
    assert key == guardada, "Si secret.key existe, se debe cargar esa llave, no generar otra"


def test_generar_llave_es_aleatoria(en_tmp):
    k1 = llamar(enc.generar_llave)
    (en_tmp / enc.ARCHIVO_LLAVE).unlink()
    k2 = llamar(enc.generar_llave)
    assert k1 != k2, "Dos llaves nuevas no deberían coincidir: ¿usas get_random_bytes()?"


# ── cifrar_archivo ───────────────────────────────────────────


def test_cifrar_produce_iv_y_texto_cifrado_validos(archivo_mensaje):
    key = get_random_bytes(32)
    iv, ciphertext = llamar(enc.cifrar_archivo, str(archivo_mensaje), key)
    assert isinstance(iv, bytes) and len(iv) == 16, "El IV de AES-CBC debe tener 16 bytes"
    assert isinstance(ciphertext, bytes) and len(ciphertext) > 0
    assert len(ciphertext) % 16 == 0, "En CBC el texto cifrado es múltiplo de 16 (padding)"
    assert MENSAJE.encode("utf-8") not in ciphertext, "¡El texto aparece sin cifrar!"


def test_cifrar_es_aes_cbc_estandar(archivo_mensaje):
    """Lo cifrado debe poder descifrarse con AES-CBC + PKCS7 estándar."""
    key = get_random_bytes(32)
    iv, ciphertext = llamar(enc.cifrar_archivo, str(archivo_mensaje), key)
    recuperado = unpad(AES.new(key, AES.MODE_CBC, iv=iv).decrypt(ciphertext), 16)
    assert recuperado.decode("utf-8") == MENSAJE


def test_cifrar_usa_iv_distinto_cada_vez(archivo_mensaje):
    key = get_random_bytes(32)
    iv1, ct1 = llamar(enc.cifrar_archivo, str(archivo_mensaje), key)
    iv2, ct2 = llamar(enc.cifrar_archivo, str(archivo_mensaje), key)
    assert iv1 != iv2, "Cada cifrado debe usar un IV nuevo (no fijes el IV)"
    assert ct1 != ct2, "Con IV distinto, el mismo texto debe dar un texto cifrado distinto"


def test_cifrar_rechaza_archivos_de_mas_de_1kb(tmp_path):
    grande = tmp_path / "grande.txt"
    grande.write_text("A" * 1025, encoding="utf-8")
    with pytest.raises(ValueError):
        llamar(enc.cifrar_archivo, str(grande), get_random_bytes(32))


def test_cifrar_acepta_exactamente_1kb(tmp_path):
    justo = tmp_path / "justo.txt"
    justo.write_text("B" * 1024, encoding="utf-8")
    _, ciphertext = llamar(enc.cifrar_archivo, str(justo), get_random_bytes(32))
    assert len(ciphertext) == 1040, "1024 bytes + un bloque completo de padding = 1040"


# ── descifrar ────────────────────────────────────────────────


def test_descifrar_texto_cifrado_estandar():
    """descifrar() se prueba sola, con un texto cifrado hecho fuera de tu código."""
    key = get_random_bytes(32)
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(MENSAJE.encode("utf-8"), 16))
    texto = llamar(enc.descifrar, cipher.iv, ciphertext, key)
    assert texto == MENSAJE


def test_cifrar_y_descifrar_ida_y_vuelta(archivo_mensaje):
    key = get_random_bytes(32)
    iv, ciphertext = llamar(enc.cifrar_archivo, str(archivo_mensaje), key)
    assert llamar(enc.descifrar, iv, ciphertext, key) == MENSAJE


# ── programa completo (línea de comandos) ────────────────────


def _ejecutar(cwd, *args):
    return subprocess.run(
        [sys.executable, enc.__file__, *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_linea_de_comandos_cifrar_y_descifrar(tmp_path, archivo_mensaje):
    r = _ejecutar(tmp_path, "cifrar", "mensaje.txt")
    _revisar_pendiente(r.stdout)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / "mensaje.txt.enc").exists()
    assert (tmp_path / "secret.key").exists()

    r = _ejecutar(tmp_path, "descifrar", "mensaje.txt.enc")
    _revisar_pendiente(r.stdout)
    assert r.returncode == 0, r.stdout + r.stderr
    descifrado = tmp_path / "mensaje.txt.dec.txt"
    assert descifrado.read_text(encoding="utf-8") == MENSAJE


def _revisar_pendiente(salida):
    for linea in salida.splitlines():
        if "Pendiente:" in linea:
            pendiente(linea.split("Pendiente:", 1)[1].strip() + " en encriptador.py")
