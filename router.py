from fastapi import APIRouter

from app.api.v1 import health

# Create main API router
api_router = APIRouter()

# Include health check routes
api_router.include_router(health.router, tags=["health"])

# TODO: Add other routers as they are implemented
# api_router.include_router(llm.router, prefix="/llm", tags=["llm"])
# api_router.include_router(plan.router, prefix="/plan", tags=["plan"])
# api_router.include_router(posts.router, prefix="/posts", tags=["posts"])
# api_router.include_router(adhoc.router, prefix="/adhoc", tags=["adhoc"])
# api_router.include_router(slots.router, prefix="/slots", tags=["slots"])
# api_router.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
# api_router.include_router(telegram.router, prefix="/telegram", tags=["telegram"])
# api_router.include_router(asr.router, prefix="/asr", tags=["asr"])