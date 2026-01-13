#!/usr/bin/env python3
"""
Извлекает все строки со словом 'sprite' из переводов
"""

import json
import sys
from pathlib import Path

def extract_sprite_strings():
    """Извлечь строки со словом sprite"""
    
    base_dir = Path(__file__).parent.parent
    ru_file = base_dir / 'translations' / 'ru.json'
    export_dir = base_dir / 'export'
    output_file = base_dir / 'work' / 'strings_with_sprite.json'
    
    print(f"Чтение переводов из: {ru_file}")
    
    # Загрузка русских переводов
    with open(ru_file, 'r', encoding='utf-8') as f:
        translations = json.load(f)
    
    # Поиск строк со словом sprite (case-insensitive)
    sprite_strings = []
    
    for guid, translation in translations.items():
        if 'sprite' in translation.lower():
            # Ищем оригинал в export файлах
            original = find_original(guid, export_dir)
            
            sprite_strings.append({
                'guid': guid,
                'original': original,
                'translation': translation
            })
    
    print(f"Найдено строк со 'sprite': {len(sprite_strings)}")
    
    # Создание директории work если не существует
    output_file.parent.mkdir(exist_ok=True)
    
    # Сохранение результата
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(sprite_strings, f, ensure_ascii=False, indent=2)
    
    print(f"✓ Результат сохранён: {output_file}")
    
    # Вывод примеров
    print("\nПримеры найденных строк:")
    for item in sprite_strings[:5]:
        print(f"  {item['guid'][:20]}...: {item['translation'][:60]}...")
    
    return len(sprite_strings)

def find_original(guid, export_dir):
    """Найти оригинальный текст по GUID в export файлах"""
    
    # Кэш для загруженных файлов
    if not hasattr(find_original, 'cache'):
        find_original.cache = {}
    
    # Сначала проверяем основные файлы
    for json_file in export_dir.glob('*.json'):
        if json_file.name not in find_original.cache:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    find_original.cache[json_file.name] = data
            except:
                continue
        
        data = find_original.cache[json_file.name]
        
        # Поиск в структуре _values.Array
        if '_values' in data and 'Array' in data['_values']:
            for entry in data['_values']['Array']:
                if entry.get('_guid') == guid:
                    return entry.get('_value', '')
    
    return ''

if __name__ == '__main__':
    try:
        count = extract_sprite_strings()
        sys.exit(0)
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
