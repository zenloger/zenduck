# Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копируем requirements.txt
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь проект
COPY . .

# Создаём директорию для логов
RUN mkdir -p /app/logs

# Создаём пользователя (безопасность)
RUN useradd -m -u 1000 duckuser && \
    chown -R duckuser:duckuser /app

USER duckuser

# Запускаем через run_all.py
CMD ["python", "run_all.py"]
