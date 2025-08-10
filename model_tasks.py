import httpx
from datetime import datetime
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.free_models import FreeModel
from app.core.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def update_free_models(self):
    """
    Обновление списка бесплатных моделей с OpenRouter
    Запускается автоматически раз в сутки через Celery Beat
    """
    db: Session = SessionLocal()
    
    try:
        logger.info("Starting free models update task")
        
        # Пока что используем заглушку с тестовыми данными
        # TODO: Заменить на реальный API запрос к OpenRouter
        models_data = _get_mock_free_models()
        
        # В будущем здесь будет реальный запрос:
        # models_data = await _fetch_openrouter_free_models()
        
        updated_count = 0
        created_count = 0
        
        for model_data in models_data:
            try:
                # Проверяем существующую модель
                existing = db.query(FreeModel).filter(
                    FreeModel.model_id == model_data["id"]
                ).first()
                
                if existing:
                    # Обновляем существующую модель
                    for key, value in model_data.items():
                        if key == "id":
                            continue
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                    existing.last_checked = datetime.utcnow()
                    updated_count += 1
                    logger.debug(f"Updated model: {model_data['id']}")
                    
                else:
                    # Создаем новую модель
                    new_model = FreeModel(
                        model_id=model_data["id"],
                        name=model_data["name"],
                        type=model_data["type"],
                        price=model_data["price"],
                        status=model_data["status"],
                        context_length=model_data.get("context_length"),
                        description=model_data.get("description"),
                        capabilities=model_data.get("capabilities", {}),
                        metadata=model_data.get("metadata", {}),
                        last_checked=datetime.utcnow()
                    )
                    db.add(new_model)
                    created_count += 1
                    logger.debug(f"Created new model: {model_data['id']}")
                    
            except Exception as e:
                logger.error(f"Error processing model {model_data.get('id', 'unknown')}: {str(e)}")
                continue
        
        # Сохраняем все изменения
        db.commit()
        
        result = {
            "status": "success",
            "total_models": len(models_data),
            "updated": updated_count,
            "created": created_count,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        logger.info("Free models update completed", **result)
        return result
        
    except Exception as exc:
        db.rollback()
        logger.error("Free models update failed", error=str(exc))
        
        # Retry with exponential backoff
        raise self.retry(
            exc=exc, 
            countdown=60 * (2 ** self.request.retries),
            max_retries=3
        )
        
    finally:
        db.close()


def _get_mock_free_models() -> List[Dict[str, Any]]:
    """
    Заглушка с тестовыми данными моделей
    TODO: Заменить на реальный API запрос к OpenRouter
    """
    return [
        {
            "id": "qwen/qwen-2-7b-instruct:free",
            "name": "Qwen 2 7B Instruct",
            "type": "text",
            "price": 0.0,
            "status": "active",
            "context_length": 32768,
            "description": "Qwen2-7B-Instruct is the instruction-tuned version of Qwen2-7B",
            "capabilities": {"chat": True, "completion": True},
            "metadata": {"provider": "alibaba"}
        },
        {
            "id": "mistralai/mistral-7b-instruct:free",
            "name": "Mistral 7B Instruct", 
            "type": "text",
            "price": 0.0,
            "status": "active",
            "context_length": 32768,
            "description": "Mistral 7B Instruct is a instruction-tuned version of Mistral 7B",
            "capabilities": {"chat": True, "completion": True},
            "metadata": {"provider": "mistralai"}
        },
        {
            "id": "google/gemma-7b-it:free",
            "name": "Gemma 7B IT",
            "type": "text",
            "price": 0.0,
            "status": "active", 
            "context_length": 8192,
            "description": "Gemma 7B Instruction Tuned by Google",
            "capabilities": {"chat": True, "completion": True},
            "metadata": {"provider": "google"}
        },
        {
            "id": "deepseek/deepseek-r1:free",
            "name": "DeepSeek R1",
            "type": "text",
            "price": 0.0,
            "status": "active",
            "context_length": 65536,
            "description": "DeepSeek R1 reasoning model",
            "capabilities": {"chat": True, "reasoning": True},
            "metadata": {"provider": "deepseek"}
        }
    ]


async def _fetch_openrouter_free_models() -> List[Dict[str, Any]]:
    """
    Реальный запрос к OpenRouter API для получения бесплатных моделей
    TODO: Реализовать когда будет доступен API ключ
    """
    if not settings.OPENROUTER_API_KEY:
        logger.warning("OpenRouter API key not configured, using mock data")
        return _get_mock_free_models()
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.OPENROUTER_BASE_URL}/models",
                headers={
                    "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                    "Content-Type": "application/json"
                },
                timeout=30.0
            )
            response.raise_for_status()
            
            data = response.json()
            models = data.get("data", [])
            
            # Фильтруем только бесплатные модели
            free_models = []
            for model in models:
                pricing = model.get("pricing", {})
                if pricing.get("prompt", 0) == 0 and pricing.get("completion", 0) == 0:
                    free_models.append({
                        "id": model["id"],
                        "name": model["name"],
                        "type": "text",
                        "price": 0.0,
                        "status": "active",
                        "context_length": model.get("context_length"),
                        "description": model.get("description"),
                        "capabilities": {
                            "chat": model.get("supports_chat", False),
                            "completion": model.get("supports_completion", False),
                        },
                        "metadata": {
                            "provider": model.get("provider", "unknown"),
                            "architecture": model.get("architecture"),
                        }
                    })
            
            logger.info(f"Retrieved {len(free_models)} free models from OpenRouter")
            return free_models
            
    except Exception as e:
        logger.error(f"Failed to fetch models from OpenRouter: {str(e)}")
        # Fallback to mock data
        return _get_mock_free_models()


@celery_app.task
def cleanup_old_models():
    """
    Очистка устаревших моделей
    Помечает как inactive модели, которые не обновлялись более 7 дней
    """
    db: Session = SessionLocal()
    
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=7)
        
        # Помечаем устаревшие модели как неактивные
        updated = db.query(FreeModel).filter(
            FreeModel.last_checked < cutoff_date,
            FreeModel.status == "active"
        ).update({"status": "inactive"})
        
        db.commit()
        
        logger.info(f"Marked {updated} models as inactive due to staleness")
        return {"status": "success", "marked_inactive": updated}
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to cleanup old models: {str(e)}")
        raise
    finally:
        db.close()