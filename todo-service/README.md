# TODO Service - FastAPI микросервис

Сервис для управления списком задач с полной поддержкой CRUD операций.

## Технологический стек

- **FastAPI** - веб-фреймворк
- **Python 3.11** - язык программирования
- **SQLite** - база данных
- **Docker** - контейнеризация
- **Uvicorn** - ASGI сервер

## Эндпоинты

- `POST /items` - Создание новой задачи
- `GET /items` - Получение списка всех задач
- `GET /items/{item_id}` - Получение задачи по ID
- `PUT /items/{item_id}` - Обновление задачи по ID
- `DELETE /items/{item_id}` - Удаление задачи
- `GET /health` - Health check

## База данных

Таблица `items`:
- `id` - INTEGER PRIMARY KEY AUTOINCREMENT
- `title` - TEXT NOT NULL
- `description` - TEXT
- `completed` - BOOLEAN DEFAULT 0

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
docker build -t todo-service:latest .

# Создание volume
docker volume create todo_data

# Запуск контейнера
docker run -d -p 8004:80 -v todo_data:/app/data --name todo-service todo-service:latest
```

### Вариант 3: Локальный запуск

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск сервиса
uvicorn main:app --reload --port 8004
```

## Доступ к сервису

После запуска сервис доступен по адресу:

- **API**: http://localhost:8004
- **Документация**: http://localhost:8004/docs
- **Альтернативная документация**: http://localhost:8004/redoc

## Примеры использования

### Создание задачи

```bash
curl -X POST "http://localhost:8004/items" \
  -H "Content-Type: application/json" \
  -d '{"title": "Купить молоко", "description": "В магазине на углу"}'
```

**Ответ:**
```json
{
  "id": 1,
  "title": "Купить молоко",
  "description": "В магазине на углу",
  "completed": false
}
```

### Получение всех задач

```bash
curl "http://localhost:8004/items"
```

### Получение задачи по ID

```bash
curl "http://localhost:8004/items/1"
```

### Обновление задачи

```bash
curl -X PUT "http://localhost:8004/items/1" \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

### Удаление задачи

```bash
curl -X DELETE "http://localhost:8004/items/1"
```

### Health Check

```bash
curl "http://localhost:8004/health"
```

**Ответ:**
```json
{
  "status": "healthy",
  "database": "connected"
}
```

## Управление данными

### Просмотр volume

```bash
docker volume ls
docker volume inspect todo_data
```

### Резервное копирование

```bash
docker run --rm -v todo_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/todo-backup.tar.gz -C /data .
```

### Восстановление

```bash
docker run --rm -v todo_data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/todo-backup.tar.gz -C /data
```

## Структура проекта

```
todo-service/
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
docker logs -f todo-service
```

### Перезапуск

```bash
docker-compose restart
docker restart todo-service
```

### Очистка

```bash
# Остановка и удаление контейнера
docker-compose down

# Удаление с данными (ОСТОРОЖНО!)
docker-compose down -v
```

### Изменение порта

Если порт 8004 занят, измените в `docker-compose.yml`:

```yaml
ports:
  - "8080:80"  # Вместо 8004:80
```

## Публикация на Docker Hub

```bash
# Тегирование
docker tag todo-service:latest <username>/todo-service:latest

# Публикация
docker push <username>/todo-service:latest

# Запуск из Docker Hub
docker volume create todo_data
docker run -d -p 8004:80 -v todo_data:/app/data <username>/todo-service:latest
```

## Требования

- Docker версии 20.10+
- Docker Compose версии 1.29+ (опционально)
- Python 3.11+ (для локального запуска)
- Свободный порт 8004

## Лицензия

MIT

