import asyncio
from typing import List

from fastapi import APIRouter, HTTPException, Request, Depends
from slowapi import Limiter
from slowapi.util import get_remote_address
from starlette import status

from src.contact.ai_service import AIService
from src.contact.repository import ContactRepository, EmailService
from src.contact.schemas import CreateContact, ReadContact
from src.logger_config import logger_main

limiter = Limiter(key_func=get_remote_address)

router = APIRouter(
    prefix="/api",
    tags=["api"],
)

@router.get("/contacts", status_code=status.HTTP_200_OK, summary="Получение всех обращений", response_model=List[ReadContact])
@limiter.limit("10/minute")
async def get_contacts(request: Request, page: int = 1, limit: int = 10):
    try:
        contacts = await ContactRepository.get_contacts(page, limit)
        if not contacts:
            logger_main.warning("Обращения не надены")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Обращений не найдено")

        logger_main.info("Получены все обращения")
        return contacts

    except HTTPException as http_exception:
        raise http_exception

    except Exception as e:
        logger_main.error(f"Неизвестная ошибка: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Внутренняя ошибка: {str(e)}")


@router.post("/contact", summary="Отправка формы", status_code=status.HTTP_201_CREATED)
@limiter.limit("2/minute")
async def post_contact(request: Request, contact_schema: CreateContact = Depends()):
    try:
        logger_main.info(f"Новый запрос от {contact_schema.email}")
        created = await ContactRepository.create_contact(
            contact_schema.model_dump()
        )

        asyncio.create_task(
            AIService.process_with_ai(created, contact_schema.name, contact_schema.comment)
        )

        asyncio.create_task(
            EmailService.send_contact_email(contact_schema.name, contact_schema.email, str(contact_schema.phone), contact_schema.comment)
        )

        logger_main.info(f"Запрос сохранен, id запроса {created}")
        return {"status": "success", "id": created}

    except Exception as e:
        logger_main.error(f"Неизвестная ошибка: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Внутренняя ошибка: {str(e)}")
