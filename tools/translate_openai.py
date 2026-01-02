#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Автоматический перевод через OpenAI API
Переводит файлы из work/ на русский язык
"""

import json
import os
from pathlib import Path
from typing import List, Dict
import time

# Для работы нужно: pip install openai
try:
    from openai import OpenAI
except ImportError:
    print("❌ Установите библиотеку: pip install openai")
    exit(1)


class OpenAITranslator:
    """Переводчик через OpenAI API"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini"):
        """
        api_key: API ключ OpenAI (или через переменную OPENAI_API_KEY)
        model: модель для перевода (gpt-4o-mini дешевле, gpt-4o точнее)
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("Укажите API ключ через параметр или переменную OPENAI_API_KEY")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.stats = {
            'translated': 0,
            'skipped': 0,
            'errors': 0,
            'tokens_used': 0
        }
    
    def translate_batch(self, records: List[Dict], context: str = "") -> List[Dict]:
        """
        Переводит batch записей через OpenAI
        records: список записей с полями guid, text, genders (опционально)
        context: контекст для лучшего перевода (название категории)
        """
        # Подготовка промпта
        system_prompt = self._build_system_prompt(context)
        
        # Формируем текст для перевода
        texts_to_translate = []
        for i, record in enumerate(records):
            item = {
                'id': i,
                'text': record['text']
            }
            if 'genders' in record:
                item['genders'] = record['genders']
            texts_to_translate.append(item)
        
        user_prompt = json.dumps(texts_to_translate, ensure_ascii=False, indent=2)
        
        try:
            # Запрос к API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,  # Низкая температура для более точного перевода
                response_format={"type": "json_object"}
            )
            
            # Парсим ответ
            result = json.loads(response.choices[0].message.content)
            translations = result.get('translations', [])
            
            # Обновляем записи переводами
            for i, record in enumerate(records):
                if i < len(translations):
                    trans = translations[i]
                    record['ru'] = trans.get('text', '')
                    
                    if 'genders' in trans and 'genders' in record:
                        record['ru_genders'] = trans['genders']
                    
                    self.stats['translated'] += 1
                else:
                    self.stats['errors'] += 1
            
            # Статистика токенов
            self.stats['tokens_used'] += response.usage.total_tokens
            
            return records
            
        except Exception as e:
            print(f"❌ Ошибка перевода: {e}")
            self.stats['errors'] += len(records)
            return records
    
    def _build_system_prompt(self, context: str) -> str:
        """Создает system prompt для API"""
        base_prompt = """Ты профессиональный переводчик игры Generation Exile с английского на русский.

КОНТЕКСТ ИГРЫ:
- Научно-фантастическая игра о колонии на чужой планете
- Управление ресурсами, персонажами и биомами
- Серьезный тон, научная терминология

ПРАВИЛА ПЕРЕВОДА:
1. Сохраняй теги форматирования: <style="B2">текст</style> → <style="B2">перевод</style>
2. Сохраняй переменные: <$NPC1:Fullname> → <$NPC1:Fullname> (не переводить!)
3. Сохраняй \\t (табуляции) и \\n (переносы строк)
4. Сохраняй пробелы в начале/конце если они есть
5. Для гендерных вариантов (M/F/N) адаптируй под русский язык:
   - M (мужской): "он", "его"
   - F (женский): "она", "ее"
   - N (нейтральный): "они", "их" (множественное число вежливости)

ФОРМАТ ОТВЕТА - строго JSON:
{
  "translations": [
    {
      "id": 0,
      "text": "Русский перевод основного текста",
      "genders": {  // если есть в оригинале
        "M": "Мужской вариант",
        "F": "Женский вариант",
        "N": "Нейтральный вариант"
      }
    }
  ]
}"""
        
        if context:
            category_context = {
                'ui': 'Переводишь элементы интерфейса: кнопки, меню, названия.',
                'storylet': 'Переводишь сюжетные события и диалоги персонажей.',
                'onboarding': 'Переводишь обучающие сообщения для новых игроков.',
                'outcomes': 'Переводишь результаты действий игрока.',
                'memories': 'Переводишь воспоминания персонажей.'
            }
            context_text = category_context.get(context, '')
            if context_text:
                base_prompt += f"\n\nКОНТЕКСТ КАТЕГОРИИ: {context_text}"
        
        return base_prompt
    
    def translate_file(self, input_file: Path, output_file: Path = None, 
                      batch_size: int = 20, delay: float = 1.0) -> None:
        """
        Переводит файл
        batch_size: размер батча для API (меньше = дешевле, но дольше)
        delay: задержка между запросами в секундах
        """
        print(f"\n📄 Перевод файла: {input_file.name}")
        
        # Загружаем данные
        with open(input_file, 'r', encoding='utf-8') as f:
            records = json.load(f)
        
        print(f"   📊 Всего записей: {len(records)}")
        
        # Определяем категорию из имени файла
        category = input_file.stem.split('_')[0]
        
        # Переводим по батчам
        total_batches = (len(records) + batch_size - 1) // batch_size
        
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            batch_num = i // batch_size + 1
            
            print(f"   ⏳ Батч {batch_num}/{total_batches}...", end=' ')
            
            self.translate_batch(batch, context=category)
            
            print(f"✅")
            
            # Задержка между запросами
            if i + batch_size < len(records):
                time.sleep(delay)
        
        # Сохраняем результат
        if output_file is None:
            output_file = input_file.parent / f"translated_{input_file.name}"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
        
        print(f"   ✅ Сохранено: {output_file.name}")
    
    def print_stats(self) -> None:
        """Выводит статистику"""
        print("\n" + "="*60)
        print("📊 СТАТИСТИКА ПЕРЕВОДА")
        print("="*60)
        print(f"Переведено: {self.stats['translated']}")
        print(f"Пропущено: {self.stats['skipped']}")
        print(f"Ошибок: {self.stats['errors']}")
        print(f"Токенов использовано: {self.stats['tokens_used']:,}")
        
        # Примерная стоимость (актуально на начало 2026)
        if self.model == "gpt-4o-mini":
            cost = (self.stats['tokens_used'] / 1_000_000) * 0.60  # $0.60 per 1M tokens
        elif self.model == "gpt-4o":
            cost = (self.stats['tokens_used'] / 1_000_000) * 15.00  # $15 per 1M tokens
        else:
            cost = 0
        
        if cost > 0:
            print(f"Примерная стоимость: ${cost:.4f}")


def main():
    """Основная функция"""
    print("="*60)
    print("🤖 АВТОПЕРЕВОД ЧЕРЕЗ OPENAI API")
    print("="*60)
    
    # Проверка API ключа
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("\n❌ Не найден API ключ OpenAI!")
        print("Установите переменную окружения:")
        print("  Windows (PowerShell): $env:OPENAI_API_KEY='your-key-here'")
        print("  Linux/Mac: export OPENAI_API_KEY='your-key-here'")
        return
    
    work_dir = Path('work')
    if not work_dir.exists():
        print(f"\n❌ Папка 'work/' не найдена!")
        print("Сначала запустите: python tools/parse_localization.py")
        return
    
    # Находим файлы для перевода
    json_files = list(work_dir.glob('*.json'))
    json_files = [f for f in json_files if not f.name.startswith('translated_')]
    
    if not json_files:
        print(f"\n❌ Файлы для перевода не найдены в 'work/'")
        return
    
    print(f"\n📁 Найдено файлов: {len(json_files)}")
    print("\nВыберите файл для перевода:")
    for i, f in enumerate(json_files, 1):
        print(f"  {i}. {f.name}")
    print(f"  0. Перевести все")
    
    choice = input("\nВаш выбор: ").strip()
    
    try:
        choice = int(choice)
    except:
        print("❌ Неверный ввод")
        return
    
    # Создаем переводчик
    translator = OpenAITranslator(model="gpt-4o-mini")  # Используем дешевую модель
    
    if choice == 0:
        # Переводим все
        for file in json_files:
            translator.translate_file(file, batch_size=20, delay=1.0)
    elif 1 <= choice <= len(json_files):
        # Переводим выбранный файл
        translator.translate_file(json_files[choice-1], batch_size=20, delay=1.0)
    else:
        print("❌ Неверный выбор")
        return
    
    # Статистика
    translator.print_stats()
    
    print("\n✅ Готово! Переведенные файлы: work/translated_*.json")
    print("💡 Используйте tools/build_translations.py для сборки ru.json")


if __name__ == '__main__':
    main()
