# 🦆 Duck Quest - Полная инструкция по развёртыванию

## ⚡ Быстрый старт

### 1. Подготовка окружения

```bash
# Клонируем репозиторий (или создаём директорию)
mkdir duck-quest && cd duck-quest

# Создаём виртуальное окружение
python -m venv venv

# Активируем (Linux/Mac)
source venv/bin/activate

# Активируем (Windows)
venv\Scripts\activate

# Устанавливаем зависимости
pip install -r requirements.txt
```

### 2. Создание файла .env

Создай файл `.env` в корне проекта:

```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=твой_токен_от_botfather

# DeepSeek API
DEEPSEEK_API_KEY=твой_ключ_deepseek

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/duck_bot

# Flask
FLASK_SECRET_KEY=super-secret-key-for-production
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# ZenLog
ZENLOG_DOMAIN=zenlog.ru
ZENLOG_HACK_PASSWORD=root_pwd
```

### 3. База данных PostgreSQL

```bash
# Установка PostgreSQL (если нет)
# Linux: sudo apt-get install postgresql postgresql-contrib
# Mac: brew install postgresql
# Windows: скачай с https://www.postgresql.org/download/windows/

# Запуск PostgreSQL
psql -U postgres

# Создание БД
CREATE DATABASE duck_bot;
CREATE USER duck_user WITH PASSWORD 'strong_password';
ALTER ROLE duck_user SET client_encoding TO 'utf8';
ALTER ROLE duck_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE duck_user SET default_transaction_deferrable TO on;
ALTER ROLE duck_user SET default_transaction_read_committed TO on;
ALTER ROLE duck_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE duck_bot TO duck_user;
\q

# Обновляем DATABASE_URL в .env:
# DATABASE_URL=postgresql://duck_user:strong_password@localhost:5432/duck_bot
```

### 4. Структура файлов

```
duck-quest/
├── .env                    # Переменные окружения (НЕ коммитить!)
├── .gitignore             # Исключить: .env, *.pyc, venv/, logs/
├── requirements.txt
├── config.py
├── database.py
├── ai_engine.py
├── quest_logic.py
├── bot.py
├── web_server.py
├── templates/
│   ├── dashboard.html
│   └── hacked.html
├── static/
│   └── (пусто, но может содержать CSS/JS)
└── logs/
    └── bot.log (создаётся автоматически)
```

### 5. Запуск системы

**Вариант 1: Два отдельных терминала**

Терминал 1 (Telegram бот):
```bash
python bot.py
```

Терминал 2 (Flask веб-сервер):
```bash
python web_server.py
```

**Вариант 2: Используя screen или tmux**

```bash
# screen
screen -S duck-bot
python bot.py
# Ctrl+A, потом D для выхода

screen -S duck-web
python web_server.py
# Ctrl+A, потом D для выхода

# Вернуться: screen -r duck-bot
```

**Вариант 3: Docker (рекомендуется для production)**

Создай `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "bot.py"]
```

```bash
docker build -t duck-quest .
docker run -e TELEGRAM_BOT_TOKEN=xxx -e DEEPSEEK_API_KEY=xxx duck-quest
```

---

## 🎮 Использование

### Для студентов (в Telegram):

1. Найти бота: `@YourDuckBot` (установи токен в config)
2. `/start` - начать квест
3. Следовать инструкциям утки
4. Собирать 7 ключевых слов
5. Вводить пароли в правильные моменты

### Для преподавателя (веб-панель):

1. Открыть: `http://localhost:5000/`
2. Вкладка **"Прогресс студентов"** - видеть, кто сколько ключей собрал
3. Вкладка **"Первооткрыватели"** - кто первый открыл каждый ключ
4. Вкладка **"Статистика"** - общие метрики
5. **Real-time обновления** - всё обновляется автоматически каждые 2 секунды

---

## 🔐 Пароли для квеста

Измени в `config.py`:

```python
QUEST_PASSWORDS = {
    5: ["secret{CRACK_CRACK}", "secret{твой_пароль}"],  # Slides
    6: ["secret{SID131}", "secret{твой_пароль}"],       # GitHub
    7: ["secret{root_pwd}", "secret{твой_пароль}"]      # ZenLog
}
```

---

## 🌐 Интеграция с zenlog.ru

Чтобы финальный взлом работал, добавь на свой сайт:

```html
<!-- На главной странице zenlog.ru -->
<script>
    async function submitHackPassword() {
        const password = prompt("Введи пароль взлома:");
        if (!password) return;
        
        const response = await fetch('http://localhost:5000/api/hack-verify', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password: password })
        });
        
        const data = await response.json();
        if (data.status === 'success') {
            // Сайт краснеет и показывает утку
            document.body.style.background = '#cc0000';
            document.body.innerHTML = `
                <h1 style="color: yellow; text-align: center;">
                    🦆 ВЗЛОМАНО УТКОЙ! 🦆
                </h1>
            `;
        } else {
            alert('Неправильный пароль');
        }
    }
</script>

<button onclick="submitHackPassword()">🔓 Hack</button>
```

---

## 📊 Структура БД

### users
```sql
id | telegram_id | username | first_name | created_at
```

### messages
```sql
id | user_id | role | content | timestamp
```

### keys_progress
```sql
id | user_id | key_number | key_word | obtained_at | is_first_unlock
```

### global_stats
```sql
id | key_number | first_user_id | first_user_name | opened_at
```

---

## 🛠️ Логирование и отладка

Логи сохраняются в `logs/bot.log`:

```bash
tail -f logs/bot.log
```

Уровни логирования:
- INFO ✅ - обычные операции
- WARNING ⚠️ - потенциальные проблемы
- ERROR ❌ - критические ошибки

---

## 🚀 Production развёртывание

### На VPS (Ubuntu 20.04):

```bash
# 1. SSH на сервер
ssh root@your_vps_ip

# 2. Обновляем систему
apt update && apt upgrade -y

# 3. Устанавливаем зависимости
apt install -y python3-pip python3-venv postgresql postgresql-contrib nginx

# 4. Клонируем проект
cd /var/www
git clone https://github.com/zenlog/duck-quest.git
cd duck-quest

# 5. Создаём virtualenv и устанавливаем пакеты
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 6. Настраиваем .env
nano .env  # Добавляем все переменные

# 7. Инициализируем БД
python database.py

# 8. Создаём systemd service для бота
sudo nano /etc/systemd/system/duck-bot.service
```

Содержание `duck-bot.service`:
```ini
[Unit]
Description=Duck Quest Bot
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/duck-quest
Environment="PATH=/var/www/duck-quest/venv/bin"
ExecStart=/var/www/duck-quest/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# 9. Включаем и запускаем
sudo systemctl daemon-reload
sudo systemctl enable duck-bot
sudo systemctl start duck-bot
sudo systemctl status duck-bot

# 10. Похожий service для Flask веб-сервера
# ... (создай duck-web.service аналогично)
```

### Настройка Nginx как reverse proxy:

```nginx
server {
    listen 80;
    server_name your_domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /socket.io {
        proxy_pass http://localhost:5000/socket.io;
        proxy_http_version 1.1;
        proxy_buffering off;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "Upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🐛 Решение проблем

### Проблема: "ModuleNotFoundError: No module named 'telegram'"

```bash
pip install --upgrade python-telegram-bot
```

### Проблема: "Could not connect to database"

Проверь:
1. PostgreSQL запущена: `sudo systemctl status postgresql`
2. Правильный DATABASE_URL в .env
3. Пользователь БД имеет доступ: `psql -U duck_user -d duck_bot`

### Проблема: DeepSeek API не отвечает

1. Проверь DEEPSEEK_API_KEY в .env
2. Убедись, что у ключа достаточно кредитов
3. Проверь интернет соединение

### Проблема: WebSocket не подключается

1. Проверь, что Flask запущен на порту 5000
2. Отключи брандмауэр или открой порт:
   ```bash
   sudo ufw allow 5000/tcp
   ```

---

## 📞 Контакты

- **Вопросы по боту**: telegram @zenlog
- **GitHub**: https://github.com/zenlog/duck-quest
- **Issues**: https://github.com/zenlog/duck-quest/issues

---

**Готово к лекции! 🦆🎉**