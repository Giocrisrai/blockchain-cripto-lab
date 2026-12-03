"""Pruebas de L5 · Transacciones firmadas (laboratorios/transacciones/ejercicio.py)."""

from dataclasses import replace

import pytest
from ayudantes import cargar, llamar

from laboratorios.firmas.ejemplo import llave_desde_semilla
from laboratorios.transacciones.ejemplo import crear_transaccion

ej = cargar("laboratorios.transacciones.ejercicio")


@pytest.fixture(scope="module")
def cuentas():
    """Tres cuentas deterministas: (llave_privada, llave_publica_hex)."""
    resultado = {}
    for i, nombre in enumerate(("ana", "bruno", "carla"), start=1):
        privada, publica = llave_desde_semilla(bytes([i]) * 32)
        resultado[nombre] = (privada, publica.hex())
    return resultado


def tx(cuentas, de, a, monto, nonce):
    privada, emisor = cuentas[de]
    return crear_transaccion(privada, emisor, cuentas[a][1], monto, nonce)


def pk(cuentas, nombre):
    return cuentas[nombre][1]


def test_transferencia_simple(cuentas):
    saldos = {pk(cuentas, "ana"): 10}
    nuevos, rechazadas = llamar(
        ej.aplicar_transacciones, saldos, [tx(cuentas, "ana", "bruno", 4, 0)]
    )
    assert rechazadas == []
    assert nuevos[pk(cuentas, "ana")] == 6
    assert nuevos[pk(cuentas, "bruno")] == 4


def test_no_modifica_las_entradas(cuentas):
    saldos = {pk(cuentas, "ana"): 10}
    nonces = {pk(cuentas, "ana"): 0}
    llamar(ej.aplicar_transacciones, saldos, [tx(cuentas, "ana", "bruno", 4, 0)], nonces)
    assert saldos == {pk(cuentas, "ana"): 10}
    assert nonces == {pk(cuentas, "ana"): 0}


def test_cadena_de_pagos_en_orden(cuentas):
    saldos = {pk(cuentas, "ana"): 10}
    txs = [
        tx(cuentas, "ana", "bruno", 7, 0),
        tx(cuentas, "bruno", "carla", 5, 0),  # Bruno gasta lo que recibió en la tx anterior
        tx(cuentas, "ana", "carla", 3, 1),
    ]
    nuevos, rechazadas = llamar(ej.aplicar_transacciones, saldos, txs)
    assert rechazadas == []
    assert nuevos.get(pk(cuentas, "ana"), 0) == 0
    assert nuevos[pk(cuentas, "bruno")] == 2
    assert nuevos[pk(cuentas, "carla")] == 8


def test_rechaza_monto_alterado(cuentas):
    alterada = replace(tx(cuentas, "ana", "bruno", 1, 0), monto=9)
    nuevos, rechazadas = llamar(ej.aplicar_transacciones, {pk(cuentas, "ana"): 10}, [alterada])
    assert rechazadas == [(alterada, ej.FIRMA_INVALIDA)]
    assert nuevos.get(pk(cuentas, "ana")) == 10


def test_rechaza_transaccion_firmada_por_otro(cuentas):
    """Bruno firma una transacción que dice salir de la cuenta de Ana."""
    privada_bruno = cuentas["bruno"][0]
    falsa = crear_transaccion(privada_bruno, pk(cuentas, "ana"), pk(cuentas, "bruno"), 5, 0)
    _, rechazadas = llamar(ej.aplicar_transacciones, {pk(cuentas, "ana"): 10}, [falsa])
    assert rechazadas == [(falsa, ej.FIRMA_INVALIDA)]


@pytest.mark.parametrize("monto", [0, -3])
def test_rechaza_monto_no_positivo(cuentas, monto):
    t = tx(cuentas, "ana", "bruno", monto, 0)
    _, rechazadas = llamar(ej.aplicar_transacciones, {pk(cuentas, "ana"): 10}, [t])
    assert rechazadas == [(t, ej.MONTO_INVALIDO)]


def test_rechaza_monto_no_entero(cuentas):
    t = tx(cuentas, "ana", "bruno", 2.5, 0)
    _, rechazadas = llamar(ej.aplicar_transacciones, {pk(cuentas, "ana"): 10}, [t])
    assert rechazadas == [(t, ej.MONTO_INVALIDO)]


def test_rechaza_repeticion_replay(cuentas):
    t = tx(cuentas, "ana", "bruno", 3, 0)
    nuevos, rechazadas = llamar(ej.aplicar_transacciones, {pk(cuentas, "ana"): 10}, [t, t])
    assert rechazadas == [(t, ej.NONCE_INCORRECTO)]
    assert nuevos[pk(cuentas, "bruno")] == 3


def test_usa_los_nonces_recibidos(cuentas):
    nonces = {pk(cuentas, "ana"): 5}
    t_vieja = tx(cuentas, "ana", "bruno", 1, 0)
    t_ok = tx(cuentas, "ana", "bruno", 1, 5)
    _, rechazadas = llamar(
        ej.aplicar_transacciones, {pk(cuentas, "ana"): 10}, [t_vieja, t_ok], nonces
    )
    assert rechazadas == [(t_vieja, ej.NONCE_INCORRECTO)]


def test_rechaza_saldo_insuficiente_y_sigue(cuentas):
    t1 = tx(cuentas, "ana", "bruno", 11, 0)
    t2 = tx(cuentas, "ana", "bruno", 10, 0)  # mismo nonce: la t1 rechazada no lo consumió
    nuevos, rechazadas = llamar(ej.aplicar_transacciones, {pk(cuentas, "ana"): 10}, [t1, t2])
    assert rechazadas == [(t1, ej.SALDO_INSUFICIENTE)]
    assert nuevos[pk(cuentas, "bruno")] == 10


def test_doble_gasto_en_el_mismo_bloque(cuentas):
    """Ana intenta gastar sus 10 dos veces: a Bruno y a Carla."""
    t1 = tx(cuentas, "ana", "bruno", 10, 0)
    t2 = tx(cuentas, "ana", "carla", 10, 1)
    nuevos, rechazadas = llamar(ej.aplicar_transacciones, {pk(cuentas, "ana"): 10}, [t1, t2])
    assert rechazadas == [(t2, ej.SALDO_INSUFICIENTE)]
    assert nuevos.get(pk(cuentas, "carla"), 0) == 0


def test_cuenta_sin_saldo(cuentas):
    t = tx(cuentas, "carla", "ana", 1, 0)
    _, rechazadas = llamar(ej.aplicar_transacciones, {}, [t])
    assert rechazadas == [(t, ej.SALDO_INSUFICIENTE)]
