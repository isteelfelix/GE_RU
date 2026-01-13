#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Скрипт для проверки качества перевода
Находит строки с английскими словами и другие проблемы
"""

import json
import re
import sys
from pathlib import Path

def has_english_words(text):
    """Проверяет, содержит ли текст английские слова (не плейсхолдеры и не теги)"""
    if not text:
        return False
    
    # Убираем плейсхолдеры типа <$NPC1:Fullname>, теги <style="B1">, \n, \t
    cleaned = re.sub(r'<[^>]+>', '', text)
    cleaned = re.sub(r'\\[nt]', '', cleaned)
    cleaned = re.sub(r'%[a-f0-9]{32}%', '', cleaned)  # GUID плейсхолдеры
    
    # Ищем последовательности латинских букв длиной >= 3
    english_pattern = r'\b[a-zA-Z]{3,}\b'
    matches = re.findall(english_pattern, cleaned)
    
    # Исключаем общепринятые аббревиатуры
    excluded = {'UI', 'OK', 'NPC', 'AI', 'ID', 'VR', 'CO2', 'DNA', 'RNA', 'GPS', 'USB'}
    real_matches = [m for m in matches if m.upper() not in excluded]
    
    return len(real_matches) > 0, real_matches

def main():
    # Путь к файлу переводов
    translations_file = Path(__file__).parent.parent / 'translations' / 'ru.json'
    
    if not translations_file.exists():
        print(f"❌ Файл не найден: {translations_file}")
        return 1
    
    print(f"Анализ файла: {translations_file}")
    print("=" * 80)
    
    with open(translations_file, 'r', encoding='utf-8') as f:
        translations = json.load(f)
    
    total_count = len(translations)
    english_count = 0
    empty_count = 0
    suspicious = []
    
    for guid, value in translations.items():
        if not value or value.strip() == "":
            empty_count += 1
            continue
            
        has_eng, words = has_english_words(value)
        if has_eng:
            english_count += 1
            if len(suspicious) < 50:  # Показываем только первые 50
                suspicious.append({
                    'guid': guid,
                    'value': value[:100] + '...' if len(value) > 100 else value,
                    'words': words[:5]  # Первые 5 английских слов
                })
    
    # Результаты
    print(f"\n📊 СТАТИСТИКА:")
    print(f"   Всего строк:           {total_count}")
    print(f"   Пустых строк:          {empty_count}")
    print(f"   С английскими словами: {english_count} ({english_count/total_count*100:.1f}%)")
    print(f"   Полностью переведено:  {total_count - english_count - empty_count} ({(total_count - english_count - empty_count)/total_count*100:.1f}%)")
    
    if suspicious:
        print(f"\n⚠️  ПРИМЕРЫ СТРОК С АНГЛИЙСКИМ (первые {len(suspicious)}):")
        print("-" * 80)
        for i, item in enumerate(suspicious[:20], 1):  # Показываем первые 20
            print(f"\n{i}. GUID: {item['guid']}")
            print(f"   Английские слова: {', '.join(item['words'])}")
            print(f"   Текст: {item['value']}")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
