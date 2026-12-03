"""Security, Encryption-at-Rest, Tamper-Evident Hashing, and RBAC Module.

Implements STRIDE-aligned controls:
- Encryption at rest for biometric signature embeddings (Fernet / AES-128-CBC + HMAC-SHA256)
- SHA-256 tamper-evident hashing for cheque images and stored embeddings
- Local JWT authentication and role-based access control (auditor vs admin)
- Upload byte-size enforcement
"""

import hashlib
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Optional

import jwt
import numpy as np
from cryptography.fernet import Fernet
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
try:
    from dotenv import load_dotenv

    load_dotenv(PROJECT_ROOT / ".env", override=False)
except Exception:
    pass
KEY_FILE = PROJECT_ROOT / "config" / ".audit_master.key"
JWT_SECRET_FILE = PROJECT_ROOT / "config" / ".audit_jwt.secret"

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB hard cap per cheque upload

# Local demo credentials for presentation & RBAC verification (zero cloud calls)
DEMO_USERS: Dict[str, Dict[str, str]] = {
    "auditor": {"password_sha256": hashlib.sha256(b"auditor123").hexdigest(), "role": "auditor"},
    "admin": {"password_sha256": hashlib.sha256(b"admin123").hexdigest(), "role": "admin"},
}

_BEARER_SCHEME = HTTPBearer(auto_error=False)


def _load_or_create_fernet_key() -> bytes:
    """Loads Fernet encryption key from AUDIT_MASTER_KEY env or local keyring file."""
    env_key = os.environ.get("AUDIT_MASTER_KEY")
    if env_key:
        return env_key.encode("utf-8")
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    if KEY_FILE.exists():
        return KEY_FILE.read_bytes().strip()
    key = Fernet.generate_key()
    KEY_FILE.write_bytes(key)
    return key


def _load_or_create_jwt_secret() -> str:
    """Loads JWT HMAC signing secret from AUDIT_JWT_SECRET env or local secret file."""
    env_secret = os.environ.get("AUDIT_JWT_SECRET")
    if env_secret:
        return env_secret
    JWT_SECRET_FILE.parent.mkdir(parents=True, exist_ok=True)
    if JWT_SECRET_FILE.exists():
        return JWT_SECRET_FILE.read_text(encoding="utf-8").strip()
    secret = hashlib.sha256(os.urandom(32)).hexdigest()
    JWT_SECRET_FILE.write_text(secret, encoding="utf-8")
    return secret


def sha256_bytes(data: bytes) -> str:
    """Computes lowercase hexadecimal SHA-256 digest for raw byte payloads."""
    return hashlib.sha256(data).hexdigest()


def encrypt_embedding(embedding: np.ndarray) -> bytes:
    """Encrypts a 1D float32 signature embedding at rest using Fernet."""
    arr = np.asarray(embedding, dtype=np.float32).ravel()
    cipher = Fernet(_load_or_create_fernet_key())
    return cipher.encrypt(arr.tobytes())


def decrypt_embedding(embedding_enc: bytes) -> np.ndarray:
    """Decrypts an encrypted signature embedding back to a 1D float32 numpy array."""
    cipher = Fernet(_load_or_create_fernet_key())
    raw = cipher.decrypt(bytes(embedding_enc))
    return np.frombuffer(raw, dtype=np.float32).copy()


def issue_access_token(username: str, role: str, expires_minutes: int = 480) -> str:
    """Issues a local HS256 JWT token carrying user identity and RBAC role."""
    if role not in ("auditor", "admin"):
        raise ValueError(f"Unsupported role '{role}'.")
    now = datetime.now(timezone.utc)
    payload = {
        "sub": username,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=expires_minutes)).timestamp()),
    }
    return jwt.encode(payload, _load_or_create_jwt_secret(), algorithm="HS256")


def authenticate_demo_user(username: str, password: str) -> Optional[Dict[str, str]]:
    """Verifies local demo user credentials against salted-free SHA-256 store."""
    user = DEMO_USERS.get(username.strip().lower())
    if not user:
        return None
    if hashlib.sha256(password.encode("utf-8")).hexdigest() != user["password_sha256"]:
        return None
    role = user["role"]
    return {
        "username": username.strip().lower(),
        "role": role,
        "access_token": issue_access_token(username.strip().lower(), role),
        "token_type": "bearer",
    }


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decodes and validates a local HS256 JWT token."""
    try:
        payload = jwt.decode(token, _load_or_create_jwt_secret(), algorithms=["HS256"])
        if payload.get("role") not in ("auditor", "admin"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid token role.")
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Access token expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token.")


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_BEARER_SCHEME),
) -> Dict[str, Any]:
    """FastAPI dependency enforcing Bearer token authentication."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return decode_access_token(credentials.credentials)


def require_role(*allowed_roles: str):
    """FastAPI dependency factory enforcing RBAC role authorization."""
    def _checker(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        if user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.get('role')}' lacks permission. Required: {list(allowed_roles)}.",
            )
        return user

    return _checker
