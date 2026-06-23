from fastapi import APIRouter

from app.services.svc_tarifario import tarifario_publico

router = APIRouter()


@router.get("")
def obtener_tarifario():
    """Tarifario oficial vigente integrado desde Tarifario General V222."""
    return tarifario_publico()
