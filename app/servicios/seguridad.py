"""Funciones criptográficas para proteger las contraseñas del docente."""

import base64
import binascii
import hashlib
import hmac
import os

ITERACIONES_PBKDF2 = 600_000
BYTES_SAL = 16


def generar_hash(contrasena: str) -> str:
    """Crea un hash PBKDF2-HMAC-SHA256 con una sal nueva de 16 bytes."""
    sal = os.urandom(BYTES_SAL)
    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal,
        ITERACIONES_PBKDF2,
    )
    sal_texto = base64.b64encode(sal).decode("ascii")
    hash_texto = base64.b64encode(derivado).decode("ascii")
    return f"pbkdf2_sha256${ITERACIONES_PBKDF2}${sal_texto}${hash_texto}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica una contraseña con comparación segura en tiempo constante."""
    try:
        algoritmo, iteraciones_texto, sal_texto, hash_texto = hash_guardado.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        iteraciones = int(iteraciones_texto)
        sal = base64.b64decode(sal_texto, validate=True)
        hash_esperado = base64.b64decode(hash_texto, validate=True)
    except (ValueError, binascii.Error):
        return False

    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal,
        iteraciones,
    )
    return hmac.compare_digest(derivado, hash_esperado)
