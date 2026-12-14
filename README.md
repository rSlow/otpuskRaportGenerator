# Генератор рапортов и заявлений на отпуск (МЧС)

Веб-сервис: сотрудник/работник заполняет форму, видит предпросмотр и скачивает
готовый `.docx` по официальному бланку. Шапки «Кому» и праздничные дни ведутся
в админке, праздники не захардкожены.

## Стек

- **Backend**: FastAPI + SQLAlchemy + SQLite, Python 3.12, зависимости через `uv`
- **Frontend**: React 18 + Vite (JavaScript)
- **Генерация .docx**: docxtpl (Jinja2-плейсхолдеры `{{ ... }}`)
- **Деплой**: docker compose для бэкенда + существующий nginx на поддомене

## Структура

```
backend/
  app/
    main.py               # FastAPI, все роуты под /api
    database.py           # SQLite, путь через DATABASE_PATH
    models.py             # Header, Holiday, Approver
    schemas.py            # Pydantic-схемы
    vacation_logic.py     # расчёт приклеивания выходных/праздников
    documents/
      registry.py         # матрица бланков + имена файлов шаблонов
      context.py          # контекст шаблонов, форматирование дат
      generator.py        # рендер docxtpl, предпросмотр, zip
    routers/
      admin.py            # CRUD шапок и праздников
      documents.py        # calculate / generate / preview / bundle / headers / documents
  templates/              # сюда кладутся .docx (см. README внутри)
  scripts/inspect_templates.py
frontend/
  src/components/         # GeneratorPage, FormPanel, PreviewPanel, AdminPage
  src/{api,constants,utils,preview}.js
docs/TEMPLATES.md         # как размечать шаблоны и какие есть переменные
docs/HANDOFF.md           # состояние проекта, принятые решения, что осталось
docker-compose.yml
```

## Локальный запуск

Бэкенд (порт 8000):

```powershell
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

> Если в консоли Windows кириллица выводится «крякозябрами», включите UTF-8:
> `chcp 65001` или запускайте Python с флагом `-X utf8` / `PYTHONUTF8=1`.

Фронтенд (порт 5173, `/api` проксируется на 8000):

```powershell
cd frontend
npm install
npm run dev
```

- Генератор: http://localhost:5173/
- Админка: http://localhost:5173/admin (в dev без авторизации — basic auth только в проде)

## API

| Метод | Путь | Назначение |
| --- | --- | --- |
| GET | `/api/health` | проверка живости |
| GET | `/api/headers` | активные шапки «Кому» для формы |
| GET | `/api/approvers` | активные согласующие для формы |
| GET | `/api/documents` | матрица документов + наличие шаблонов |
| POST | `/api/calculate` | расчёт приклеивания выходных/праздников |
| POST | `/api/generate` | сгенерировать один `.docx` |
| POST | `/api/generate-bundle` | все документы одним zip |
| POST | `/api/preview` | текст сгенерированного `.docx` |
| POST | `/api/preview-file` | готовый `.docx` для визуального предпросмотра |
| GET/POST/PUT/DELETE | `/api/admin/headers` | шапки (basic auth) |
| GET/POST/DELETE | `/api/admin/holidays` | праздники (basic auth) |
| GET/POST/PUT/DELETE | `/api/admin/approvers` | согласующие (basic auth) |

Swagger: http://localhost:8000/docs

## Шаблоны

Пока файла шаблона нет, кнопка скачивания помечается «шаблон не загружен»
и API отвечает 409 с понятным сообщением. Имена файлов и полный список
переменных — `docs/TEMPLATES.md`, проверка — `uv run python scripts/inspect_templates.py`.

## Бизнес-логика

- Два типа пользователей: **сотрудник** (в звании) → рапорты, **работник**
  (гражданский персонал) → заявления.
- Восемь бланков, каждый — отдельный документ: основной отпуск, доп. за
  ненормированный день, выезд за границу, перенос в графике; с сохранением з/п,
  без сохранения з/п, материальная помощь, перенос в графике.
- Приклеивание выходных и праздничных дней: только основной отпуск сотрудников,
  лимит 10 дней в календарном году; праздник на выходном считается один раз.
- Основной отпуск — 45 календарных дней (подсказка в форме).
- Формат дат в бланках: «15» марта 2027 г.

## Деплой

Nginx — существующий, отдельно от репозитория: статика фронта + проксирование
`/api/` на бэкенд + basic auth на `/admin` и `/api/admin/`.

```bash
docker compose up -d --build
cd frontend && npm ci && npm run build
# dist/ раздаётся вашим nginx (например, /var/www/otpusk)
```

БД хранится в `./data/app.db` (volume), шаблоны монтируются из
`./backend/templates` — обновляются без пересборки образа.

