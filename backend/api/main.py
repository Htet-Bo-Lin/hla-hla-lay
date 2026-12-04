"""
Main ASGI Entrypoint for Hla Hla Lay (လှလှလေး) Backend
"""
import sys
from pathlib import Path

# Ensure backend/api is in Python path for absolute imports
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fail safely at startup if production configuration is missing/invalid
    settings.validate_production_config()
    if settings.is_production:
        from app.db.session import get_engine
        get_engine()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "Myanmar Multi-Artist Makeup Marketplace & Business Management Platform Backend API. "
        "Default Timezone: Asia/Yangon | Default Currency: MMK | Primary Language: Burmese (မြန်မာစာ)"
    ),
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
    redoc_url=f"{settings.API_V1_PREFIX}/redoc",
    lifespan=lifespan,
)

# Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Versioned API Router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/", include_in_schema=False)
def root_redirect():
    """Redirect root queries to Swagger API documentation."""
    return RedirectResponse(url=f"{settings.API_V1_PREFIX}/docs")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
