# SenseFlow

Две части в одном репозитории:

| Часть | Где | Что делает |
|---|---|---|
| Приложение | `lib/`, Flutter | Загружает записи с устройства SenseFlow (текстовые файлы, примеры в `test_data/`), строит графики, считает статистику, сравнивает сессии, экспортирует в PDF, CSV и Excel |
| Аналитика | `analytics/`, Python + FastAPI | Расчёт PCS (Parameter Confidence Score) и ZCR (Zone Confidence Rating), API. Подробно — в `analytics/README.md` |

## Приложение (Flutter)

Нужен Flutter stable с Dart 3.7+ (проверено на Flutter 3.44).

```bash
flutter pub get
flutter run -d windows        # или -d linux, -d chrome
flutter build windows
flutter analyze
flutter test
```

## Аналитика (Python 3.11)

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python analytics/demo_quick_test.py                        # проверка всех методов
uvicorn analytics.api.endpoints:app --port 8000            # API, документация на /docs
echo "POSTGRES_PASSWORD=$(openssl rand -hex 16)" > .env       # пароль базы для docker compose
docker compose up -d                                       # API + Redis + PostgreSQL
```

## CI/CD

- `.github/workflows/ci.yml` — на каждый push и PR: `flutter analyze`, `flutter test`, демо аналитики
- `.github/workflows/release.yml` — по тегу `vX.Y.Z` собирает ZIP исходников и публикует релиз

## Лицензия

© 2025–2026 Axiliyz. Все права защищены. Полный текст — в файле [LICENSE](LICENSE).

**Можно:** читать код, клонировать репозиторий, собирать, запускать и тестировать проект у себя для изучения или оценки навыков автора (например, при найме), а также менять локальную копию для этих целей.

**Нельзя без письменного разрешения автора:** использовать код полностью или частично в коммерческих продуктах, в продакшене или в своих проектах; распространять, публиковать и продавать код или его изменённые версии; выдавать код за свой.
