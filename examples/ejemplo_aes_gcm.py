"""
ejemplo_aes_gcm.py — Ejemplo RESUELTO de cifrado autenticado AES-256-GCM
========================================================================
Complemento de la Actividad 1.1 (lectura recomendada, no evaluada).

AES-CBC (el modo de encriptador.py) da confidencialidad, pero no detecta
si alguien modificó el texto cifrado (ver demo_maleabilidad_cbc en
ejemplo_aes.py). AES-GCM (NIST SP 800-38D) es un modo de *cifrado
autenticado*: además del texto cifrado produce una etiqueta (tag) de
16 bytes. Al descifrar se verifica la etiqueta; si el texto cifrado, el
nonce o los datos asociados cambiaron, el descifrado FALLA con error.

Reglas de uso:
    - El nonce (12 bytes) no es secreto, pero NUNCA debe repetirse con la
      misma llave. Repetirlo rompe la confidencialidad y la autenticación.
    - No hace falta padding: GCM cifra en modo contador.
"""

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


def cifrar_gcm(key, mensaje, datos_asociados=b""):
    """
    Cifra y autentica un mensaje.

    Args:
        key (bytes): Llave de 16, 24 o 32 bytes (32 = AES-256).
        mensaje (bytes): Texto plano.
        datos_asociados (bytes): Datos que viajan EN CLARO pero quedan
            protegidos contra modificación (p. ej. una cabecera).

    Returns:
        tuple: (nonce, ciphertext, tag)
    """
    # Nonce aleatorio de 12 bytes (96 bits), el tamaño recomendado en SP 800-38D.
    cipher = AES.new(key, AES.MODE_GCM, nonce=get_random_bytes(12))
    cipher.update(datos_asociados)
    ciphertext, tag = cipher.encrypt_and_digest(mensaje)
    return cipher.nonce, ciphertext, tag


def descifrar_gcm(key, nonce, ciphertext, tag, datos_asociados=b""):
    """
    Verifica y descifra. Lanza ValueError si algo fue modificado.
    """
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    cipher.update(datos_asociados)
    return cipher.decrypt_and_verify(ciphertext, tag)


def demo_gcm():
    print("=" * 60)
    print("  DEMO: Cifrado autenticado AES-256-GCM")
    print("=" * 60)

    key = get_random_bytes(32)
    cabecera = b"de:ana;para:bruno"
    mensaje = "PAGAR 0010 a Ana".encode()

    nonce, ciphertext, tag = cifrar_gcm(key, mensaje, cabecera)
    print(f"\n1. Nonce:          {nonce.hex()}")
    print(f"   Texto cifrado:  {ciphertext.hex()}  ({len(ciphertext)} bytes, sin padding)")
    print(f"   Etiqueta (tag): {tag.hex()}")

    recuperado = descifrar_gcm(key, nonce, ciphertext, tag, cabecera)
    print(f"\n2. Descifrado correcto: '{recuperado.decode()}'")

    # Un atacante cambia un bit del texto cifrado
    alterado = bytearray(ciphertext)
    alterado[6] ^= 0x01
    try:
        descifrar_gcm(key, nonce, bytes(alterado), tag, cabecera)
        detectado = False
        print("\n3. ⚠️ La modificación NO fue detectada (no debería ocurrir)")
    except ValueError as e:
        detectado = True
        print(f"\n3. Texto cifrado alterado → ✅ detectado: {e}")

    # También se detecta un cambio en los datos asociados (que viajan en claro)
    try:
        descifrar_gcm(key, nonce, ciphertext, tag, b"de:ana;para:mallory")
        print("4. ⚠️ La cabecera alterada NO fue detectada (no debería ocurrir)")
    except ValueError:
        print("4. Cabecera alterada       → ✅ detectado")

    return detectado


if __name__ == "__main__":
    demo_gcm()
