"""Pruebas de L2 · Árbol de Merkle (laboratorios/merkle/ejercicio.py)."""

import pytest
from ayudantes import cargar, llamar

from laboratorios.merkle.ejemplo import hash_hoja, hash_nodo, niveles_merkle, raiz_merkle

ej = cargar("laboratorios.merkle.ejercicio")

TXS = [f"tx-{i}: Ana→Bruno {i}" for i in range(9)]


# ── verificar_inclusion (con pruebas armadas a mano) ─────────


def _arbol_de_cuatro():
    a, b, c, d = "a", "b", "c", "d"
    ha, hb, hc, hd = (hash_hoja(x) for x in (a, b, c, d))
    n01, n23 = hash_nodo(ha, hb), hash_nodo(hc, hd)
    return [a, b, c, d], (ha, hb, hc, hd, n01, n23), hash_nodo(n01, n23)


def test_verificar_prueba_hecha_a_mano():
    _, (ha, hb, hc, hd, n01, n23), raiz = _arbol_de_cuatro()
    assert llamar(ej.verificar_inclusion, "c", [("der", hd), ("izq", n01)], raiz) is True
    assert llamar(ej.verificar_inclusion, "a", [("der", hb), ("der", n23)], raiz) is True


def test_verificar_rechaza_transaccion_alterada():
    _, (ha, hb, hc, hd, n01, n23), raiz = _arbol_de_cuatro()
    assert llamar(ej.verificar_inclusion, "C", [("der", hd), ("izq", n01)], raiz) is False


def test_verificar_rechaza_lados_invertidos():
    _, (ha, hb, hc, hd, n01, n23), raiz = _arbol_de_cuatro()
    assert llamar(ej.verificar_inclusion, "c", [("izq", hd), ("der", n01)], raiz) is False


def test_verificar_rechaza_lado_desconocido():
    _, (ha, hb, hc, hd, n01, n23), raiz = _arbol_de_cuatro()
    assert llamar(ej.verificar_inclusion, "c", [("abajo", hd), ("izq", n01)], raiz) is False


def test_verificar_arbol_de_una_hoja():
    assert llamar(ej.verificar_inclusion, "única", [], hash_hoja("única")) is True


# ── prueba_inclusion ─────────────────────────────────────────


def test_prueba_de_cuatro_hojas_coincide_con_el_ejemplo_del_enunciado():
    txs, (ha, hb, hc, hd, n01, n23), _ = _arbol_de_cuatro()
    assert llamar(ej.prueba_inclusion, txs, 2) == [("der", hd), ("izq", n01)]


@pytest.mark.parametrize("n", range(1, 10))
def test_toda_prueba_generada_se_verifica(n):
    txs = TXS[:n]
    raiz = raiz_merkle(txs)
    largo_esperado = len(niveles_merkle(txs)) - 1
    for i, tx in enumerate(txs):
        prueba = llamar(ej.prueba_inclusion, txs, i)
        assert len(prueba) == largo_esperado, f"n={n}, i={i}: largo {len(prueba)}"
        assert all(lado in ("izq", "der") for lado, _ in prueba)
        assert llamar(ej.verificar_inclusion, tx, prueba, raiz), f"n={n}, i={i} no verifica"


def test_prueba_no_sirve_para_otra_transaccion():
    raiz = raiz_merkle(TXS)
    prueba = llamar(ej.prueba_inclusion, TXS, 3)
    assert llamar(ej.verificar_inclusion, TXS[4], prueba, raiz) is False


def test_prueba_no_sirve_con_otra_raiz():
    prueba = llamar(ej.prueba_inclusion, TXS, 5)
    otra_raiz = raiz_merkle(TXS[:5] + ["tx-5: Ana→Mallory 999"] + TXS[6:])
    assert llamar(ej.verificar_inclusion, TXS[5], prueba, otra_raiz) is False


@pytest.mark.parametrize("indice", [-1, 9, 20])
def test_prueba_indice_invalido(indice):
    with pytest.raises(IndexError):
        llamar(ej.prueba_inclusion, TXS, indice)
