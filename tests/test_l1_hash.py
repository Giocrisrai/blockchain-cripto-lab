"""Pruebas de L1 · Propiedades de las funciones hash (laboratorios/hash/ejercicio.py)."""

import hashlib

import pytest
from ayudantes import cargar, llamar

ej = cargar("laboratorios.hash.ejercicio")


# ── voltear_bit ──────────────────────────────────────────────


@pytest.mark.parametrize(
    ("datos", "posicion", "esperado"),
    [
        (b"\x00", 0, b"\x80"),
        (b"\x00", 7, b"\x01"),
        (b"\x00\x00", 8, b"\x00\x80"),
        (b"\x00\x00", 15, b"\x00\x01"),
        (b"\xff", 3, b"\xef"),
        (b"Hola", 2, b"hola"),  # 'H' = 0x48 y 'h' = 0x68 difieren en el bit 2
    ],
)
def test_voltear_bit(datos, posicion, esperado):
    assert llamar(ej.voltear_bit, datos, posicion) == esperado


def test_voltear_bit_no_modifica_el_original_y_es_reversible():
    original = b"bloque"
    modificado = llamar(ej.voltear_bit, original, 10)
    assert original == b"bloque"
    assert llamar(ej.voltear_bit, modificado, 10) == original


@pytest.mark.parametrize("posicion", [-1, 16, 100])
def test_voltear_bit_posicion_invalida(posicion):
    with pytest.raises(IndexError):
        llamar(ej.voltear_bit, b"ab", posicion)


# ── promedio_avalancha ───────────────────────────────────────


def test_promedio_avalancha_cerca_de_50():
    p = llamar(ej.promedio_avalancha, b"Transferir 10 BCY de Ana a Bruno", 128)
    assert isinstance(p, float)
    assert 45 <= p <= 55, f"SHA-256 debería cambiar ~50 % de los bits; obtuviste {p:.1f} %"


def test_promedio_avalancha_valor_exacto_un_bit():
    """Con cantidad=1 el resultado es exactamente el % de bits que cambian al voltear el bit 0."""
    msg = b"abc"
    h1 = hashlib.sha256(msg).digest()
    h2 = hashlib.sha256(bytes([msg[0] ^ 0x80]) + msg[1:]).digest()
    distintos = (int.from_bytes(h1, "big") ^ int.from_bytes(h2, "big")).bit_count()
    assert llamar(ej.promedio_avalancha, msg, 1) == pytest.approx(100 * distintos / 256)


def test_promedio_avalancha_cantidad_excesiva():
    with pytest.raises(ValueError):
        llamar(ej.promedio_avalancha, b"ab", 17)


# ── buscar_colision_truncada ─────────────────────────────────


@pytest.mark.parametrize("bits", [8, 16, 24])
def test_colision_truncada(bits):
    m1, m2 = llamar(ej.buscar_colision_truncada, bits)
    assert isinstance(m1, bytes) and isinstance(m2, bytes)
    assert m1 != m2, "Una colisión requiere dos mensajes DISTINTOS"
    n = bits // 4
    h1, h2 = hashlib.sha256(m1).hexdigest(), hashlib.sha256(m2).hexdigest()
    assert h1[:n] == h2[:n], f"Los primeros {n} caracteres hex no coinciden: {h1[:n]} vs {h2[:n]}"


@pytest.mark.parametrize("bits", [0, 6, 44])
def test_colision_truncada_parametro_invalido(bits):
    with pytest.raises(ValueError):
        llamar(ej.buscar_colision_truncada, bits)
