from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.models.base_model import BaseModel


class FreeModel(BaseModel):
    """
    Модель для хранения информации о бесплатных LLM моделях
    Обновляется автоматически через Celery task
    """
    __tablename__ = "free_models"
    
    # Уникальный идентификатор модели (из OpenRouter)
    model_id = Column(String(255), unique=True, index=True, nullable=False)
    
    # Человекочитаемое название
    name = Column(String(255), nullable=False)
    
    # Тип модели: 'text', 'image', 'audio', etc.
    type = Column(String(50), nullable=False, default='text')
    
    # Цена за использование (должна быть 0 для бесплатных)
    price = Column(Float, default=0.0, nullable=False)
    
    # Статус модели: 'active', 'inactive', 'deprecated'
    status = Column(String(50), default="active", nullable=False)
    
    # Максимальная длина контекста
    context_length = Column(Integer, nullable=True)
    
    # Дополнительные метаданные модели
    metadata = Column(JSON, default=dict)
    
    # Когда последний раз проверялась доступность
    last_checked = Column(DateTime, nullable=True)
    
    # Описание модели
    description = Column(Text, nullable=True)
    
    # Поддерживаемые возможности
    capabilities = Column(JSON, default=dict)  # {"chat": true, "completion": true, etc.}
    
    def __repr__(self):
        return f"<FreeModel(id={self.id}, model_id='{self.model_id}', name='{self.name}', status='{self.status}')>"
    
    def to_dict(self):
        """Конвертация в словарь для API ответов"""
        return {
            "id": self.model_id,
            "name": self.name, 
            "type": self.type,
            "price": self.price,
            "status": self.status,
            "context_length": self.context_length,
            "description": self.description,
            "capabilities": self.capabilities or {},
            "metadata": self.metadata or {},
            "last_checked": self.last_checked.isoformat() if self.last_checked else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }