"""Windows DPAPI-backed local secret store (keeps DB credentials out of project files)."""

import base64
import ctypes
import ctypes.wintypes
import json
import os
from pathlib import Path
from typing import Dict


class _DATA_BLOB(ctypes.Structure):
    _fields_ = [
        ("cbData", ctypes.wintypes.DWORD),
        ("pbData", ctypes.POINTER(ctypes.c_char)),
    ]


def _get_store_path() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".skillmatch_ai")
    return base / "SkillMatchAI" / "secrets.dpapi"


def _dpapi_protect(raw_bytes: bytes) -> bytes:
    if os.name != "nt":
        raise RuntimeError("DPAPI encryption is only supported on Windows.")
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    in_buf = ctypes.create_string_buffer(raw_bytes, len(raw_bytes))
    in_blob = _DATA_BLOB(len(raw_bytes), in_buf)
    out_blob = _DATA_BLOB()
    if not crypt32.CryptProtectData(
        ctypes.byref(in_blob),
        "SkillMatchAI",
        None,
        None,
        None,
        0,
        ctypes.byref(out_blob),
    ):
        raise ctypes.WinError()
    try:
        return ctypes.string_at(out_blob.pbData, out_blob.cbData)
    finally:
        kernel32.LocalFree(out_blob.pbData)


def _dpapi_unprotect(enc_bytes: bytes) -> bytes:
    if os.name != "nt":
        raise RuntimeError("DPAPI decryption is only supported on Windows.")
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    in_buf = ctypes.create_string_buffer(enc_bytes, len(enc_bytes))
    in_blob = _DATA_BLOB(len(enc_bytes), in_buf)
    out_blob = _DATA_BLOB()
    if not crypt32.CryptUnprotectData(
        ctypes.byref(in_blob),
        None,
        None,
        None,
        None,
        0,
        ctypes.byref(out_blob),
    ):
        raise ctypes.WinError()
    try:
        return ctypes.string_at(out_blob.pbData, out_blob.cbData)
    finally:
        kernel32.LocalFree(out_blob.pbData)


def save_dpapi_secrets(secrets_dict: Dict[str, str]) -> Path:
    """Encrypt and store a dictionary of secrets in %LOCALAPPDATA%/SkillMatchAI/secrets.dpapi."""
    target = _get_store_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(secrets_dict).encode("utf-8")
    encrypted = _dpapi_protect(payload)
    target.write_text(base64.b64encode(encrypted).decode("ascii"), encoding="ascii")
    return target


def load_dpapi_secrets() -> Dict[str, str]:
    """Decrypt and return secrets from %LOCALAPPDATA%/SkillMatchAI/secrets.dpapi if present."""
    target = _get_store_path()
    if not target.exists():
        return {}
    try:
        raw_b64 = target.read_text(encoding="ascii").strip()
        if not raw_b64:
            return {}
        encrypted = base64.b64decode(raw_b64)
        decrypted = _dpapi_unprotect(encrypted)
        data = json.loads(decrypted.decode("utf-8"))
        return {str(k): str(v) for k, v in data.items()}
    except Exception:
        return {}


if __name__ == "__main__":
    import getpass

    db_pwd = getpass.getpass("Enter MySQL DB_PASSWORD to encrypt with Windows DPAPI: ")
    existing = load_dpapi_secrets()
    if db_pwd:
        existing["DB_PASSWORD"] = db_pwd
    if not existing.get("SECRET_KEY"):
        import secrets

        existing["SECRET_KEY"] = secrets.token_hex(32)
    path = save_dpapi_secrets(existing)
    print(f"Encrypted secrets saved outside project at: {path}")
