import json
import re

import requests
from src.config import settings
from src.contact.repository import ContactRepository
from src.logger_config import logger_ai


class AIService:
    OPENROUTER_API_KEY = settings.OPENROUTER_API_KEY

    @classmethod
    def generate_ai_response(cls, name: str, comment: str):
        prompt = f"""
    Ты — AI-ассистент. Проанализируй сообщение от пользователя {name}:

    "{comment}"

    Верни ТОЛЬКО JSON в этом формате, без лишнего текста:
    {{
        "priority": число от 1 до 5,
        "summary": "краткий пересказ в 1 предложении (до 15 слов)",
        "topic": "одно слово: работа, сотрудничество, вопрос, жалоба, предложение, другое"
    }}

    Правила для priority:
    - 5: слова "срочно", "горит", "завтра", "сегодня", "быстро"
    - 4: слова "важно", "проблема", "не работает"
    - 3: обычный запрос
    - 2: вопрос общего характера
    - 1: благодарность, обратная связь

    Правила для topic:
    - работа: проект, задача, вакансия, резюме
    - сотрудничество: партнёр, вместе, командa
    - вопрос: как, почему, что, где, когда
    - жалоба: проблема, ошибка, не работает, плохо
    - предложение: идея, улучшить, можно
    
    Важно: если в сообщении есть слова "спасибо", "благодарю", "отлично", "супер" — ставь priority=1.
    Если сообщение короткое и вежливое — ставь priority=2.
    Если сообщение содержит жалобу или проблему — ставь priority=4 или 5.
    
    Верни ТОЛЬКО JSON.
    """

        try:
            response = requests.post(
                url="https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {cls.OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "meta-llama/llama-3.1-8b-instruct",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3,
                    "max_tokens": 200,
                },
                timeout=30
            )

            result = response.json()

            if response.status_code != 200:
                logger_ai.error(f"Статус ошибки: {response.status_code}")
                return None

            content = result['choices'][0]['message']['content']

            # Парсим JSON
            json_match = re.search(r'\{.*}', content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return {
                    "priority": data.get("priority", 3),
                    "summary": data.get("summary", "Новое обращение"),
                    "topic": data.get("topic", "другое"),
                    "success": True
                }

        except Exception as e:
            logger_ai.error(f"Неизвестная ошибка от AI: {str(e)}")
            return str(e)

    @classmethod
    async def process_with_ai(cls, contact_id: int, name: str, comment: str):
        result = cls.generate_ai_response(name, comment)

        if not result:
            logger_ai.warning(f"AI не вернул результат для {contact_id}")
            return

        await ContactRepository.update_ai_data(
            contact_id=contact_id,
            priority=result["priority"],
            summary=result["summary"],
            topic=result["topic"],
        )
        logger_ai.info(f"Информаця обработана для обращения id:{contact_id}, запрос {comment[:50]}")