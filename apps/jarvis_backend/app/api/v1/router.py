from fastapi import APIRouter
from app.api.v1.endpoints import webhooks

api_router = APIRouter()

# Vincula el endpoint de webhooks bajo el prefijo correspondiente
api_router.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])