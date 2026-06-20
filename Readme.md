# Backend для лендинга разработчика с AI-интеграцией

## Описание
Backend-сервис для лендинга разработчика с формой обратной связи.  
Включает REST API, AI-анализ обращений, rate limiting, отправку email и логирование.

## 1. Как запустить проект

### Клонируйте репозиторий
```bash
git clone https://github.com/N1chegons/LabIn-TT.git
cd LabIn-TT
```

### Настройка переменных окружения
 - В файле .env замените значение переменных на ваши данные.
Структура .env:
```
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASS=postgres
DB_NAME=postgres

# Использую resend, не меняйте токен иначе отправка email будет не работать
RESEND_API_KEY=re_FPcLdB1h_BupagwoP5u55nWLJ5FM5w4ec 
# Ваш OpenRouter ключ
OPENROUTER_API_KEY=sk-your-openroute-api-key 

# Почта владельца сайта для отправки писем
ADMIN_EMAIL=your_email@gmail.com
```

<details>
    <summary>Как получить OPENROUTER_API_KEY</summary>    

   - Перейдите на сайт https://openrouter.ai/
   - Нажмите на кнопку <Get Api Key>
   - Далее нажмите на <+ New Key>
   - Заполните поле name, и нажмите на кнопку < create >
   - Скопируйте получившиеся ключ, он начинается с sk-or-v1...
   - Присвойте готовый ключ переменной  OPENROUTER_API_KEY

</details>

### Запуск приложеия
- Запустите приложение с помощью докер
```bash
docker compose up --build
```
- Или локально 
```bash
poetry install --no-root
uvicorn src.main:app --reload 
```

### Просмотр работы приложения. Документация
После запуска откройте приложения по адресу
- С docker:
```
http://localhost:5050/docs
```
- Локальный запуск:
```
http://127.0.0.1:8000 
```

## 2. Стэк технологий
### Backend
- **Python 3.11+** — основной язык
- **FastAPI 0.137+** — веб-фреймворк
- **SQLAlchemy 2.0+** — ORM
- **PostgreSQL** — база данных
- **asyncpg** — асинхронный драйвер
- **Alembic** — миграции

### Инфраструктура
- **SlowAPI** — rate limiting (защита от спама)
- **Resend** — отправка email
- **Requests** — HTTP-клиент для AI API
- **phonenumbers** — валидация телефонов
- **pydantic-extra-types** — дополнительные типы (EmailStr, PhoneNumber)

### AI-интеграция
- **OpenRouter API** — доступ к LLM
- **Meta Llama 3.1 8B** — модель для анализа текста
- **Кастомный промпт** — определение priority, topic, summary

## 3. Архитектура
```
LabIN-TT/
├── logs/               # Логи приложения
│   ├── ai.log
│   └── app.log
├── migrations/         # Миграции
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── src/
│   ├── contact/
│   │   ├── ai_service.py      # SQLAlchemy-модель Contact
│   │   ├── models.py          # Pydantic-схемы для валидации
│   │   ├── repository.py      # Работа с БД и Email
│   │   ├── router.py          # AI-интеграция
│   │   └── schemas.py         # Эндпоинты
│   ├── config.py              # Настройки из .env
│   ├── database.py            # Логирование
│   ├── logger_config.py       # Подключение к БД
│   └── main.py                # Точка входа
├── .env
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── poetry.lock
├── pyproject.toml
└── Readme.md
```


### Паттерны проектирования

| Паттерн | Где используется | Зачем |
|---------|------------------|-------|
| **Repository** | `ContactRepository` | Инкапсулирует работу с БД, скрывает SQLAlchemy |
| **Service Layer** | `AIService`, `EmailService` | Бизнес-логика вынесена из роутеров |
| **Factory** | Pydantic-схемы | Создание/валидация объектов из JSON |
| **Singleton** | `logger_main`, `logger_ai` | Единственный экземпляр логгера на модуль |

### Объяснение выбора технологий

| Технология | Почему выбрана |
|------------|----------------|
| **FastAPI** | Асинхронность, высокая производительность, автоматическая документация (Swagger), встроенная валидация через Pydantic |
| **SQLAlchemy 2.0** | Самый мощный ORM для Python, поддержка async, удобные миграции через Alembic |
| **PostgreSQL** | Надёжная ACID-совместимая БД, поддержка JSON, полный SQL |
| **SlowAPI** | Готовая реализация rate limiting с хранением в Redis, не требует писать велосипед |
| **Resend** | Простой API для отправки email, бесплатный tier (100 писем/день) |
| **OpenRouter** | Единый доступ к разным LLM, бесплатные модели, не требует аккаунта OpenAI |
| **Pydantic** | Встроен в FastAPI, автоматическая валидация и сериализация |
| **phonenumbers** | Лучшая библиотека для валидации телефонов (от Google) |
| **RotatingFileHandler** | Стандартный Python-логгер с ротацией по размеру — просто и надёжно |

## 4. Реализация API

### Эндпоинты

| Метод | Путь | Описание | Rate limit |
|-------|------|----------|------------|
| POST | `/api/contact` | Отправка формы обратной связи | 2/мин |
| GET | `/api/contacts` | Получение всех обращений (пагинация) | 10/мин |
| GET | `/health` | Проверка статуса сервера | — |

### POST /api/contact
<details>
   <summary> Отправка формы обратной связи. AI автоматически анализирует комментарий (приоритет, тема, суммаризация). </summary>

- Запрос
```
curl -X POST http://localhost:8000/api/contact \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Иван Петров",
    "phone": "+79991234567",
    "email": "ivan@example.com",
    "comment": "Срочно нужен сайт для бизнеса"
  }'
```
- Ответ
```
{
  "status": "success",
  "id": 1
}
```
| Код | Описание | Пример ответа |
|-----|----------|---------------|
| 422 | Ошибка валидации | `{"detail": [{"loc": ["body","phone"], "msg": "value is not a valid phone number"}]}` |
| 429 | Слишком много запросов | `{"detail": "Rate limit exceeded: 2 per minute"}` |
| 500 | Внутренняя ошибка | `{"detail": "Внутренняя ошибка: ..."}` |
</details>

### GET /api/contacts
<details>
   <summary>Получение всех обращений</summary>

- Запрос
```
curl -X 'GET' \
  'http://localhost:5050/api/contacts?page=1&limit=1' \
  -H 'accept: application/json'
```
- Ответ
```
[
  {
    "id": 1,
    "name": "Николай",
    "phone": "tel:+7-917-480-14-03",
    "email": "nichegons@gmail.com",
    "comment": "Отличная работа",
    "priority": 5,
    "summary": "Выражение благодарности",
    "topic": "другое",
    "created_at": "06.19.2026 15:03"
  }
]
```
| Код | Описание | Пример ответа                                                                         |
|-----|----------|---------------------------------------------------------------------------------------|
| 429 | Слишком много запросов | `{"detail": "Rate limit exceeded: 10 per minute"}`                                    |
| 500 | Внутренняя ошибка | `{"detail": "Внутренняя ошибка: ..."}`                                                |
</details>

### GET /health
<details>
   <summary>Проверка работа способности сервера</summary>

- Запрос
```
curl -X 'GET' \
  'http://localhost:5050/health' \
  -H 'accept: application/json'
```
- Ответ
```
{
  "status": "ok"
}
```
| Код | Описание | Пример ответа                                                                         |
|-----|----------|---------------------------------------------------------------------------------------|
| 500 | Внутренняя ошибка | `{"detail": "Внутренняя ошибка: ..."}`                                                |
</details>


## 5. AI-интеграция

### AI-инструменты

| Инструмент | Модель | Для чего |
|------------|--------|----------|
| **OpenRouter API** | `meta-llama/llama-3.1-8b-instruct` | Анализ комментариев: определение приоритета, темы, суммаризация |
| **Кастомный промпт** | — | Структурированный запрос к AI для получения JSON-ответа |

### Что делает AI

При каждом обращении AI анализирует комментарий и возвращает:

| Поле | Описание | Пример |
|------|----------|--------|
| `priority` | Срочность обращения (1–5) | 4 |
| `summary` | Краткий пересказ (до 15 слов) | "Клиенту срочно нужен сайт для бизнеса" |
| `topic` | Категория обращения | "работа" |

### Используемый промпт

```python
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
```
- Пример ответа
```
{
    "priority": 4,
    "summary": "Клиенту срочно нужен сайт для бизнеса",
    "topic": "работа"
}
```

## 6. Что сделано с помощью AI

### Сгенерированные части кода

| Компонент | Что генерировалось |
|-----------|-------------------|
| **AI-сервис** | Базовая структура `ai_service.py` и промпт для анализа комментариев |

### Что пришлось исправлять вручную

| Проблема | Исправление |
|----------|-------------|
| **Обработка ошибок AI** | Добавил проверку `if not result` и значения по умолчанию при недоступности AI |

## 7. Хранение данных

### Хранение логов

Логи хранятся в файлах с ротацией в папке `logs/`:

| Файл | Что логирует |
|------|--------------|
| `logs/app.log` | Все запросы, ошибки, информационные сообщения приложения |
| `logs/ai.log` | Запросы к AI, ответы, ошибки AI-сервиса |

**Настройка:**
```python
def get_logger(name: str, filename: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    file_handler = logging.FileHandler(LOG_DIR / filename, encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger
```

### Rate limiting
Реализован через SlowAPI:

| Эндпоинт | Что Лимит | Хранилище      |
|------|--------------|----------------|
| POST | /api/contact | 2 запроса/мин  |
| GET | /api/contacts | 10 запросов/мин |

Пример
```python
@router.post("/contact", summary="Отправка формы", status_code=status.HTTP_201_CREATED)
@limiter.limit("2/minute")
async def post_contact(request: Request, contact_schema: CreateContact = Depends()):
```

### Статистика
#### Статистика хранится в PostgreSQL в таблице contacts.

Доступные метрики:

- Общее количество обращений
- По темам (topic)
- По приоритету (priority)
- За сегодня

Получение статистики — через эндпоинт **_GET /api/contacts_** с пагинацией.

