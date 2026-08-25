# SenseFlowApp

Приложение на Flutter для просмотра и анализа сессий, записанных устройством [SenseFlowDevice](https://github.com/Axiliyz/SenseFlowDevice) — Arduino-девайсом для съёма пульса по двум каналам и измерения сопротивления кожи.

## Возможности

- Дашборд с календарём сессий и графиками показателей
- Сравнение нескольких сессий между собой
- Автоматические заметки/сводка по сессии
- Экспорт данных в PDF, CSV, Excel и текстовые таблицы
- Тёмная/светлая тема

## Стек

Flutter, `fl_chart` (графики), `table_calendar`, `pdf` / `printing` (экспорт в PDF), `excel` / `csv` (экспорт таблиц), `google_fonts`.

## Структура

```
lib/
├── features/
│   ├── dashboard/   # главный экран: календарь, графики, заметки
│   ├── compare/     # сравнение сессий
│   ├── profile/
│   ├── settings/
│   └── test/        # wellness-тест
├── services/        # загрузка данных, экспорт (PDF/CSV/Excel)
├── theme/
├── utils/           # статистика, фильтры, AI-правила для заметок
└── widgets/
```

## Запуск

```bash
flutter pub get
flutter run
```
