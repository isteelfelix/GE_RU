# Инструменты для локализации

Набор Python скриптов для работы с переводом Generation Exile.

## 📋 Структура

- **parse_localization.py** - Парсит export/*.json и создает файлы для перевода
- **build_translations.py** - Собирает ru.json из переведенных файлов

## 🚀 Использование

### 1. Парсинг исходных файлов

Извлекает все строки из игры и создает файлы для переводчиков:

```bash
python tools/parse_localization.py
```

**Результат:**
- `work/localization_data.json` - все записи в одном файле
- `work/ui_translation.json` - интерфейс
- `work/storylet_translation.json` - сюжетные события
- `work/onboarding_translation.json` - обучение
- `work/memories_translation.json` - воспоминания
- `work/outcomes_translation.json` - результаты действий
- `work/system_translation.json` - системные строки

### 2. Перевод

Откройте файлы в `work/` и заполните поля:
- `translation` - основной перевод
- `gender_translations.M` - мужской вариант (если есть)
- `gender_translations.F` - женский вариант (если есть)
- `gender_translations.N` - нейтральный вариант (если есть)

**Формат записи:**
```json
{
  "guid": "657b2a4013a74a16b1432d66c831215d",
  "source_file": "Storylet_AngerHouse_ValueTable_EN-Master-resources.assets-20932",
  "category": "storylet",
  "original_text": "The unexpected is, by now, part of your routine. \t",
  "translation": "Неожиданное стало частью твоей рутины. \t",
  "gender_variants": {
    "M": "He refused to give details...",
    "F": "She refused to give details...",
    "N": "They refused to give details..."
  },
  "gender_translations": {
    "M": "Он отказался сообщить детали...",
    "F": "Она отказалась сообщить детали...",
    "N": "Они отказались сообщить детали..."
  },
  "context": {
    "has_variables": ["<$NPC1:Fullname>"],
    "formatting": {
      "has_tabs": true,
      "trailing_space": true
    }
  },
  "notes": "Примечания переводчика"
}
```

### 3. Сборка ru.json

Собирает все переводы в финальный ru.json:

```bash
python tools/build_translations.py
```

**Результат:**
- `translations/ru.json` - готовый файл для мода

### 4. Установка

Скопируйте `ru.json` в папку игры:
```
D:\Steam\steamapps\common\GenerationExile\Mods\ru.json
```

## 📝 Важно при переводе

### Переменные
Сохраняйте теги переменных как есть:
- `<$NPC1:Fullname>` → `<$NPC1:Fullname>`
- `<$NPC1:PronounSubjectCap>` → может требовать адаптации под русский

### Форматирование
- `\t` - табуляция (сохраняйте для отступов)
- Пробелы в начале/конце строки (сохраняйте если есть)
- `<style="B2">текст</style>` - стилизация (сохраняйте теги)

### Гендерные варианты
Если есть варианты _M/_F/_N, переводите все:
```
Original M: "He went to the forest"
Original F: "She went to the forest"

Translation M: "Он пошел в лес"
Translation F: "Она пошла в лес"
```

### Длина текста
⚠️ Русский текст часто длиннее английского. Проверяйте, что перевод поместится в UI.

## 🔧 Требования

- Python 3.7+
- Стандартная библиотека (json, pathlib, re)

## 📊 Статистика

После парсинга вы увидите:
- Сколько всего строк
- Распределение по категориям
- Количество гендерных вариантов
- Строки с переменными

## 💡 Советы

1. **Начните с onboarding** - там меньше всего текста, это обучение
2. **Потом UI** - базовый интерфейс
3. **Затем storylets** - самый большой объем, сюжетные события
4. **Проверяйте в игре** - переводите понемногу и тестируйте

## 🐛 Проблемы?

- Если парсер выдает ошибки - проверьте структуру JSON в export/
- Если сборщик не находит переводы - убедитесь что файлы в work/
- Если мод не работает - проверьте логи MelonLoader в игре
