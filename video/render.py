"""Genera el video explicativo (en inglés) del curso.

    uv run --with playwright playwright install chromium     # además necesita ffmpeg
    uv run --with playwright python video/render.py explainer.mp4

Los hashes, firmas y cifrados que se ven los calculan las funciones de los ejemplos
RESUELTOS del repositorio. No agregar aquí soluciones de los ejercicios: los estudiantes
usan este repositorio como base (ver docs/NOTA_DOCENTE.md).
"""

import hashlib
import json
import multiprocessing
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ))

from examples.ejemplo_aes import cifrar_cbc, descifrar_cbc  # noqa: E402
from examples.ejemplo_aes_gcm import cifrar_gcm, descifrar_gcm  # noqa: E402
from laboratorios.cadena.ejemplo import crear_genesis, enlaces_correctos, nuevo_bloque  # noqa: E402
from laboratorios.firmas.ejemplo import firmar, llave_desde_semilla, verificar_firma  # noqa: E402
from laboratorios.hash.ejemplo import a_bits, bits_distintos, sha256_hex  # noqa: E402
from laboratorios.merkle.ejemplo import niveles_merkle  # noqa: E402

FPS = 30
ESCALA = 4 / 3  # diseño de 1920x1080 -> 2560x1440 píxeles
PROCESOS = 4


# --- Datos de cada escena, calculados con el código del curso ------------------


def datos_avalancha() -> dict:
    textos = ["Hello Blockchain", "hello Blockchain"]
    hashes = [sha256_hex(t.encode()) for t in textos]
    return {
        "texts": textos,
        "hashes": hashes,
        "bits": [a_bits(h) for h in hashes],
        "changed": bits_distintos(*hashes),
    }


def datos_merkle() -> dict:
    txs = [
        "Ana → Bruno 5",
        "Bruno → Carla 2",
        "Carla → Diego 1",
        "Diego → Ana 3",
        "Ana → Eva 4",
        "Eva → Bruno 6",
        "Bruno → Diego 1",
        "Carla → Ana 2",
    ]
    alteradas = [*txs[:2], "Carla → Diego 100", *txs[3:]]
    return {
        "txs": [txs, alteradas],
        "levels": [niveles_merkle(txs), niveles_merkle(alteradas)],
    }


def datos_firma() -> dict:
    # Semillas fijas y públicas: solo para que el video salga siempre igual.
    privada, publica = llave_desde_semilla(hashlib.sha256(b"video: Ana").digest())
    _, publica_eva = llave_desde_semilla(hashlib.sha256(b"video: Eva").digest())
    mensaje = b"Ana pays 5 BCY to Bruno"
    firma = firmar(privada, mensaje)
    casos = [
        ("Original message", "Checked with Ana's public key", publica, mensaje),
        ("Amount changed to 50", "Same signature, different message", publica,
         b"Ana pays 50 BCY to Bruno"),
        ("Checked with Eva's key", "Same message, wrong person", publica_eva, mensaje),
    ]
    return {
        "head": [["Message", mensaje.decode()], ["Signature", firma.hex()[:56] + "…"]],
        "cases": [
            [titulo, detalle, verificar_firma(llave, texto, firma)]
            for titulo, detalle, llave, texto in casos
        ],
        "labels": ["Valid", "Rejected"],
        "expected": [True, False, False],
    }


def datos_cadena() -> dict:
    def armar():
        cadena = [crear_genesis(0)]
        for i, tx in enumerate(["Ana → Bruno 5", "Bruno → Carla 2", "Diego → Ana 3"], 1):
            cadena.append(nuevo_bloque(cadena[-1], [tx], i))
        return cadena

    original, alterada = armar(), armar()
    alterada[1].datos = ["Ana → Mallory 500"]
    alterada[1].hash = alterada[1].calcular_hash()
    if not enlaces_correctos(original) or enlaces_correctos(alterada):
        raise SystemExit("La escena de la cadena no muestra lo que dice")
    return {
        "blocks": [
            [
                {"data": b.datos[0] if b.indice else "Genesis", "prev": b.hash_anterior, "hash": b.hash}
                for b in cadena
            ]
            for cadena in (original, alterada)
        ]
    }


def datos_cifrado() -> dict:
    """La misma demostración de examples/: CBC acepta un mensaje alterado y GCM lo rechaza."""
    llave = hashlib.sha256(b"video: AES").digest()
    original, deseado = "PAY 0010 to Ana.", "PAY 9990 to Ana."

    iv, cifrado = cifrar_cbc(llave, original)
    cambio = bytes(a ^ b for a, b in zip(original.encode(), deseado.encode()))
    recibido = descifrar_cbc(llave, bytes(a ^ b for a, b in zip(iv, cambio)), cifrado)

    nonce, cifrado, etiqueta = cifrar_gcm(llave, original.encode())
    alterado = bytes(a ^ b for a, b in zip(cifrado, cambio))
    try:
        descifrar_gcm(llave, nonce, alterado, etiqueta)
        aceptado = True
    except ValueError:
        aceptado = False
    return {
        "head": [["Sent", original], ["After tampering", recibido]],
        "cases": [
            ["AES-CBC", "Decrypts the altered message without any warning", recibido != deseado],
            ["AES-GCM", "Checks a tag first, so the same change fails", not aceptado],
        ],
        "labels": ["Detected", "Not detected"],
        "expected": [False, True],
    }


DATOS = {
    "avalanche": datos_avalancha,
    "merkle": datos_merkle,
    "signature": datos_firma,
    "chain": datos_cadena,
    "cipher": datos_cifrado,
}


def preparar_escenas() -> list[dict]:
    escenas = json.loads((AQUI / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    for escena in escenas:
        if nombre := escena.pop("from", None):
            datos = DATOS[nombre]()
            if "expected" in datos and [c[2] for c in datos["cases"]] != datos["expected"]:
                raise SystemExit(f"La escena '{nombre}' no muestra lo que dice")
            escena["checks" if "cases" in datos else nombre] = datos
            escena["caption"] = escena["caption"].replace("{changed}", str(datos.get("changed")))
        for paso in escena.get("terminal", []):
            if paso.pop("skip_run", False):  # se muestra como instrucción, no como evidencia
                paso["lines"] = []
                continue
            r = subprocess.run(
                paso["cmd"], shell=True, capture_output=True, text=True, cwd=RAIZ, timeout=120
            )
            # Un error nunca debe terminar en el video como si fuera el resultado.
            if r.returncode or paso.pop("expect") not in r.stdout:
                raise SystemExit(f"Falló: {paso['cmd']}\n{r.stdout[-300:]}{r.stderr[-300:]}")
            paso["lines"] = r.stdout.rstrip().split("\n")
    return escenas


# --- Dibujo --------------------------------------------------------------------


def abrir_navegador(p):
    return p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)


def abrir_escenas(navegador, escenas):
    pagina = navegador.new_page(
        viewport={"width": 1920, "height": 1080}, device_scale_factor=ESCALA
    )
    pagina.goto((AQUI / "player.html").as_uri())
    total = pagina.evaluate("data => build(data)", escenas)
    pagina.evaluate("() => document.fonts.ready.then(() => true)")
    return pagina, total


def dibujar_parte(args) -> None:
    escenas, carpeta, proceso = args
    with sync_playwright() as p:
        navegador = abrir_navegador(p)
        pagina, total = abrir_escenas(navegador, escenas)
        for cuadro in range(proceso, round(total * FPS), PROCESOS):
            pagina.evaluate("t => seek(t)", cuadro / FPS)
            pagina.screenshot(path=f"{carpeta}/{cuadro:05d}.jpg", type="jpeg", quality=95)
        navegador.close()


def revisar_diseno(escenas) -> None:
    """Falla si algo se sale del cuadro o no alcanza a verse, en vez de publicarlo cortado."""
    with sync_playwright() as p:
        navegador = abrir_navegador(p)
        pagina, _ = abrir_escenas(navegador, escenas)
        malas = pagina.evaluate("() => review()")
        navegador.close()
    if malas:
        raise SystemExit("Problemas de diseño:\n" + "\n".join(malas))


def main(salida: str) -> None:
    escenas = preparar_escenas()
    revisar_diseno(escenas)
    with tempfile.TemporaryDirectory() as cuadros:
        contexto = multiprocessing.get_context("spawn")
        with ProcessPoolExecutor(PROCESOS, mp_context=contexto) as grupo:
            list(grupo.map(dibujar_parte, [(escenas, cuadros, n) for n in range(PROCESOS)]))
        orden = (
            f"ffmpeg -nostdin -y -v error -framerate {FPS} -i {cuadros}/%05d.jpg -c:v libx264"
            " -preset slow -crf 17 -tune animation -pix_fmt yuv420p -movflags +faststart"
        )
        subprocess.run([*orden.split(), salida], check=True)


if __name__ == "__main__":
    main(sys.argv[1])
