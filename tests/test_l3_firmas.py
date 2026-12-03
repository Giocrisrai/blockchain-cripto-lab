"""Pruebas de L3 · Firmas digitales (laboratorios/firmas/ejercicio.py)."""

import pytest
from ayudantes import cargar, llamar

from laboratorios.firmas.ejemplo import firmar, generar_par, llave_desde_semilla

ej = cargar("laboratorios.firmas.ejercicio")

# Semilla del vector de prueba 1 de RFC 8032 (sección 7.1) y dirección esperada
SEMILLA_RFC = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
DIRECCION_RFC = "bcy21fe31dfa154a261626bf854046fd2271b7bed4b0ea366b1"
DIRECCION_CEROS = "bcy139e3940e64b5491722088d9a0d741628fc826e0612ddb23"  # semilla = 32 bytes 0x00


# ── derivar_direccion ────────────────────────────────────────


def test_direccion_de_llaves_conocidas():
    _, pk = llave_desde_semilla(SEMILLA_RFC)
    assert llamar(ej.derivar_direccion, pk) == DIRECCION_RFC
    _, pk0 = llave_desde_semilla(bytes(32))
    assert llamar(ej.derivar_direccion, pk0) == DIRECCION_CEROS


def test_direccion_formato():
    _, pk = generar_par()
    d = llamar(ej.derivar_direccion, pk)
    assert d.startswith("bcy") and len(d) == 51
    assert all(c in "0123456789abcdef" for c in d[3:]), "Usa hexadecimal en minúscula"


def test_llaves_distintas_direcciones_distintas():
    _, pk1 = generar_par()
    _, pk2 = generar_par()
    assert llamar(ej.derivar_direccion, pk1) != llamar(ej.derivar_direccion, pk2)


# ── direccion_valida ─────────────────────────────────────────


def test_direccion_correcta_es_valida():
    assert llamar(ej.direccion_valida, DIRECCION_RFC) is True
    assert llamar(ej.direccion_valida, DIRECCION_CEROS) is True


def test_direccion_generada_es_valida():
    _, pk = generar_par()
    assert llamar(ej.direccion_valida, llamar(ej.derivar_direccion, pk)) is True


@pytest.mark.parametrize(
    "direccion",
    [
        DIRECCION_RFC[:10] + "0" + DIRECCION_RFC[11:],  # error de tipeo en el cuerpo
        DIRECCION_RFC[:-1] + "0",  # error de tipeo en el código de control
        DIRECCION_RFC[:20]
        + DIRECCION_RFC[21]
        + DIRECCION_RFC[20]
        + DIRECCION_RFC[22:],  # transposición
        "btc" + DIRECCION_RFC[3:],  # prefijo incorrecto
        DIRECCION_RFC[:-2],  # muy corta
        DIRECCION_RFC + "00",  # muy larga
        DIRECCION_RFC[:-1] + "z",  # carácter no hexadecimal
        DIRECCION_RFC.upper(),  # mayúsculas
        "",
    ],
)
def test_direcciones_invalidas(direccion):
    assert direccion != DIRECCION_RFC
    assert llamar(ej.direccion_valida, direccion) is False


# ── quien_firmo ──────────────────────────────────────────────


@pytest.fixture
def personas():
    pares = {nombre: generar_par() for nombre in ("ana", "bruno", "carla")}
    directorio = {nombre: publica for nombre, (_, publica) in pares.items()}
    privadas = {nombre: privada for nombre, (privada, _) in pares.items()}
    return directorio, privadas


def test_quien_firmo_identifica_al_firmante(personas):
    directorio, privadas = personas
    for nombre in directorio:
        msg = f"Mensaje firmado por {nombre}".encode()
        assert llamar(ej.quien_firmo, msg, firmar(privadas[nombre], msg), directorio) == nombre


def test_quien_firmo_mensaje_alterado(personas):
    directorio, privadas = personas
    firma = firmar(privadas["bruno"], b"Bruno paga 5")
    assert llamar(ej.quien_firmo, b"Bruno paga 500", firma, directorio) is None


def test_quien_firmo_firmante_desconocido(personas):
    directorio, _ = personas
    privada_eva, _ = generar_par()
    msg = b"Eva no esta en el directorio"
    assert llamar(ej.quien_firmo, msg, firmar(privada_eva, msg), directorio) is None
