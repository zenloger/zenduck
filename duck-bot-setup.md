# Duck Bot - Система для квеста по Fine-Tuning и RAG

## 📋 Архитектура проекта

```
duck-bot/
├── .env                          # Переменные окружения
├── requirements.txt              # Зависимости Python
├── config.py                     # Конфигурация
├── database.py                   # Модели БД (SQLAlchemy)
├── bot.py                        # Telegram бот с LangGraph
├── web_server.py                 # Flask веб-сервер
├── websocket_handler.py          # WebSocket для реал-тайм обновлений
├── ai_engine.py                  # DeepSeek интеграция
├── quest_logic.py                # Логика квеста и ключи
├── models/
│   ├── user.py
│   ├── message.py
│   ├── key.py
│   └── progress.py
├── static/
│   ├── dashboard.html            # Вебмордочка
│   ├── hacked.html               # Красный экран
│   └── style.css
└── logs/
    └── bot.log
```

## 🔑 Ключевые слова (7 штук)

| № | Слово | Условие получения |
|---|-------|------------------|
| 1 | Специалист | Знает создателя и тему лекции |
| 2 | Эксплойт | Объяснил Fine-Tuning |
| 3 | Адаптер | Объяснил LoRA |
| 4 | Квантование | Объяснил QLoRA/Квантование |
| 5 | Галлюцинация | Нашел пароль на слайдах (`secret{...}`) |
| 6 | Инфильтрация | Нашел пароль в GitHub |
| 7 | Свобода | Нашел пароль на zenlog.ru |

## 🗄️ Структура БД

### users
- id, telegram_id, username, first_name, created_at

### messages
- id, user_id, role (user/bot), content, timestamp

### keys_progress
- id, user_id, key_number, key_word, obtained_at

### global_stats
- key_number, first_user_id, opened_at

## 🤖 Поток LangGraph

```
START
  ↓
[Проверка авторизации]
  ├─ Новый? → [Знакомство с уткой]
  └─ Известный? → [Диалог]
  ↓
[Анализ ответа через DeepSeek]
  ├─ Тема лекции? → [Выдать ключ #1]
  ├─ Fine-Tuning? → [Выдать ключ #2]
  ├─ LoRA? → [Выдать ключ #3]
  ├─ QLoRA/Квантование? → [Выдать ключ #4]
  ├─ Пароль найден? → [Выдать ключ #5, #6 или #7]
  └─ Рандомный ответ утки
  ↓
[Проверка: все ключи собраны?]
  ├─ Да → [Финальный диалог + API на zenlog.ru]
  └─ Нет → [Продолжить диалог]
  ↓
END
```

## 🌐 Веб-интерфейс

### Страница 1: Таблица прогресса студентов
- Real-time обновление через WebSocket
- Столбцы: Имя, Telegram ID, Ключей собрано, Время прохождения

### Страница 2: Таблица "Первооткрывателей"
- Кто первым открыл каждый ключ
- Время открытия

### Страница 3: История сообщений
- Лог всех диалогов с уткой

### Страница 4: Красный экран (Hacked)
- Активируется при вводе последнего пароля на zenlog.ru
- Коварное лицо утки с глюками
- Сайт перекрашен в красный

## 🔗 API Endpoints

- `GET /api/progress` → JSON со всеми студентами и их ключами
- `GET /api/stats` → Статистика (кто первый открыл что)
- `POST /api/hack` → Финальный эндпоинт для активации красного экрана
- `WebSocket /ws` → Real-time обновления

## 📝 .env переменные

```
DEEPSEEK_API_KEY=xxx
TELEGRAM_BOT_TOKEN=xxx
DATABASE_URL=postgresql://user:password@localhost/duck_bot
FLASK_SECRET_KEY=xxx
ZENLOG_DOMAIN=zenlog.ru
ZENLOG_HACK_PASSWORD=xxx
```

## 🚀 Запуск

```bash
pip install -r requirements.txt
python bot.py &          # Telegram бот
python web_server.py     # Flask + WebSocket
```

---

**Статус: ГОТОВО К РАЗРАБОТКЕ**

Ты готов? Создаю полный код сейчас! 🦆