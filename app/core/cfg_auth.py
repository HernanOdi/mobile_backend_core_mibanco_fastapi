from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.cfg_security import decode_token

bearer = HTTPBearer(auto_error=True)

def get_current_asesor(
    cred: HTTPAuthorizationCredentials = Depends(bearer),
) -> dict:
    """Devuelve el payload del asesor autenticado a partir del token Bearer."""
    payload = decode_token(cred.credentials)
    if not payload or "asesor_id" not in payload:
        raise HTTPException(status_code=401, detail="Token invalido o expirado")
    return payload


def get_current_cliente(
    cred: HTTPAuthorizationCredentials = Depends(bearer),
) -> dict:
    """Devuelve el payload del cliente autenticado (app de clientes)."""
    payload = decode_token(cred.credentials)
    if not payload or "cliente_id" not in payload:
        raise HTTPException(status_code=401, detail="Token invalido o expirado")
    return payload


def require_asesor_roles(*roles: str):
    allowed = set(roles)

    def _guard(payload: dict = Depends(get_current_asesor)) -> dict:
        if payload.get("perfil") not in allowed:
            raise HTTPException(status_code=403, detail="Permiso insuficiente para esta accion")
        return payload

    return _guard
