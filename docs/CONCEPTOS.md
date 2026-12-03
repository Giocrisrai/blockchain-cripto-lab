# Referencia de conceptos criptográficos para blockchain

Apoyo teórico de la Actividad 1.1 y de los laboratorios L1 a L5. Cada sección indica la
fuente primaria; la lista completa está al final.

**Idea central.** Una blockchain usa principalmente dos herramientas criptográficas:
**funciones hash** (para enlazar bloques, resumir transacciones y la prueba de trabajo) y
**firmas digitales** (para autorizar transacciones). El **cifrado** (simétrico o asimétrico)
**no** forma parte del consenso: los bloques de Bitcoin o Ethereum son públicos y nadie los
descifra. El cifrado sí aparece alrededor de la blockchain, por ejemplo cuando una billetera
guarda la llave privada cifrada en disco.

| Herramienta | Qué garantiza | Dónde aparece en una blockchain |
|---|---|---|
| Cifrado simétrico (AES) | Confidencialidad | Billeteras que cifran la llave privada guardada; canales cifrados entre nodos |
| Cifrado autenticado (AES-GCM, ChaCha20-Poly1305) | Confidencialidad + integridad | Igual que el anterior; es lo recomendado hoy |
| Función hash (SHA-256, Keccak-256) | Integridad, huella digital | Enlace entre bloques, árbol de Merkle, prueba de trabajo, direcciones |
| Firma digital (ECDSA, Schnorr, EdDSA) | Autenticidad, integridad, no repudio | Cada transacción va firmada por quien gasta los fondos |

---

## 1. Cifrado simétrico

Una **única llave secreta** sirve para cifrar y para descifrar.

```
            llave                       llave
              │                           │
              ▼                           ▼
texto plano ──► [cifrar] ──► texto cifrado ──► [descifrar] ──► texto plano
```

- **Ventajas:** rápido, sirve para grandes volúmenes de datos.
- **Desventaja principal:** la distribución de llaves. Emisor y receptor deben compartir la
  llave antes de comunicarse, por un canal seguro. Si la llave se filtra, todo lo cifrado
  con ella queda expuesto.

Terminología: *plaintext* = **texto plano**; *ciphertext* = **texto cifrado**.

### AES (Advanced Encryption Standard)

Estándar del NIST publicado en 2001 como FIPS 197 (actualizado en 2023), basado en el
algoritmo Rijndael de Daemen y Rijmen. Cifra bloques de **128 bits** con llaves de 128, 192 o
256 bits.

| Variante | Llave | Rondas |
|---|---|---|
| AES-128 | 128 bits | 10 |
| AES-192 | 192 bits | 12 |
| AES-256 | 256 bits | 14 |

No se conocen ataques prácticos contra AES usado correctamente; la seguridad depende del modo
de operación y del manejo de llaves e IV.

### DES (Data Encryption Standard)

Publicado en 1977 (FIPS 46) y **retirado por el NIST en 2005**. Usa bloques de 64 bits y una
llave de 64 bits de los cuales solo **56 son efectivos** (8 son de paridad).

| Aspecto | DES | AES-256 |
|---|---|---|
| Llave efectiva | 56 bits | 256 bits |
| Bloque | 64 bits | 128 bits |
| Estado | Retirado (inseguro) | Vigente |

**¿Por qué DES es inseguro?** Con 56 bits hay 2^56 ≈ 7,2 × 10^16 llaves posibles, un número
que se puede recorrer por fuerza bruta. En 1998 la máquina *Deep Crack* de la Electronic
Frontier Foundation encontró una llave DES en unos dos días, y en enero de 1999, junto con la
red distribuida distributed.net, lo logró en 22 horas y 15 minutos. Con AES-256 el espacio es
2^256: la fuerza bruta no es una opción.

### Modo de operación CBC (Cipher Block Chaining)

AES cifra un bloque de 16 bytes; un *modo de operación* define cómo cifrar mensajes más
largos (NIST SP 800-38A). En CBC, cada bloque de texto plano se combina (XOR) con el bloque
cifrado anterior antes de cifrarse; el primer bloque se combina con el **IV**.

```
      P1               P2               P3
      │                │                │
IV ──►⊕       ┌───────►⊕       ┌───────►⊕
      │       │        │       │        │
      ▼       │        ▼       │        ▼
   [AES_k]    │     [AES_k]    │     [AES_k]
      │       │        │       │        │
      ▼       │        ▼       │        ▼
      C1 ─────┘        C2 ─────┘        C3
```

**Vector de inicialización (IV).** 16 bytes que hacen que cifrar el mismo texto con la misma
llave dé resultados distintos.

- **No es secreto:** viaja junto al texto cifrado (en `encriptador.py`, los primeros 16 bytes
  del archivo `.enc`).
- En CBC debe ser **impredecible** y **nuevo en cada cifrado** (SP 800-38A, apéndice C). Por
  eso se genera al azar; un IV fijo o predecible debilita el cifrado.

### Padding (relleno) PKCS#7

CBC trabaja con bloques completos de 16 bytes, así que el último bloque se rellena. En PKCS#7
cada byte de relleno vale el número de bytes agregados.

```
"Hola" (4 bytes)        → 4 + 12 bytes de relleno (0x0c) = 16 bytes
20 bytes                → 20 + 12 bytes de relleno       = 32 bytes
16 bytes (bloque justo) → 16 + 16 bytes de relleno (0x10) = 32 bytes
```

Si el texto ya es múltiplo de 16 se agrega un bloque completo de relleno: así `unpad` siempre
sabe cuánto quitar.

### Limitación de CBC: no autentica

CBC da **confidencialidad**, pero **no integridad**: si alguien modifica el texto cifrado o el
IV, el descifrado puede "funcionar" y entregar un texto alterado sin que el receptor lo note.
En particular, cambiar un bit del IV cambia exactamente el mismo bit del primer bloque
descifrado. `examples/ejemplo_aes.py` (función `demo_maleabilidad_cbc`) lo muestra
transformando "PAGAR 0010" en "PAGAR 9990" sin conocer la llave.

### Lo recomendado: cifrado autenticado (AES-GCM)

**AES-GCM** (NIST SP 800-38D) cifra y además calcula una **etiqueta de autenticación** (tag)
de 16 bytes. Al descifrar se verifica la etiqueta: si cambió un solo bit del texto cifrado,
del nonce o de los *datos asociados*, el descifrado falla con error. Ver
`examples/ejemplo_aes_gcm.py`.

- El **nonce** (96 bits recomendados) no es secreto, pero **nunca debe repetirse con la misma
  llave**: repetirlo compromete la confidencialidad y la autenticación.
- No necesita padding.

La Actividad 1.1 usa CBC porque deja ver las piezas (IV, bloques, padding). En un sistema
real conviene usar cifrado autenticado.

---

## 2. Criptografía asimétrica (de llave pública)

Cada participante tiene un **par de llaves** relacionadas matemáticamente:

- **Llave privada:** secreta; solo la conoce su dueño.
- **Llave pública:** se comparte con todos. Obtener la privada a partir de la pública es
  computacionalmente inviable.

Resuelve el problema de distribución de llaves del cifrado simétrico (Diffie y Hellman, 1976)
y permite dos usos distintos:

| Uso | Se usa la llave… | Para… |
|---|---|---|
| Cifrar | **pública** del receptor (descifra con su privada) | Confidencialidad |
| Firmar | **privada** del firmante (cualquiera verifica con su pública) | Autenticidad e integridad |

Las blockchains usan sobre todo el **segundo**: las firmas digitales.

### Firmas digitales

Una firma válida demuestra:

1. **Autenticidad:** la creó quien tiene la llave privada.
2. **Integridad:** el mensaje no cambió después de firmarse.
3. **No repudio:** el firmante no puede negar haberlo firmado.

Firmar **no cifra**: el mensaje sigue siendo público.

Algoritmos relevantes:

- **ECDSA** sobre la curva **secp256k1**: Bitcoin y Ethereum. Desde la actualización Taproot
  (2021), Bitcoin también usa firmas **Schnorr** (BIP 340) sobre la misma curva.
- **EdDSA / Ed25519** (RFC 8032; aprobado por el NIST en FIPS 186-5, 2023): llaves públicas
  de 32 bytes y firmas de 64 bytes. Lo usan otras redes, como Solana o Stellar. Es el que
  usan los laboratorios L3 y L5.

### Direcciones

Una dirección es un identificador derivado de la llave pública mediante hashes:

- **Bitcoin (P2PKH):** RIPEMD-160(SHA-256(llave pública)), codificado con Base58Check, que
  incluye un código de control para detectar errores de tipeo. Los formatos más recientes usan
  Bech32.
- **Ethereum:** los últimos 20 bytes de Keccak-256(llave pública).

El laboratorio L3 usa un formato didáctico con la misma estructura: hash de la llave pública,
truncado, más un código de control.

---

## 3. Funciones hash criptográficas

Una función hash toma una entrada de **cualquier tamaño** y produce una salida de **tamaño
fijo**. SHA-256 (NIST FIPS 180-4) produce 256 bits (64 caracteres hexadecimales).

```
"Hola"       → SHA-256 → e633f4fc79badea1dc5db970cf397c8248bac47cc3acf9915ba60b5d76b0e88f
"Hola Mundo" → SHA-256 → c3a4a2e49d91f2177113a9adfcb9ef9af9679dc4557a0a3a4602e1bd39a6f481
"hola Mundo" → SHA-256 → 00256edc2cabb60f547b376373e936ac4a5ba78a0ca00960eea3703ac2a707c5
```

### Propiedades

1. **Determinista:** la misma entrada produce siempre la misma salida.
2. **Resistencia a preimagen (unidireccional):** dado un hash, es computacionalmente inviable
   encontrar una entrada que lo produzca.
3. **Resistencia a segunda preimagen:** dada una entrada, es inviable encontrar *otra* con el
   mismo hash.
4. **Resistencia a colisiones:** es inviable encontrar *dos* entradas cualesquiera con el mismo
   hash. Las colisiones existen (hay infinitas entradas y 2^256 salidas), pero por la *paradoja
   del cumpleaños* encontrar una exige del orden de 2^(n/2) intentos: 2^128 para SHA-256.
5. **Efecto avalancha:** cambiar un bit de la entrada cambia, en promedio, la mitad de los bits
   de la salida, sin patrón aparente (ver laboratorio L1).

"Inviable" significa que, con los recursos de cómputo conocidos, tomaría un tiempo
astronómico; no que sea matemáticamente imposible.

### Uso en blockchain

- **Enlace entre bloques:** cada bloque guarda el hash del anterior; modificar un bloque
  rompe todos los enlaces siguientes. La idea de encadenar documentos con hashes para fecharlos
  viene de Haber y Stornetta (1991).
- **Árbol de Merkle:** resume las transacciones del bloque en un solo hash (sección 4).
- **Prueba de trabajo:** buscar un hash que cumpla una condición (sección 5).
- **Direcciones:** se derivan de la llave pública con hashes (sección 2).

Bitcoin usa **doble SHA-256** en la cabecera de los bloques y en los identificadores de
transacción. Ethereum usa **Keccak-256**, la versión original de lo que luego se estandarizó
como SHA-3 (FIPS 202) con un relleno distinto, así que sus resultados no coinciden con
SHA3-256.

---

## 4. Árbol de Merkle

Propuesto por Ralph Merkle (1987). Las hojas son los hashes de las transacciones; cada nodo
interno es el hash de sus dos hijos; la **raíz** resume todo el conjunto.

```
                 raíz = H(n01 ‖ n23)
               /                   \
       n01 = H(ha ‖ hb)      n23 = H(hc ‖ hd)
         /       \             /       \
       ha        hb          hc        hd        ← ha = H(tx_a), …
```

- Cambiar cualquier transacción cambia la raíz.
- **Prueba de inclusión:** para demostrar que `tx_c` está en el bloque basta entregar los
  hashes hermanos del camino a la raíz (`hd` y `n01`): unos log2(n) hashes en vez de n
  transacciones. Así verifica un nodo liviano (Nakamoto, 2008, sección 8: *Simplified Payment
  Verification*).
- Si un nivel tiene un número impar de nodos, Bitcoin duplica el último. Esa regla permite
  que dos listas distintas tengan la misma raíz (`[a, b, c]` y `[a, b, c, c]`), lo que originó
  la vulnerabilidad CVE-2012-2459.
- Certificate Transparency (RFC 6962) usa prefijos distintos para hojas (`0x00`) y nodos
  (`0x01`) para que un nodo interno no pueda hacerse pasar por una hoja. El laboratorio L2
  usa esos prefijos.

---

## 5. Prueba de trabajo (Proof of Work)

Para agregar un bloque hay que encontrar un **nonce** tal que el hash del bloque cumpla una
condición difícil. La idea viene de Hashcash (Back, 1997/2002) y es la base del consenso de
Bitcoin (Nakamoto, 2008, sección 4).

- **Costosa de producir, barata de verificar:** encontrar el nonce exige en promedio muchos
  intentos; verificarlo exige un solo hash.
- En el laboratorio L4 la condición es "el hash empieza con *d* ceros hexadecimales": cada
  cero adicional multiplica el trabajo esperado por 16 (16^d intentos en promedio).
- Bitcoin, en rigor, exige que el hash (como número de 256 bits) sea **menor que un
  objetivo** (*target*), y ajusta ese objetivo cada 2016 bloques para mantener un promedio
  cercano a un bloque cada 10 minutos.
- **Por qué protege la historia:** para modificar un bloque antiguo hay que rehacer su prueba
  de trabajo y la de todos los bloques posteriores, y además alcanzar a la cadena honesta, que
  sigue creciendo. Nakamoto (sección 11) muestra que la probabilidad de lograrlo cae
  exponencialmente con el número de bloques de ventaja, mientras los nodos honestos controlen
  la mayoría del poder de cómputo.

La seguridad de la prueba de trabajo es **económica**: reescribir la historia no es
imposible, es caro. Otras redes usan otros mecanismos de consenso (por ejemplo, prueba de
participación en Ethereum desde 2022).

---

## Glosario

| Término | Definición |
|---|---|
| **Texto plano** (*plaintext*) | Mensaje original, sin cifrar |
| **Texto cifrado** (*ciphertext*) | Resultado de cifrar; ilegible sin la llave |
| **Llave** (*key*) | Secreto que controla el cifrado o la firma |
| **IV** | Vector de inicialización: valor aleatorio, no secreto, que inicia el cifrado en CBC |
| **Nonce** | Número que se usa una sola vez (en GCM, en transacciones o en la prueba de trabajo) |
| **Padding** | Relleno para completar el último bloque |
| **CSPRNG** | Generador de números aleatorios criptográficamente seguro (`get_random_bytes`, `secrets`) |
| **Hash** | Huella digital de tamaño fijo de cualquier contenido |
| **SHA-256** | Función hash estándar (FIPS 180-4) de 256 bits |
| **CBC** | Modo de cifrado por bloques encadenados (SP 800-38A) |
| **GCM** | Modo de cifrado autenticado (SP 800-38D) |
| **Firma digital** | Prueba, verificable con la llave pública, de que el dueño de la llave privada aprobó un mensaje |
| **Raíz de Merkle** | Hash que resume todas las transacciones de un bloque |
| **Prueba de trabajo** | Búsqueda de un nonce que haga cumplir al hash del bloque una condición de dificultad |

---

## Fuentes

### Estándares y especificaciones

- NIST (2001, actualización 2023). *FIPS 197: Advanced Encryption Standard (AES)*.
  https://doi.org/10.6028/NIST.FIPS.197-upd1
- NIST (1999). *FIPS 46-3: Data Encryption Standard (DES)*. Retirado en 2005.
- NIST (2001). *SP 800-38A: Recommendation for Block Cipher Modes of Operation*.
  https://doi.org/10.6028/NIST.SP.800-38A
- NIST (2007). *SP 800-38D: Recommendation for Block Cipher Modes of Operation:
  Galois/Counter Mode (GCM) and GMAC*. https://doi.org/10.6028/NIST.SP.800-38D
- NIST (2015). *FIPS 180-4: Secure Hash Standard (SHS)*. https://doi.org/10.6028/NIST.FIPS.180-4
- NIST (2023). *FIPS 186-5: Digital Signature Standard (DSS)*. https://doi.org/10.6028/NIST.FIPS.186-5
- Josefsson, S. y Liusvaara, I. (2017). *RFC 8032: Edwards-Curve Digital Signature Algorithm
  (EdDSA)*. IETF. https://www.rfc-editor.org/rfc/rfc8032
- Laurie, B., Langley, A. y Kasper, E. (2013). *RFC 6962: Certificate Transparency*. IETF.
  https://www.rfc-editor.org/rfc/rfc6962
- Wuille, P., Nick, J. y Ruffing, T. (2020). *BIP 340: Schnorr Signatures for secp256k1*.
  https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki

### Artículos

- Nakamoto, S. (2008). *Bitcoin: A Peer-to-Peer Electronic Cash System*.
  https://bitcoin.org/bitcoin.pdf
- Diffie, W. y Hellman, M. (1976). New Directions in Cryptography. *IEEE Transactions on
  Information Theory*, 22(6), 644–654.
- Merkle, R. C. (1988). A Digital Signature Based on a Conventional Encryption Function.
  *Advances in Cryptology — CRYPTO '87*, LNCS 293, 369–378.
- Haber, S. y Stornetta, W. S. (1991). How to Time-Stamp a Digital Document. *Journal of
  Cryptology*, 3(2), 99–111.
- Back, A. (2002). *Hashcash — A Denial of Service Counter-Measure*.
  http://www.hashcash.org/papers/hashcash.pdf
- Electronic Frontier Foundation (1998). *Cracking DES: Secrets of Encryption Research,
  Wiretap Politics & Chip Design*. O'Reilly.

### Bibliografía del curso y documentación

- Arboledas Brihuega, D. (2017). *Criptografía sin secretos con Python*. RA-MA Editorial.
- [PyCryptodome Documentation](https://pycryptodome.readthedocs.io/)
- [Python hashlib](https://docs.python.org/3/library/hashlib.html)
