# Базовый образ Python
FROM python:3.12-slim

# Отключаем буферизацию логов и создание .pyc файлов
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем requirements и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем ядро и веб-папку
COPY core/ ./core/
COPY web/ ./web/

# Открываем порт
EXPOSE 5000

# Запускаем через gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "web.app:app"]