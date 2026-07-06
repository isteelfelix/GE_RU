# Автоматический перевод через OpenAI API

Этот workflow опциональный. Текущий `translations/ru.json` уже покрывает все уникальные GUID из `export/`, поэтому автоперевод нужен только если экспорт игры обновился или нужно массово пересобрать перевод.

## Подготовка

1. Установите зависимости в своём Python-окружении:

   ```bash
   pip install openai python-dotenv
   ```

2. Создайте локальный `.env` рядом со скриптами:

   ```bash
   cd tools
   cp .env.example .env   # Linux/macOS
   # или copy .env.example .env на Windows
   ```

3. Добавьте свой API-ключ:

   ```env
   OPENAI_API_KEY=your_api_key_here
   ```

`tools/.env` не должен попадать в git. В репозитории хранится только безопасный пример `.env.example`.

## Запуск перевода

```bash
cd tools
python auto_translate.py
```

Скрипт:

- переводит батчами;
- сохраняет прогресс, чтобы можно было продолжить после прерывания;
- обрабатывает GUID с гендерными/составными суффиксами;
- выводит готовый `translations/ru.json`.

## Возобновление после прерывания

Просто запустите снова:

```bash
python auto_translate.py
```

## Ручная правка глоссария

Перед запуском можно отредактировать `tools/glossary.json`:

```json
{
  "Station": "Станция",
  "Colony": "Колония",
  "Resource": "Ресурс"
}
```

Скрипт будет использовать эти варианты во всех текстах.

## Сброс прогресса

Удалите локальные файлы прогресса:

```bash
rm -f progress.json glossary.json      # Linux/macOS
# или del progress.json glossary.json  # Windows
```

## Проверка результата

После автоперевода обязательно запустите:

```bash
python tools/translation_stats.py
python tools/check_english.py
```

`translation_stats.py` должен показать `Missing translations: 0`.
`check_english.py` показывает подозрительные латинские фрагменты; часть из них может быть допустимой разметкой, именами или action labels.

## Настройки

Основные параметры находятся в `auto_translate.py`:

```python
MODEL = "gpt-5-mini"
BATCH_SIZE = 15
TEMPERATURE = 0.3
```

Уменьшайте `BATCH_SIZE`, если модель начинает портить JSON или терять теги/переменные.
