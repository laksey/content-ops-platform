from typing import Any, Dict
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/health")
async def health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Health check endpoint
    Проверяет состояние всех ключевых компонентов системы
    """
    try:
        # Check database connection
        db.execute("SELECT 1")
        db_status = "connected"
        logger.info("Database health check passed")
        
    except Exception as e:
        db_status = "disconnected"
        logger.error("Database health check failed", error=str(e))
        
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "SERVICE_UNAVAILABLE",
                "message": "Database connection failed",
                "details": str(e) if settings.DEBUG else None
            }
        )
    
    # Basic health info
    return {
        "status": "ok",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "database": db_status,
        "timestamp": datetime.utcnow().isoformat(),
        "features": {
            "admin_panel": settings.ENABLE_ADMIN_PANEL,
            "text_studio": settings.ENABLE_TEXT_STUDIO,
            "image_generation": settings.ENABLE_IMAGE_GENERATION,
            "voice_processing": settings.ENABLE_VOICE_PROCESSING,
            "auto_publishing": settings.ENABLE_AUTO_PUBLISHING
        }
    }


@router.get("/models/free")
async def get_free_models(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Get available free models
    Возвращает список доступных бесплатных LLM моделей
    """
    try:
        # TODO: Implement actual free models retrieval from database
        # For now return mock data
        mock_models = [
            {
                "id": "qwen/qwen-2-7b-instruct:free",
                "name": "Qwen 2 7B Instruct",
                "type": "text",
                "price": 0,
                "status": "active",
                "context_length": 32768,
                "updated_at": datetime.utcnow().isoformat()
            },
            {
                "id": "mistralai/mistral-7b-instruct:free", 
                "name": "Mistral 7B Instruct",
                "type": "text",
                "price": 0,
                "status": "active",
                "context_length": 32768,
                "updated_at": datetime.utcnow().isoformat()
            },
            {
                "id": "google/gemma-7b-it:free",
                "name": "Gemma 7B IT",
                "type": "text", 
                "price": 0,
                "status": "active",
                "context_length": 8192,
                "updated_at": datetime.utcnow().isoformat()
            }
        ]
        
        logger.info("Free models retrieved", count=len(mock_models))
        
        return {
            "models": mock_models,
            "last_updated": datetime.utcnow().isoformat(),
            "count": len(mock_models),
            "status": "success"
        }
        
    except Exception as e:
        logger.error("Failed to retrieve free models", error=str(e))
        raise HTTPException(
            status_code=500,
            detail={
                "error_code": "MODELS_RETRIEVAL_FAILED", 
                "message": "Failed to retrieve free models",
                "details": str(e) if settings.DEBUG else None
            }
        )