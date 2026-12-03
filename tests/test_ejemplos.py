"""
test_ejemplos.py — Pruebas del material RESUELTO (ejemplos y comparador).

Estas pruebas deben pasar siempre, también en el repositorio plantilla:
verifican que los ejemplos de referencia funcionan y enseñan lo correcto.
"""

import hashlib
import importlib.util
import subprocess
import sys

import pytest
from ayudantes import RAIZ

import comparador_algoritmos as comp
from laboratorios.cadena import ejemplo as cadena
from laboratorios.firmas import ejemplo as firmas
from laboratorios.hash import ejemplo as lhash
from laboratorios.merkle import ejemplo as merkle
from laboratorios.transacciones import ejemplo as transacciones


def _cargar_ejemplo(nombre):
    ruta = RAIZ / "examples" / f"{nombre}.py"
    spec = importlib.util.spec_from_file_location(f"examples_{nombre}", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


@pytest.fixture(autouse=True)
def _en_tmp(tmp_path, monkeypatch):
    """Ningún ejemplo debe dejar archivos en el repositorio."""
    monkeypatch.chdir(tmp_path)


# ── Actividad 1.1: examples/ ─────────────────────────────────


def test_ejemplo_aes_ida_y_vuelta(capsys):
    ej = _cargar_ejemplo("ejemplo_aes")
    assert ej.demo_cifrado_aes() == "Hola Blockchain! Este mensaje será cifrado con AES-256."


def test_ejemplo_aes_muestra_que_cbc_es_maleable(capsys):
    ej = _cargar_ejemplo("ejemplo_aes")
    assert ej.demo_maleabilidad_cbc() == "PAGAR 9990 a Ana"


def test_ejemplo_gcm_detecta_modificaciones(capsys):
    ej = _cargar_ejemplo("ejemplo_aes_gcm")
    assert ej.demo_gcm() is True
    key = bytes(range(32))
    nonce, ct, tag = ej.cifrar_gcm(key, b"hola", b"cabecera")
    assert len(nonce) == 12 and len(tag) == 16 and len(ct) == 4
    assert ej.descifrar_gcm(key, nonce, ct, tag, b"cabecera") == b"hola"
    with pytest.raises(ValueError):
        ej.descifrar_gcm(key, nonce, ct, tag, b"otra cabecera")


def test_ejemplo_hash(capsys):
    ej = _cargar_ejemplo("ejemplo_hash")
    a, b, c = ej.demo_hash()
    assert a == b != c


@pytest.mark.parametrize("script", ["ejemplo_aes", "ejemplo_aes_gcm", "ejemplo_hash"])
def test_ejemplos_se_ejecutan_como_script(script, tmp_path):
    r = subprocess.run(
        [sys.executable, str(RAIZ / "examples" / f"{script}.py")],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert r.returncode == 0, r.stderr
    assert list(tmp_path.iterdir()) == [], "El ejemplo dejó archivos en el directorio actual"


# ── Actividad 1.1: comparador_algoritmos.py (ya funcional) ───


@pytest.mark.parametrize(
    ("algoritmo", "bloque", "bits", "iv"),
    [("AES-256", 16, 256, 16), ("DES", 8, 56, 8)],
)
def test_comparador(algoritmo, bloque, bits, iv):
    r = comp.cifrar_con_algoritmo(b"x" * 100, algoritmo, repeticiones=3)
    assert r["integridad"] is True
    assert r["bits_efectivos"] == bits
    assert r["iv_size"] == iv
    assert r["ciphertext_size"] % bloque == 0
    assert r["padded_size"] == r["ciphertext_size"] > 100
    assert r["tiempo_cifrado_ms"] > 0


def test_comparador_como_script(tmp_path):
    r = subprocess.run(
        [
            sys.executable,
            str(RAIZ / "comparador_algoritmos.py"),
            str(RAIZ / "examples/mensaje_prueba.txt"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert r.returncode == 0, r.stderr
    assert "TABLA COMPARATIVA" in r.stdout and "OBSERVACIONES" in r.stdout


# ── L1 · hash ────────────────────────────────────────────────


def test_l1_sha256_vector_fips():
    assert lhash.sha256_hex(b"abc") == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )


def test_l1_bits_distintos():
    assert lhash.bits_distintos("00", "ff") == 8
    assert lhash.bits_distintos("f0", "0f") == 8
    assert lhash.bits_distintos("ab", "ab") == 0
    assert lhash.a_bits("0f") == "00001111"
    with pytest.raises(ValueError):
        lhash.bits_distintos("00", "000")


def test_l1_demo(capsys):
    assert lhash.demo() == 125  # 'Hola Blockchain' vs 'hola Blockchain'


# ── L2 · Merkle ──────────────────────────────────────────────


def test_l2_una_hoja_y_dos_hojas():
    assert merkle.raiz_merkle(["a"]) == merkle.hash_hoja("a")
    esperado = merkle.hash_nodo(merkle.hash_hoja("a"), merkle.hash_hoja("b"))
    assert merkle.raiz_merkle(["a", "b"]) == esperado


def test_l2_impar_duplica_el_ultimo():
    assert merkle.raiz_merkle(["a", "b", "c"]) == merkle.raiz_merkle(["a", "b", "c", "c"])
    niveles = merkle.niveles_merkle(["a", "b", "c"])
    assert [len(n) for n in niveles] == [4, 2, 1]


def test_l2_hojas_y_nodos_usan_prefijos():
    assert merkle.hash_hoja("a") == hashlib.sha256(b"\x00a").hexdigest()
    ha, hb = merkle.hash_hoja("a"), merkle.hash_hoja("b")
    assert merkle.hash_nodo(ha, hb) == hashlib.sha256(b"\x01" + bytes.fromhex(ha + hb)).hexdigest()


def test_l2_lista_vacia():
    with pytest.raises(ValueError):
        merkle.raiz_merkle([])


def test_l2_demo(capsys):
    r1, r2 = merkle.demo()
    assert r1 != r2


# ── L3 · firmas ──────────────────────────────────────────────


def test_l3_vector_rfc8032():
    """RFC 8032, sección 7.1, TEST 1 (mensaje vacío)."""
    privada, publica = firmas.llave_desde_semilla(
        bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
    )
    assert publica.hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
    firma = firmas.firmar(privada, b"")
    assert firma.hex() == (
        "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"
    )
    assert firmas.verificar_firma(publica, b"", firma)


def test_l3_verificar_no_lanza_excepciones():
    _, publica = firmas.generar_par()
    assert firmas.verificar_firma(b"corta", b"m", b"\x00" * 64) is False
    assert firmas.verificar_firma(publica, b"m", b"firma-mal-formada") is False


def test_l3_demo(capsys):
    assert firmas.demo() == [True, False, False]


# ── L4 · cadena ──────────────────────────────────────────────


def test_l4_genesis_y_enlace():
    g = cadena.crear_genesis(0.0)
    b = cadena.nuevo_bloque(g, ["x"], 1.0)
    assert g.indice == 0 and g.hash_anterior == cadena.HASH_CERO
    assert b.indice == 1 and b.hash_anterior == g.hash
    assert b.hash == b.calcular_hash()


def test_l4_el_hash_depende_del_nonce_y_no_de_si_mismo():
    b = cadena.nuevo_bloque(cadena.crear_genesis(0.0), ["x"], 1.0)
    h0 = b.calcular_hash()
    b.hash = "cualquier cosa"
    assert b.calcular_hash() == h0
    b.nonce = 1
    assert b.calcular_hash() != h0


def test_l4_cumple_dificultad():
    assert cadena.cumple_dificultad("000abc", 3)
    assert not cadena.cumple_dificultad("00abc0", 3)
    assert cadena.cumple_dificultad("abc", 0)


def test_l4_demo(capsys):
    c = cadena.demo()
    assert not cadena.enlaces_correctos(c)


# ── L5 · transacciones ───────────────────────────────────────


def test_l5_demo(capsys):
    assert transacciones.demo() == (True, False, False)


def test_l5_firma_mal_formada():
    t = transacciones.Transaccion("zz", "00", 1, 0, "no-hex")
    assert transacciones.firma_valida(t) is False


@pytest.mark.parametrize("lab", ["hash", "merkle", "firmas", "cadena", "transacciones"])
def test_ejemplos_de_laboratorio_como_modulo(lab, tmp_path):
    r = subprocess.run(
        [sys.executable, "-m", f"laboratorios.{lab}.ejemplo"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert r.returncode == 0, r.stderr
