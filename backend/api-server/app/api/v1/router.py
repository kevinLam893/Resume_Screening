from fastapi import APIRouter

from app.api.v1 import admin, auth, chat, ingest, resumes
from app.core.response import ok

api_router = APIRouter()


@api_router.get("/health")
def health():
    return ok({"status": "up"})


api_router.include_router(auth.router)
api_router.include_router(resumes.router)
api_router.include_router(ingest.router)
api_router.include_router(chat.router)
api_router.include_router(admin.router)
