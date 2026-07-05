from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.core.config import settings
from backend.app.core.logger import logger
from backend.app.api import health, authentication, student, attendance
from backend.app.database.database import is_supabase_available, engine, Base


def create_tables():
    if not is_supabase_available():
        Base.metadata.create_all(bind=engine)
        logger.info("Local database tables created / verified.")
    else:
        logger.info("Using Supabase as database backend.")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="AI-based Attendance System using Face and Voice Recognition",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "An internal server error occurred.",
                "data": None,
                "errors": str(exc) if settings.DEBUG else None,
            },
        )

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        logger.info(f"{request.method} {request.url.path}")
        response = await call_next(request)
        return response

    app.include_router(health.router)
    app.include_router(authentication.router)
    app.include_router(student.router)
    app.include_router(attendance.router)

    return app


app = create_app()


@app.on_event("startup")
def startup():
    create_tables()
    logger.info(f"{settings.APP_NAME} v{settings.APP_VERSION} started.")
