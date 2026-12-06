from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import settings
from app.db import engine, init_db
from app.logging import setup_logging
from app.routers import routers


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    await init_db()
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title="SOP software",
        description="Write, monitor and improve Standard Operating Procedures",
        lifespan=lifespan,
    )

    for router in routers:
        app.include_router(router)

    app.mount("/public", StaticFiles(directory="public"), name="public")

    origins = settings.allowed_origins
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials="*" not in origins,
        allow_methods=["GET", "POST", "PUT", "OPTIONS", "DELETE"],
        allow_headers=["*"],
    )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        if "text/html" in request.headers.get("accept", ""):
            if exc.status_code == 401:
                return RedirectResponse("/sop/login", status_code=302)
            if exc.status_code == 403:
                return RedirectResponse("/sop/my-account", status_code=302)
            return RedirectResponse("/", status_code=302)

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "content": exc.detail,
                "status": "failed",
                "status_code": exc.status_code,
                "extra": None,
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        return JSONResponse(
            status_code=422,
            content={
                "content": "Please check the submitted fields and try again",
                "status": "failed",
                "status_code": 422,
                "extra": exc.errors(),
            },
        )

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["strict-transport-security"] = (
            "max-age=63072000; includeSubdomains; preload"
        )
        response.headers["x-frame-options"] = "SAMEORIGIN"
        response.headers["x-content-type-options"] = "nosniff"
        response.headers["x-xss-protection"] = "0"
        response.headers["referrer-policy"] = (
            "no-referrer, strict-origin-when-cross-origin"
        )
        return response

    @app.get("/")
    async def it_works(request: Request):
        # Browsers land here first: send them to the SOP library.
        if "text/html" in request.headers.get("accept", ""):
            return RedirectResponse("/sop/sops", status_code=302)
        # API clients keep the plain-text response.
        return "It works!"

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app


app = create_app()
