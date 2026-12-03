"""Pruebas de L4 · Cadena de bloques mínima (laboratorios/cadena/ejercicio.py)."""

import copy

import pytest
from ayudantes import cargar, llamar

from laboratorios.cadena.ejemplo import crear_genesis, cumple_dificultad, nuevo_bloque

ej = cargar("laboratorios.cadena.ejercicio")

DIFICULTAD = 3
T0 = 1_700_000_000.0
DATOS = [["Ana→Bruno 5"], ["Bruno→Carla 2", "Carla→Diego 1"], ["Diego→Ana 3"]]
# Nonces mínimos (probando 0, 1, 2, ...) para dificultad 3, calculados de antemano.
NONCES = [397, 1366, 614]


@pytest.fixture
def cadena():
    """Cadena válida de 4 bloques (génesis + 3), armada sin usar tu minar()."""
    bloques = [crear_genesis(T0)]
    for i, (datos, nonce) in enumerate(zip(DATOS, NONCES), start=1):
        b = nuevo_bloque(bloques[-1], datos, T0 + 60 * i)
        b.nonce = nonce
        b.hash = b.calcular_hash()
        assert cumple_dificultad(b.hash, DIFICULTAD)  # control del propio fixture
        bloques.append(b)
    return bloques


# ── minar ────────────────────────────────────────────────────


def test_minar_encuentra_el_menor_nonce():
    genesis = crear_genesis(T0)
    b = nuevo_bloque(genesis, DATOS[0], T0 + 60)
    resultado = llamar(ej.minar, b, DIFICULTAD)
    assert resultado is b, "minar() debe retornar el mismo bloque que recibió"
    assert b.nonce == NONCES[0], "Prueba los nonces en orden: 0, 1, 2, ..."
    assert b.hash == b.calcular_hash(), "Guarda en bloque.hash el hash del nonce encontrado"
    assert b.hash.startswith("000")


@pytest.mark.parametrize("dificultad", [1, 2, 3])
def test_minar_cumple_la_dificultad(dificultad):
    b = nuevo_bloque(crear_genesis(T0), ["prueba"], T0 + 1)
    llamar(ej.minar, b, dificultad)
    assert b.hash == b.calcular_hash()
    assert b.hash.startswith("0" * dificultad)


def test_minar_dificultad_cero_no_cambia_el_nonce():
    b = nuevo_bloque(crear_genesis(T0), ["prueba"], T0 + 1)
    llamar(ej.minar, b, 0)
    assert b.nonce == 0


def test_minar_dificultad_negativa():
    b = nuevo_bloque(crear_genesis(T0), ["prueba"], T0 + 1)
    with pytest.raises(ValueError):
        llamar(ej.minar, b, -1)


# ── primer_bloque_invalido / cadena_valida ───────────────────


def test_cadena_valida(cadena):
    assert llamar(ej.primer_bloque_invalido, cadena, DIFICULTAD) is None
    assert llamar(ej.cadena_valida, cadena, DIFICULTAD) is True


def test_cadena_solo_genesis_es_valida():
    assert llamar(ej.primer_bloque_invalido, [crear_genesis(T0)], DIFICULTAD) is None


def test_cadena_vacia_es_invalida():
    assert llamar(ej.primer_bloque_invalido, [], DIFICULTAD) == 0


def test_detecta_datos_modificados(cadena):
    cadena[2].datos = ["Bruno→Mallory 500"]
    assert llamar(ej.primer_bloque_invalido, cadena, DIFICULTAD) == 2


def test_detecta_modificacion_aunque_se_recalcule_el_hash(cadena):
    """Recalcular el hash del bloque alterado rompe la dificultad o el enlace siguiente."""
    cadena[1].datos = ["Ana→Mallory 500"]
    cadena[1].hash = cadena[1].calcular_hash()
    assert llamar(ej.primer_bloque_invalido, cadena, DIFICULTAD) in (1, 2)


def test_detecta_enlace_roto_aunque_se_vuelva_a_minar(cadena):
    """Mallory re-mina SOLO el bloque 1: el bloque 1 queda bien, pero el 2 ya no lo apunta."""
    cadena[1].datos = ["Ana→Mallory 500"]
    llamar(ej.minar, cadena[1], DIFICULTAD)
    assert llamar(ej.primer_bloque_invalido, cadena, DIFICULTAD) == 2


def test_volver_a_minar_todo_restaura_la_validez(cadena):
    """Si Mallory re-mina el bloque alterado y TODOS los siguientes, la cadena vuelve a ser válida:
    la seguridad de la prueba de trabajo es económica (cuesta trabajo), no matemática."""
    cadena[1].datos = ["Ana→Mallory 500"]
    for i in range(1, len(cadena)):
        cadena[i].hash_anterior = cadena[i - 1].hash
        llamar(ej.minar, cadena[i], DIFICULTAD)
    assert llamar(ej.cadena_valida, cadena, DIFICULTAD) is True


def test_detecta_bloque_sin_prueba_de_trabajo(cadena):
    sin_pow = nuevo_bloque(cadena[-1], ["sin minar"], T0 + 999)
    while cumple_dificultad(sin_pow.hash, DIFICULTAD):  # asegura que NO cumpla
        sin_pow.marca_tiempo += 1
        sin_pow.hash = sin_pow.calcular_hash()
    assert llamar(ej.primer_bloque_invalido, cadena + [sin_pow], DIFICULTAD) == 4


def test_detecta_indice_incorrecto(cadena):
    """Índice alterado y re-minado: hash, enlace y dificultad están bien; solo falla el índice."""
    otra = copy.deepcopy(cadena)
    otra[3].indice = 7
    llamar(ej.minar, otra[3], DIFICULTAD)
    assert llamar(ej.primer_bloque_invalido, otra, DIFICULTAD) == 3


def test_detecta_genesis_alterado(cadena):
    cadena[0].hash_anterior = "f" * 64
    cadena[0].hash = cadena[0].calcular_hash()
    assert llamar(ej.primer_bloque_invalido, cadena, DIFICULTAD) == 0


def test_detecta_bloques_reordenados(cadena):
    cadena[1], cadena[2] = cadena[2], cadena[1]
    assert llamar(ej.primer_bloque_invalido, cadena, DIFICULTAD) == 1
