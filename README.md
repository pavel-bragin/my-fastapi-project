# Микросервисы на FastAPI

Проект содержит два независимых микросервиса, разработанных на FastAPI:

1. **TODO-сервис** - управление списком задач (порт 8002)
2. **URL Shortener** - сервис сокращения URL (порт 8001)

Каждый микросервис полностью автономен и может запускаться независимо.

## Технологический стек

- **FastAPI** - веб-фреймворк
- **Python 3.11** - язык программирования
- **SQLite** - база данных
- **Docker** - контейнеризация
- **Uvicorn** - ASGI сервер

## Структура проекта

```
.
├── todo-service/              # TODO микросервис
│   ├── main.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── docker-compose.yml     # Отдельный docker-compose
│   └── README.md
│
├── shorturl-service/          # URL Shortener микросервис
│   ├── main.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── docker-compose.yml     # Отдельный docker-compose
│   └── README.md
│
├── docker-compose.yml         # Запуск обоих сервисов
├── .gitignore
└── README.md                  # Этот файл
```

## TODO-сервис

### Описание
Сервис для управления списком задач с полной поддержкой CRUD операций.

### Эндпоинты

- `POST /items` - Создание новой задачи
  ```json
  {
    "title": "Название задачи",
    "description": "Описание задачи (опционально)",
    "completed": false
  }
  ```

- `GET /items` - Получение списка всех задач

- `GET /items/{item_id}` - Получение задачи по ID

- `PUT /items/{item_id}` - Обновление задачи по ID
  ```json
  {
    "title": "Новое название",
    "description": "Новое описание",
    "completed": true
  }
  ```

- `DELETE /items/{item_id}` - Удаление задачи

### База данных
Таблица `items`:
- `id` - INTEGER PRIMARY KEY AUTOINCREMENT
- `title` - TEXT NOT NULL
- `description` - TEXT
- `completed` - BOOLEAN DEFAULT 0

## URL Shortener сервис

### Описание
Сервис для создания коротких ссылок с возможностью отслеживания статистики.

### Эндпоинты

- `POST /shorten` - Создание короткой ссылки
  ```json
  {
    "url": "https://example.com/very/long/url"
  }
  ```
  Ответ:
  ```json
  {
    "short_id": "abc123",
    "full_url": "https://example.com/very/long/url",
    "short_url": "/abc123"
  }
  ```

- `GET /{short_id}` - Перенаправление на полный URL (HTTP 307)

- `GET /stats/{short_id}` - Получение статистики по ссылке
  ```json
  {
    "short_id": "abc123",
    "full_url": "https://example.com/very/long/url",
    "created_at": "2025-12-19T10:30:00",
    "access_count": 42
  }
  ```

### База данных
Таблица `urls`:
- `id` - INTEGER PRIMARY KEY AUTOINCREMENT
- `short_id` - TEXT UNIQUE NOT NULL
- `full_url` - TEXT NOT NULL
- `created_at` - TEXT NOT NULL
- `access_count` - INTEGER DEFAULT 0

## Запуск проекта

### Вариант 1: Запуск обоих сервисов одновременно (из корневой директории)

```bash
# Сборка и запуск обоих сервисов
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f

# Остановка сервисов
docker-compose down
```

**Сервисы будут доступны:**
- TODO Service: http://localhost:8002/docs
- URL Shortener: http://localhost:8001/docs

---

### Вариант 2: Запуск сервисов по отдельности

#### TODO-сервис

```bash
# Переход в директорию сервиса
cd todo-service

# Запуск через docker-compose
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

**Сервис доступен:** http://localhost:8002/docs

#### URL Shortener сервис

```bash
# Переход в директорию сервиса
cd shorturl-service

# Запуск через docker-compose
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

**Сервис доступен:** http://localhost:8001/docs

---

### Вариант 3: Docker CLI (ручной запуск)

#### TODO-сервис

```bash
cd todo-service
docker build -t todo-service:latest .
docker volume create todo_data
docker run -d -p 8002:80 -v todo_data:/app/data --name todo-service todo-service:latest
```

#### URL Shortener сервис

```bash
cd shorturl-service
docker build -t shorturl-service:latest .
docker volume create shorturl_data
docker run -d -p 8001:80 -v shorturl_data:/app/data --name shorturl-service shorturl-service:latest
```

---


## Доступ к сервисам

После запуска сервисы будут доступны по адресам:

- **TODO-сервис**: http://localhost:8002
  - Документация: http://localhost:8002/docs
  - Альтернативная документация: http://localhost:8002/redoc

- **URL Shortener**: http://localhost:8001
  - Документация: http://localhost:8001/docs
  - Альтернативная документация: http://localhost:8001/redoc

## Примеры использования

### TODO-сервис

```bash
# Создание задачи
curl -X POST "http://localhost:8002/items" \
  -H "Content-Type: application/json" \
  -d '{"title": "Купить молоко", "description": "В магазине на углу"}'

# Получение всех задач
curl "http://localhost:8002/items"

# Получение задачи по ID
curl "http://localhost:8002/items/1"

# Обновление задачи
curl -X PUT "http://localhost:8002/items/1" \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'

# Удаление задачи
curl -X DELETE "http://localhost:8002/items/1"
```

### URL Shortener

```bash
# Создание короткой ссылки
curl -X POST "http://localhost:8001/shorten" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://github.com/fastapi/fastapi"}'

# Получение статистики
curl "http://localhost:8001/stats/abc123"

# Перенаправление (в браузере или с curl -L)
curl -L "http://localhost:8001/abc123"
```

## Тестирование

### Health Check

```bash
# TODO-сервис
curl http://localhost:8002/health

# URL Shortener сервис
curl http://localhost:8001/health
```

### Postman Collection

Рекомендуется создать коллекцию в Postman с следующими запросами:

**TODO Service:**
1. Create Item (POST /items)
2. Get All Items (GET /items)
3. Get Item by ID (GET /items/{id})
4. Update Item (PUT /items/{id})
5. Delete Item (DELETE /items/{id})

**URL Shortener:**
1. Shorten URL (POST /shorten)
2. Get Stats (GET /stats/{short_id})
3. Redirect (GET /{short_id})

## Troubleshooting

### Проверка статуса контейнеров

```bash
docker ps -a
docker-compose ps
```

### Просмотр логов

```bash
# Docker Compose
docker-compose logs -f todo-service
docker-compose logs -f shorturl-service

# Docker CLI
docker logs -f todo-service
docker logs -f shorturl-service
```

### Перезапуск сервисов

```bash
# Docker Compose
docker-compose restart

# Docker CLI
docker restart todo-service
docker restart shorturl-service
```

### Очистка

```bash
# Остановка и удаление контейнеров
docker-compose down

# Удаление с volumes (ОСТОРОЖНО: удалит все данные)
docker-compose down -v

# Удаление образов
docker rmi todo-service:latest shorturl-service:latest
```
