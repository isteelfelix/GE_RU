#!/usr/bin/env python3
"""
Применяет переводы из strings_for_api_translation.json в ru.json
"""

import json
import sys
from pathlib import Path

def apply_translations():
    """Применить обновленные переводы в основной файл"""
    
    # Пути к файлам
    base_dir = Path(__file__).parent.parent
    api_file = base_dir / 'work' / 'strings_for_api_translation.json'
    ru_file = base_dir / 'translations' / 'ru.json'
    
    print(f"Чтение обновлений из: {api_file}")
    print(f"Обновление файла: {ru_file}")
    
    # Загрузка обновленных переводов
    with open(api_file, 'r', encoding='utf-8') as f:
        updates = json.load(f)
    
    # Загрузка текущих переводов
    with open(ru_file, 'r', encoding='utf-8') as f:
        translations = json.load(f)
    
    # Создание словаря обновлений
    update_dict = {}
    for item in updates:
        guid = item['guid']
        translation = item['translation']
        
        # Удаляем лишние \n в конце переводов
        if translation.endswith('\\n'):
            translation = translation[:-2]
        if translation.endswith('\\t\\n'):
            translation = translation[:-4]
        if translation.endswith('\\t'):
            # Оставляем \t если он был в оригинале
            pass
            
        update_dict[guid] = translation
    
    # Применение обновлений
    updated_count = 0
    cleaned_count = 0
    
    for guid, new_translation in update_dict.items():
        if guid in translations:
            old_translation = translations[guid]
            
            # Проверяем, изменился ли перевод
            if old_translation != new_translation:
                translations[guid] = new_translation
                updated_count += 1
                print(f"  Обновлено: {guid[:20]}...")
            
            # Дополнительно проверяем и очищаем \n в основном файле
            elif old_translation.endswith('\\n'):
                cleaned = old_translation.rstrip('\\n').rstrip('\\t')
                translations[guid] = cleaned
                cleaned_count += 1
        else:
            # Новый перевод
            translations[guid] = new_translation
            updated_count += 1
            print(f"  Добавлено: {guid}")
    
    # Дополнительная очистка всех переводов от лишних \n
    for guid in translations:
        if guid not in update_dict:  # Только те, что не были обработаны выше
            translation = translations[guid]
            if translation.endswith('\\n'):
                cleaned = translation.rstrip('\\n').rstrip('\\t')
                if cleaned != translation:
                    translations[guid] = cleaned
                    cleaned_count += 1
    
    # Сохранение обновленных переводов
    with open(ru_file, 'w', encoding='utf-8') as f:
        json.dump(translations, f, ensure_ascii=False, indent=2)
    
    print(f"\n✓ Готово!")
    print(f"  - Обновлено переводов: {updated_count}")
    print(f"  - Очищено от \\n: {cleaned_count}")
    print(f"  - Всего переводов в файле: {len(translations)}")
    
    return updated_count + cleaned_count

if __name__ == '__main__':
    try:
        changes = apply_translations()
        sys.exit(0 if changes > 0 else 0)
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
