# Content Ops Platform

AI-powered content planning, generation and publishing platform для автоматизации контент-маркетинга с интеграцией LLM и множественных платформ публикаций.

## Быстрый старт

### 1. Клонирование и настройка

```bash
# Создание проекта
mkdir content-ops-platform
cd content-ops-platform

# Создание всех файлов согласно структуре
# (скопируйте все файлы из чата)
```

### 2. Настройка переменных окружения

```bash
# Создайте папку для env файлов
mkdir .env

# Скопируйте .env-dev-sample в .env/.dev-sample
cp .env-dev-sample .env/.dev-sample

# Отредактируйте переменные под ваше окружение
nano .env/.dev-sample
```

### 3. Создание структуры папок

```bash
# Создайте необходимые папки
mkdir -p app/{core,api/v1,models,tasks,utils,admin}
mkdir -p compose/local/fastapi
mkdir -p nginx/conf.d
mkdir -p alembic/versions
mkdir -p tests/{test_api,test_services,test_models,test_tasks}
mkdir -p logs
```

### 4. Размещение файлов

Разместите все созданные файлы согласно этой структуре:

```
content-ops-platform/
├── requirements.txt                 # [Файл 106]
├── docker-compose.yml              # [Файл 107] 
├── .env/.dev-sample                # [Файл 108]
├── alembic.ini                     # [Файл 126]
├── compose/local/fastapi/
│   ├── Dockerfile                  # [Файл 109]
│   ├── entrypoint                  # [Файл 110] (chmod +x)
│   ├── start                       # [Файл 111] (chmod +x)
│   ├── start-admin                 # [Файл 112] (chmod +x)
│   ├── start-celeryworker          # [Файл 113] (chmod +x)
│   ├── start-celerybeat            # [Файл 114] (chmod +x)
│   └── start-flower                # [Файл 115] (chmod +x)
├── app/
│   ├── __init__.py
│   ├── main.py                     # [Файл 120]
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py               # [Файл 116]
│   │   ├── database.py             # [Файл 117]
│   │   └── celery_app.py           # [Файл 118]
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── router.py           # [Файл 122]
│   │       └── health.py           # [Файл 121]
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base_model.py           # [Файл 123]
│   │   └── free_models.py          # [Файл 128]
│   ├── tasks/
│   │   ├── __init__.py
│   │   └── model_tasks.py          # [Файл 125]
│   └── utils/
│       ├── __init__.py
│       └── logging.py              # [Файл 119]
└── alembic/
    └── env.py                      # [Файл 127]
```

### 5. Установка прав доступа

```bash
# Установите права выполнения для всех скриптов
chmod +x compose/local/fastapi/entrypoint
chmod +x compose/local/fastapi/start*
```

### 6. Первый запуск

```bash
# Проверьте конфигурацию Docker Compose
docker-compose config

# Запустите все сервисы
docker-compose up --build

# Или в фоновом режиме
docker-compose up --build -d
```

### 7. Проверка работы

Откройте в браузере:

- **API**: http://localhost:8081/api/v1/health
- **Документация**: http://localhost:8081/api/v1/docs  
- **Flower (Celery)**: http://localhost:5555 (admin:admin123)
- **Admin Panel**: http://localhost:8082 (будет добавлен позже)

### 8. Создание первой миграции

```bash
# Войдите в контейнер приложения
docker-compose exec web bash

# Создайте первую миграцию
alembic revision --autogenerate -m "Initial free_models table"

# Примените миграцию
alembic upgrade head
```

## Архитектура

### Компоненты системы

- **FastAPI Web Server** (порт 8081) - основное API
- **Admin Panel** (порт 8082) - веб-интерфейс управления  
- **PostgreSQL** (порт 5432) - основная база данных
- **Redis** (порт 6379) - кэш и брокер сообщений Celery
- **Celery Worker** - асинхронные задачи
- **Celery Beat** - планировщик задач
- **Flower** (порт 5555) - мониторинг Celery
- **Whisper ASR** (порт 9000) - распознавание речи
- **Nginx** (порт 80/443) - reverse proxy (будет добавлен)

### База данных

Текущие модели:
- `free_models` - бесплатные LLM модели

Запланированные модели:
- `plan` - контент-планы
- `adhoc` - внеплановый контент  
- `slots` - расписание публикаций
- `metrics` - метрики публикаций
- `logs` - системные логи
- `llm_jobs` - история генераций
- `llm_presets` - пресеты промптов

## API Endpoints

### Текущие эндпоинты

- `GET /api/v1/health` - проверка здоровья системы
- `GET /api/v1/models/free` - список бесплатных моделей

### Планируемые эндпоинты

- `/api/v1/llm/*` - генерация текстов
- `/api/v1/plan/*` - управление планами
- `/api/v1/posts/*` - управление постами
- `/api/v1/adhoc/*` - внеплановый контент
- `/api/v1/metrics/*` - метрики и аналитика
- `/api/v1/telegram/*` - Telegram webhook

## Celery Tasks

### Текущие задачи

- `update_free_models` - обновление списка бесплатных моделей (ежедневно в 2:00)
- `cleanup_old_models` - очистка устаревших моделей

### Запланированные задачи

- `check_scheduled_posts` - проверка запланированных публикаций (каждую минуту)
- `collect_metrics_batch` - сбор метрик (каждые 6 часов)
- `generate_weekly_report` - еженедельные отчеты (понедельник 9:00)

## Мониторинг

### Логи

Все логи выводятся в JSON формате со структурированием через structlog:

```bash
# Просмотр логов
docker-compose logs -f web
docker-compose logs -f celery_worker
```

### Flower Dashboard

Мониторинг Celery задач доступен по адресу: http://localhost:5555

Логин: admin / Пароль: admin123

### Health Checks

Все сервисы имеют health checks для мониторинга состояния.

## Разработка

### Добавление новых моделей

1. Создайте модель в `app/models/`
2. Импортируйте в `alembic/env.py`
3. Создайте миграцию: `alembic revision --autogenerate -m "Add new model"`
4. Примените: `alembic upgrade head`

### Добавление новых эндпоинтов

1. Создайте роутер в `app/api/v1/`
2. Добавьте в `app/api/v1/router.py`

### Добавление новых задач

1. Создайте задачи в `app/tasks/`
2. Добавьте импорт в `app/core/celery_app.py`
3. Настройте расписание в `beat_schedule`

## Следующие этапы

1. **Этап 2: Интеграция с LLM** (Неделя 2)
   - Подключение OpenRouter API
   - Text Studio интерфейс
   - LLM Jobs система

2. **Этап 3: Планирование контента** (Неделя 3)
   - Модели планов и слотов
   - Генерация контент-планов
   - Telegram бот базовый

3. **Этап 4: Публикация** (Неделя 4)
   - Интеграция социальных сетей
   - Автопостинг
   - Метрики

## Поддержка

При возникновении проблем:

1. Проверьте логи: `docker-compose logs`
2. Убедитесь что все сервисы запущены: `docker-compose ps`
3. Проверьте health check: `curl http://localhost:8081/api/v1/health`
4. Перезапустите сервисы: `docker-compose restart`

---

**Статус**: ✅ Этап 1 завершен - Базовая инфраструктура готова
**Следующий этап**: Интеграция с OpenRouter и LLM сервисами