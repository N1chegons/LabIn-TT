from fastapi import FastAPI, Request
from slowapi import _rate_limit_exceeded_handler as rle
from slowapi.errors import RateLimitExceeded
from starlette import status
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from src.contact.router import router, limiter
from src.logger_config import logger_main

app = FastAPI(
    title="Contact API",
    description="Test task",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rle)

@app.get("/health", summary="Проверка сервера", status_code=status.HTTP_200_OK, tags=["main"])
async def health_check():
    try:
        logger_main.info("Приложение работает штатно")
        return {"status": "ok"}

    except Exception as e:
        logger_main.error(f"Неизвестная ошибка: {str(e)}")
        raise

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger_main.error(f"Ошибка: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Внутренняя ошибка сервера"}
    )

app.include_router(router)