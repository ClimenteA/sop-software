import uvicorn

from app.config import settings
from app.main import app  # noqa: F401  (uvicorn main:app)

if __name__ == "__main__":
    uvicorn.run(
        app="main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        proxy_headers=True,
        forwarded_allow_ips="*",
        workers=1 if settings.DEBUG else settings.WORKERS,
    )
