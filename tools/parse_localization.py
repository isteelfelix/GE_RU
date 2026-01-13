#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Парсер локализации Generation Exile - ПЛОСКИЙ формат
Каждый GUID (включая _MM, _FM, _FF и т.д.) = отдельная запись
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict


class LocalizationEntry:
    """Запись локализации"""
    
    def __init__(self, guid: str, text: str, source_file: str, display_name: str = ""):
        self.guid = guid  # Полный GUID со всеми суффиксами
        self.text = text
        self.source_file = source_file
        self.display_name = display_name
        self.has_variables = self._detect_variables(text)
    
    def _detect_variables(self, text: str) -> List[str]:
        """Определяет переменные в тексте типа <$NPC1:Fullname>"""
        pattern = r'<\$[^>]+>'
        return re.findall(pattern, text)


class LocalizationParser:
    """Парсер файлов локализации Unity"""
    
    def __init__(self, export_dir: str = '../export', output_dir: str = '../work'):
        self.export_dir = Path(export_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        
        self.entries: List[LocalizationEntry] = []
        self.stats = defaultdict(int)
        
    def parse_file(self, filepath: Path) -> List[LocalizationEntry]:
        """Парсит один JSON файл локализации"""
        entries = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            source_file = filepath.stem
            values_array = data.get('_values', {}).get('Array', [])
            
            for item in values_array:
                guid = item.get('_guid', '')
                text = item.get('_value', '')
                display_name = item.get('_displayName', '')
                
                if not guid or not text:
                    continue
                
                entry = LocalizationEntry(
                    guid=guid,
                    text=text,
                    source_file=source_file,
                    display_name=display_name
                )
                
                entries.append(entry)
                self.stats['total_entries'] += 1
                self.stats[f'source_{source_file}'] += 1
                
                if entry.has_variables:
                    self.stats['has_variables'] += 1
                    
        except Exception as e:
            print(f"❌ Ошибка парсинга {filepath.name}: {e}")
            self.stats['errors'] += 1
            
        return entries
    
    def parse_all(self) -> None:
        """Парсит все JSON файлы в папке export/"""
        print("🔍 Поиск файлов локализации...")
        
        json_files = list(self.export_dir.glob('*.json'))
        print(f"Найдено файлов: {len(json_files)}")
        
        for filepath in sorted(json_files):
            print(f"📄 Обработка: {filepath.name}")
            entries = self.parse_file(filepath)
            self.entries.extend(entries)
            print(f"   ✅ Извлечено записей: {len(entries)}")
        
        print(f"\n✅ Всего обработано: {len(self.entries)} записей из {len(json_files)} файлов")
    
    def group_by_base_guid(self) -> Dict[str, List[LocalizationEntry]]:
        """УДАЛЕНО - теперь не группируем, плоский список"""
        pass
    
    def _categorize_source(self, source_file: str) -> str:
        """Категоризирует файл по типу контента"""
        if 'Storylet_' in source_file:
            return 'storylet'
        elif 'LocalizedStringTable' in source_file:
            return 'ui'
        elif 'OnboardingMessages' in source_file:
            return 'onboarding'
        elif 'Memories' in source_file:
            return 'memories'
        elif 'Outcome' in source_file:
            return 'outcomes'
        else:
            return 'system'
    
    def export_by_category(self) -> None:
        """Экспортирует данные по категориям - ПЛОСКИЙ формат"""
        print(f"\n📂 Создание файлов по категориям (плоский формат)...")
        
        by_category = defaultdict(list)
        
        for entry in self.entries:
            category = self._categorize_source(entry.source_file)
            
            # Каждый GUID (включая _MM, _FM и т.д.) - отдельная запись
            record = {
                'guid': entry.guid,  # Полный GUID
                'text': entry.text,
            }
            
            # Добавляем переменные только если есть
            if entry.has_variables:
                record['vars'] = entry.has_variables
            
            by_category[category].append(record)
        
        # Сохраняем каждую категорию в один файл
        for category, records in sorted(by_category.items()):
            output_path = self.output_dir / f'{category}.json'
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(records, f, ensure_ascii=False, indent=2)
            print(f"   ✅ {category}.json: {len(records)} записей")
    
    def print_statistics(self) -> None:
        """Выводит статистику"""
        print("\n" + "="*60)
        print("📊 СТАТИСТИКА ПАРСИНГА")
        print("="*60)
        
        print(f"\n📝 Общая информация:")
        print(f"   Всего записей (включая все гендерные варианты): {self.stats['total_entries']}")
        print(f"   С переменными: {self.stats.get('has_variables', 0)}")
        print(f"   Ошибок: {self.stats.get('errors', 0)}")


def main():
    """Основная функция"""
    print("="*60)
    print("🌍 ПАРСЕР ЛОКАЛИЗАЦИИ GENERATION EXILE")
    print("   Компактный формат для OpenAI API")
    print("="*60)
    
    parser = LocalizationParser()
    
    # Парсим все файлы
    parser.parse_all()
    
    # Экспортируем по категориям (один файл на категорию)
    parser.export_by_category()
    
    # Статистика
    parser.print_statistics()
    
    print("\n✅ Готово! Файлы для перевода находятся в папке 'work/'")
    print("📝 Компактный формат готов для OpenAI API")
    print("💡 Начните с файла 'onboarding.json' (самый маленький)")
    print("💡 Используйте tools/translate_openai.py для автоперевода")
    print("💡 API автоматически разобьет файлы на батчи")


if __name__ == '__main__':
    main()
