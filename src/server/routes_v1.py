"""
REALITY SERVER - ROUTES V1
Definición de endpoints para la API v1.

IDIOMA: ESPAÑOL.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from src.server.api_models import SessionRequest, SessionResponse, UserRequest
from src.server.pipeline_service import PipelineService
from src.core.contracts import UserProfile

router = APIRouter(prefix="/api/v1", tags=["sessions"])

# Servicio Singleton (o dependencia)
_pipeline = PipelineService()

@router.post("/generate_session", response_model=SessionResponse)
def generate_session(req: SessionRequest):
    """
    Genera una sesión completa (Logic -> Script -> Voice -> Audio).
    """
    try:
        # Convertir Request a Domain Object
        user_profile = UserProfile(
            id=req.user.id,
            name=req.user.name,
            clinical_flags=req.user.clinical_flags,
            recents=req.user.recents
        )
        
        response = _pipeline.generate_session(
            user_profile=user_profile,
            goal=req.goal,
            duration_sec=req.duration_sec,
            seed=req.seed,
            render_max_sec=req.render_max_sec
        )
        
        return response
        
    except Exception as e:
        # Log exception
        import logging
        logging.getLogger("API").error(f"Error generando sesión: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sessions/{session_id}")
def get_session(session_id: str):
    """
    Retorna info de sesión existente (Placeholder).
    En un sistema real, consultaríamos DB o FileSystem.
    """
    # TODO: Implementar persistencia de metadatos para recuperación.
    # Por ahora solo devolvemos 404 ya que no tenemos DB.
    raise HTTPException(status_code=404, detail="Persistence not implemented yet")
