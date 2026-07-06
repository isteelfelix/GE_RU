# Инструменты для локализации

Набор Python-скриптов для работы с русской локализацией Generation Exile.

## 📋 Скрипты

| Скрипт | Назначение |
|---|---|
| `translation_stats.py` | Показывает покрытие `translations/ru.json` относительно `export/*.json` |
| `check_english.py` | Ищет подозрительные латинские слова в русском переводе |
| `parse_localization.py` | Парсит `export/*.json` и создаёт рабочие файлы в `work/` |
| `build_translations.py` | Собирает `translations/ru.json` из рабочих JSON-файлов |
| `auto_translate.py` / `translate_openai.py` | Опциональная автопереводилка через OpenAI API |

## ✅ Текущий статус

`translations/ru.json` уже содержит полный перевод всех уникальных GUID из экспортированных таблиц:

```bash
python tools/translation_stats.py
```

Ожидаемый результат: `Missing translations: 0`.

Для проверки качества:

```bash
python tools/check_english.py
```

Важно: `check_english.py` — эвристика. Она также находит допустимые латинские фрагменты: имена, технические labels, теги, action labels вида `[Water:...]`.

## 🚀 Рабочий процесс

### 1. Парсинг исходных файлов

Извлекает строки из `export/` и создаёт файлы для переводчиков:

```bash
python tools/parse_localization.py
```

Результат — файлы в `work/`, сгруппированные по категориям:

- `work/ui.json`
- `work/storylet.json`
- `work/onboarding.json`
- `work/memories.json`
- `work/outcomes.json`
- `work/system.json`

### 2. Перевод / правка

Рабочий формат записи:

```json
{
  "guid": "657b2a4013a74a16b1432d66c831215d",
  "text": "The unexpected is, by now, part of your routine.\t",
  "ru": "Неожиданное стало частью твоей рутины.\t"
}
```

Правила:

- `guid` не менять.
- Теги `<$NPC1:Fullname>` и `<style="...">` сохранять.
- `\t`, переносы и значимые пробелы сохранять.
- Гендерные варианты и составные суффиксы (`_M`, `_F`, `_N`, `_MM`, `_FM`, `_NN` и т.п.) считать отдельными ключами.

### 3. Сборка `ru.json`

```bash
python tools/build_translations.py
```

Результат:

- `translations/ru.json` — готовый файл для мода.

### 4. Установка в игру

Скопируйте в папку `Mods/`:

```text
D:\Steam\steamapps\common\GenerationExile\Mods\GenerationExileRU.dll
D:\Steam\steamapps\common\GenerationExile\Mods\ru.json
```

## 🔧 Требования

- Python 3.7+
- Для базовых скриптов используется только стандартная библиотека.
- Для автоперевода нужны дополнительные зависимости из соответствующего скрипта и собственный API-ключ.

## 💡 Что сейчас полезнее всего

1. Игровая вычитка полного `ru.json`.
2. Исправление строк, которые не помещаются в UI.
3. Унификация терминологии.
4. Проверка гендерных вариантов и переменных NPC.
