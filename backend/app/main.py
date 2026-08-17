import logging

import sentry_sdk
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pythonjsonlogger.json import JsonFormatter

from app.infrastructure.config import get_settings
from app.intelligence.presentation.api.routes import router as intelligence_router
from app.presentation.api.routes import router

settings = get_settings()
handler = logging.StreamHandler(); handler.setFormatter(JsonFormatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
logging.basicConfig(level=logging.INFO, handlers=[handler])
if settings.sentry_dsn: sentry_sdk.init(dsn=settings.sentry_dsn, traces_sample_rate=0.1)
app = FastAPI(title="INSIDER//WATCH API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[item.strip() for item in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["GET", "POST"], allow_headers=["*"])
app.include_router(router)
app.include_router(intelligence_router)
