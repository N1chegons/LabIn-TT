import resend
from sqlalchemy import insert, select, update

from src.config import settings
from src.contact.models import Contact
from src.database import async_session
from src.logger_config import logger_main


class ContactRepository:
    @classmethod
    async def get_contacts(cls, page: int = 1, limit: int = 10):
        async with async_session() as session:
            offset = (page - 1) * limit

            query = select(Contact).offset(offset).limit(limit)
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def create_contact(cls, values: dict):
        async with async_session() as session:
            stmt = insert(Contact).values(**values).returning(Contact.id)
            result = await session.execute(stmt)
            await session.commit()
            return result.scalar_one()

    @classmethod
    async def update_ai_data(
            cls,
            contact_id: int,
            priority: int,
            summary: str,
            topic: str
    ):
        async with async_session() as session:
            stmt = (
                update(Contact)
                .where(Contact.id == contact_id)
                .values(
                    priority=priority,
                    summary=summary,
                    topic=topic
                )
            )
            await session.execute(stmt)
            await session.commit()

class EmailService:
    resend.api_key = settings.RESEND_API_KEY

    @classmethod
    async def send_contact_email(cls, name: str, email: str, phone: str, comment: str):
        admin_body = f"""
           <h3>Новое сообщение с сайта</h3>
           <p><b>Имя:</b> {name}</p>
           <p><b>Email:</b> {email}</p>
           <p><b>Телефон:</b> {phone}</p>
           <p><b>Сообщение:</b></p>
           <p>{comment}</p>
           """

        admin_email = resend.Emails.send({
            "from": "contact_project@nichegons.online",
            "to": [settings.ADMIN_EMAIL],
            "subject": f"Новое сообщение от {name}",
            "html": admin_body,
        })
        logger_main.info(f"Письмо разработчику отправлено")

        user_body = f"""
           <h2>Здравствуйте, {name}!</h2>
           <p>Спасибо за ваше сообщение. Я свяжусь с вами в ближайшее время.</p>
           <hr>
           <p><b>Ваше сообщение:</b></p>
           <p>{comment}</p>
           <hr>
           """

        user_email = resend.Emails.send({
            "from": "contact_project@nichegons.online",
            "to": [email],
            "subject": "Ваше сообщение получено",
            "html": user_body,
        })
        logger_main.info(f"Письмо пользователю отправлено")

        return {
            "admin": admin_email,
            "user": user_email
        }