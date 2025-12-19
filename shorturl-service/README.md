# URL Shortener Service - FastAPI микросервис

Сервис для создания коротких ссылок с возможностью отслеживания статистики.

## Технологический стек

- **FastAPI** - веб-фреймворк
- **Python 3.11** - язык программирования
- **SQLite** - база данных
- **Docker** - контейнеризация
- **Uvicorn** - ASGI сервер

## Эндпоинты

- `POST /shorten` - Создание короткой ссылки
- `GET /{short_id}` - Перенаправление на полный URL (HTTP 307)
- `GET /stats/{short_id}` - Получение статистики по ссылке
- `GET /health` - Health check

## База данных

Таблица `urls`:
- `id` - INTEGER PRIMARY KEY AUTOINCREMENT
- `short_id` - TEXT UNIQUE NOT NULL
- `full_url` - TEXT NOT NULL
- `created_at` - TEXT NOT NULL
- `access_count` - INTEGER DEFAULT 0

## Быстрый старт

### Вариант 1: Docker Compose (рекомендуется)

```bash
# Запуск сервиса
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

### Вариант 2: Docker CLI

```bash
# Сборка образа
docker build -t shorturl-service:latest .

# Создание volume
docker volume create shorturl_data

# Запуск контейнера
docker run -d -p 8005:80 -v shorturl_data:/app/data --name shorturl-service shorturl-service:latest
```

### Вариант 3: Локальный запуск

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск сервиса
uvicorn main:app --reload --port 8005
```

## Доступ к сервису

После запуска сервис доступен по адресу:

- **API**: http://localhost:8005
- **Документация**: http://localhost:8005/docs
- **Альтернативная документация**: http://localhost:8005/redoc

## Примеры использования

### Создание короткой ссылки

```bash
curl -X POST "http://localhost:8005/shorten" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://github.com/fastapi/fastapi"}'
```

**Ответ:**
```json
{
  "short_id": "abc123",
  "full_url": "https://github.com/fastapi/fastapi",
  "short_url": "/abc123"
}
```

### Перенаправление по короткой ссылке

Откройте в браузере или используйте curl:

```bash
curl -L "http://localhost:8005/abc123"
```

Сервис перенаправит на полный URL с кодом 307.

### Получение статистики

```bash
curl "http://localhost:8005/stats/abc123"
```

**Ответ:**
```json
{
  "short_id": "abc123",
  "full_url": "https://github.com/fastapi/fastapi",
  "created_at": "2025-12-19T10:30:00.123456",
  "access_count": 5
}
```

### Health Check

```bash
curl "http://localhost:8005/health"
```

**Ответ:**
```json
{
  "status": "healthy",
  "database": "connected"
}
```

## Особенности

### Генерация short_id

- Автоматическая генерация уникального 6-символьного идентификатора
- Использует буквы (A-Z, a-z) и цифры (0-9)
- Проверка на уникальность в базе данных

### Проверка дубликатов

Если URL уже существует в базе, возвращается существующий `short_id`.

### Счетчик переходов

Каждый переход по короткой ссылке увеличивает счетчик `access_count`.

### Валидация URL

URL должен начинаться с `http://` или `https://`.

## Управление данными

### Просмотр volume

```bash
docker volume ls
docker volume inspect shorturl_data
```

### Резервное копирование

```bash
docker run --rm -v shorturl_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/shorturl-backup.tar.gz -C /data .
```

### Восстановление

```bash
docker run --rm -v shorturl_data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/shorturl-backup.tar.gz -C /data
```

## Структура проекта

```
shorturl-service/
├── main.py              # FastAPI приложение
├── requirements.txt     # Python зависимости
├── Dockerfile          # Docker образ
├── docker-compose.yml  # Docker Compose конфигурация
├── .dockerignore       # Исключения для Docker
└── README.md           # Этот файл
```

## Устранение проблем

### Проверка статуса

```bash
docker-compose ps
docker ps -a
```

### Просмотр логов

```bash
docker-compose logs -f
docker logs -f shorturl-service
```

### Перезапуск

```bash
docker-compose restart
docker restart shorturl-service
```

### Очистка

```bash
# Остановка и удаление контейнера
docker-compose down

# Удаление с данными (ОСТОРОЖНО!)
docker-compose down -v
```

### Изменение порта

Если порт 8005 занят, измените в `docker-compose.yml`:

```yaml
ports:
  - "8080:80"  # Вместо 8005:80
```

## Публикация на Docker Hub

```bash
# Тегирование
docker tag shorturl-service:latest <username>/shorturl-service:latest

# Публикация
docker push <username>/shorturl-service:latest

# Запуск из Docker Hub
docker volume create shorturl_data
docker run -d -p 8005:80 -v shorturl_data:/app/data <username>/shorturl-service:latest
```

## Требования

- Docker версии 20.10+
- Docker Compose версии 1.29+ (опционально)
- Python 3.11+ (для локального запуска)
- Свободный порт 8005

## Лицензия

MIT

