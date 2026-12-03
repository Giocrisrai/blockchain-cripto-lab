"""
ejemplo_aes.py — Ejemplo RESUELTO de cifrado AES-256-CBC
========================================================
Este archivo es de REFERENCIA. Consulta este código si necesitas
ayuda para completar los TODO en encriptador.py.

⚠️ No copies y pegues: entiende cada línea antes de implementarla.

La segunda parte muestra una limitación importante de CBC: no detecta
modificaciones del texto cifrado. Para eso existe el cifrado autenticado
(AES-GCM), que se muestra en ejemplo_aes_gcm.py.
"""

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad


def cifrar_cbc(key, mensaje):
    """Cifra un str con AES-CBC. Retorna (iv, ciphertext)."""
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(mensaje.encode("utf-8"), AES.block_size))
    return cipher.iv, ciphertext


def descifrar_cbc(key, iv, ciphertext):
    """Descifra con AES-CBC y retorna el str original."""
    cipher = AES.new(key, AES.MODE_CBC, iv=iv)
    return unpad(cipher.decrypt(ciphertext), AES.block_size).decode("utf-8")


def demo_cifrado_aes():
    """Demostración completa del proceso de cifrado y descifrado AES-256."""

    print("=" * 60)
    print("  DEMO: Cifrado simétrico AES-256-CBC con PyCryptodome")
    print("=" * 60)

    # ── 1. Texto plano ──
    mensaje = "Hola Blockchain! Este mensaje será cifrado con AES-256."
    plaintext_bytes = mensaje.encode("utf-8")
    print(f"\n1. Texto plano:     '{mensaje}'")
    print(f"   Tamaño:          {len(plaintext_bytes)} bytes")

    # ── 2. Generar llave ──
    key = get_random_bytes(32)  # 32 bytes = 256 bits
    print(f"\n2. Llave generada:  {key.hex()}")
    print(f"   Tamaño llave:    {len(key)} bytes ({len(key) * 8} bits)")

    # ── 3. Cifrar ──
    cipher_enc = AES.new(key, AES.MODE_CBC)
    iv = cipher_enc.iv
    padded = pad(plaintext_bytes, AES.block_size)
    ciphertext = cipher_enc.encrypt(padded)

    print("\n3. Cifrado:")
    print(f"   IV:              {iv.hex()}")
    print(f"   IV tamaño:       {len(iv)} bytes")
    print(f"   Padding:         {len(plaintext_bytes)} → {len(padded)} bytes")
    print(f"   Texto cifrado:   {ciphertext.hex()}")
    print(f"   Tamaño cifrado:  {len(ciphertext)} bytes")

    # ── 4. Descifrar ──
    cipher_dec = AES.new(key, AES.MODE_CBC, iv=iv)
    padded_dec = cipher_dec.decrypt(ciphertext)
    plaintext_dec = unpad(padded_dec, AES.block_size)
    mensaje_dec = plaintext_dec.decode("utf-8")

    print(f"\n4. Descifrado:      '{mensaje_dec}'")

    # ── 5. Verificar ──
    assert mensaje == mensaje_dec, "ERROR: Los mensajes no coinciden!"
    print("\n5. Verificación:    ✅ El mensaje descifrado es idéntico al original.")

    return mensaje_dec


def demo_maleabilidad_cbc():
    """
    CBC no protege la INTEGRIDAD: un atacante que conoce el formato del
    mensaje puede modificar el texto cifrado (o el IV) para cambiar el
    texto descifrado a su gusto, sin conocer la llave y sin que el
    receptor lo note.

    En CBC, el primer bloque descifrado es  D_k(C1) XOR IV.  Si el atacante
    hace XOR del IV con (texto_conocido XOR texto_deseado), el receptor
    obtiene texto_deseado en el primer bloque.
    """
    print(f"\n{'=' * 60}")
    print("  DEMO: CBC no detecta modificaciones (maleabilidad)")
    print("=" * 60)

    key = get_random_bytes(32)
    original = "PAGAR 0010 a Ana"  # exactamente 16 bytes = 1 bloque
    iv, ciphertext = cifrar_cbc(key, original)

    # El atacante NO conoce la llave; solo modifica el IV que viaja en claro.
    deseado = "PAGAR 9990 a Ana"
    delta = bytes(a ^ b for a, b in zip(original.encode(), deseado.encode()))
    iv_alterado = bytes(a ^ b for a, b in zip(iv, delta))

    resultado = descifrar_cbc(key, iv_alterado, ciphertext)
    print(f"\n   Mensaje enviado:     '{original}'")
    print(f"   Mensaje recibido:    '{resultado}'")
    print("   ⚠️ El descifrado 'funcionó' y nadie se enteró del cambio.")
    print("   → Por eso se recomienda cifrado autenticado (AES-GCM).")
    return resultado


if __name__ == "__main__":
    demo_cifrado_aes()
    demo_maleabilidad_cbc()
