#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для извлечения строк с английским текстом
Создает два списка:
1. Все строки с английскими буквами
2. Отдельно строки с плейсхолдерами
"""

import json
import re
import sys
from pathlib import Path

def has_english_letters(text):
    """Проверяет, содержит ли текст латинские буквы"""
    if not text:
        return False
    return bool(re.search(r'[a-zA-Z]', text))

def has_placeholders(text):
    """Проверяет наличие плейсхолдеров типа <$NPC1:Fullname>"""
    if not text:
        return False
    patterns = [
        r'<\$[^>]+>',  # <$NPC1:Fullname>
        r'<style="[^"]+">',  # <style="B1">
        r'%[a-f0-9]{32}%',  # %guid%
    ]
    for pattern in patterns:
        if re.search(pattern, text):
            return True
    return False

def should_exclude(text):
    """Проверяет, нужно ли исключить строку (название игры и т.д.)"""
    if not text:
        return False
    # Исключаем строки с названием игры
    if re.search(r'Generation\s+Exile', text, re.IGNORECASE):
        return True
    return False

def main():
    # Путь к файлу переводов
    translations_file = Path(__file__).parent.parent / 'translations' / 'ru.json'
    output_dir = Path(__file__).parent.parent / 'work'
    output_dir.mkdir(exist_ok=True)
    
    if not translations_file.exists():
        print(f"❌ Файл не найден: {translations_file}")
        return 1
    
    print(f"Анализ файла: {translations_file}")
    print("=" * 80)
    
    with open(translations_file, 'r', encoding='utf-8') as f:
        translations = json.load(f)
    
    # Загружаем оригиналы из export файлов для сравнения
    export_dir = Path(__file__).parent.parent / 'export'
    originals = {}
    
    print("Загрузка оригинальных текстов из export/...")
    for export_file in export_dir.glob('*.json'):
        try:
            with open(export_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if '_values' in data and 'Array' in data['_values']:
                    for entry in data['_values']['Array']:
                        guid = entry.get('_guid')
                        value = entry.get('_value')
                        if guid and value:
                            originals[guid] = value
        except Exception as e:
            print(f"⚠️  Ошибка при чтении {export_file.name}: {e}")
    
    print(f"Загружено {len(originals)} оригинальных строк\n")
    
    # Классификация строк
    with_english = []
    with_placeholders = []
    without_placeholders = []
    excluded_count = 0
    
    for guid, translation in translations.items():
        # Пропускаем строки с названием игры
        if should_exclude(translation):
            excluded_count += 1
            continue
            
        if has_english_letters(translation):
            original = originals.get(guid, "")
            
            entry = {
                'guid': guid,
                'original': original,
                'translation': translation
            }
            
            with_english.append(entry)
            
            if has_placeholders(translation):
                with_placeholders.append(entry)
            else:
                without_placeholders.append(entry)
    
    # Статистика
    print(f"📊 РЕЗУЛЬТАТЫ:")
    print(f"   Всего строк:                    {len(translations)}")
    print(f"   Исключено (название игры и др): {excluded_count}")
    print(f"   Строк с английскими буквами:    {len(with_english)} ({len(with_english)/len(translations)*100:.1f}%)")
    print(f"   - С плейсхолдерами:             {len(with_placeholders)}")
    print(f"   - Без плейсхолдеров:            {len(without_placeholders)}")
    
    # Сохранение результатов (только JSON, без CSV)
    
    # 1. Все строки с английским (JSON)
    all_file = output_dir / 'strings_with_english_all.json'
    with open(all_file, 'w', encoding='utf-8') as f:
        json.dump(with_english, f, ensure_ascii=False, indent=2)
    print(f"\n✅ Сохранено: {all_file}")
    
    # 2. Строки с плейсхолдерами (JSON)
    placeholders_file = output_dir / 'strings_with_placeholders.json'
    with open(placeholders_file, 'w', encoding='utf-8') as f:
        json.dump(with_placeholders, f, ensure_ascii=False, indent=2)
    print(f"✅ Сохранено: {placeholders_file}")
    
    # 3. Строки без плейсхолдеров для API (JSON)
    no_placeholders_file = output_dir / 'strings_for_api_translation.json'
    with open(no_placeholders_file, 'w', encoding='utf-8') as f:
        json.dump(without_placeholders, f, ensure_ascii=False, indent=2)
    print(f"✅ Сохранено: {no_placeholders_file}")
    
    print("\n" + "=" * 80)
    print("📁 Все файлы сохранены в папку: work/")
    print("\nФайлы:")
    print("  - strings_with_english_all.json        (все строки с английским)")
    print("  - strings_with_placeholders.json       (с плейсхолдерами - ручная проверка)")
    print("  - strings_for_api_translation.json     (без плейсхолдеров - для API)")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
