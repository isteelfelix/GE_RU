#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Парсер локализации Generation Exile - компактный формат для OpenAI API
Извлекает все строки из export/*.json без пустых полей
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict


class LocalizationEntry:
    """Запись локализации"""
    
    def __init__(self, guid: str, text: str, source_file: str, 
                 display_name: str = "", gender: Optional[str] = None):
        self.guid = guid
        self.full_guid = guid
        self.text = text
        self.source_file = source_file
        self.display_name = display_name
        self.gender = gender
        self.base_guid = self._extract_base_guid(guid)
        self.has_variables = self._detect_variables(text)
        
    def _extract_base_guid(self, guid: str) -> str:
        """Извлекает базовый GUID без суффикса пола"""
        if guid.endswith('_M') or guid.endswith('_F') or guid.endswith('_N'):
            return guid[:-2]
        return guid
    
    def _detect_variables(self, text: str) -> List[str]:
        """Определяет переменные в тексте типа <$NPC1:Fullname>"""
        pattern = r'<\$[^>]+>'
        return re.findall(pattern, text)


class LocalizationParser:
    """Парсер файлов локализации Unity"""
    
    def __init__(self, export_dir: str = 'export', output_dir: str = 'work'):
        self.export_dir = Path(export_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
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
                
                gender = None
                if guid.endswith('_M'):
                    gender = 'M'
                elif guid.endswith('_F'):
                    gender = 'F'
                elif guid.endswith('_N'):
                    gender = 'N'
                
                entry = LocalizationEntry(
                    guid=guid,
                    text=text,
                    source_file=source_file,
                    display_name=display_name,
                    gender=gender
                )
                
                entries.append(entry)
                self.stats['total_entries'] += 1
                self.stats[f'source_{source_file}'] += 1
                
                if gender:
                    self.stats[f'gender_{gender}'] += 1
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
        """Группирует записи по базовому GUID"""
        grouped = defaultdict(list)
        
        for entry in self.entries:
            grouped[entry.base_guid].append(entry)
        
        return grouped
    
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
    
    def export_by_category(self, chunk_size: int = 150) -> None:
        """Экспортирует данные по категориям с разбивкой на чанки"""
        print(f"\n📂 Создание файлов по категориям (чанки по {chunk_size} записей)...")
        
        grouped = self.group_by_base_guid()
        by_category = defaultdict(list)
        
        for base_guid, entries in grouped.items():
            main_entry = next((e for e in entries if not e.gender), entries[0])
            category = self._categorize_source(main_entry.source_file)
            
            record = {
                'guid': main_entry.base_guid,
                'text': main_entry.text,
            }
            
            # Добавляем только непустые поля
            gender_variants = {e.gender: e.text for e in entries if e.gender}
            if gender_variants:
                record['genders'] = gender_variants
            
            if main_entry.has_variables:
                record['vars'] = main_entry.has_variables
            
            by_category[category].append(record)
        
        # Сохраняем каждую категорию с разбивкой на чанки
        for category, records in sorted(by_category.items()):
            total_records = len(records)
            
            if total_records <= chunk_size:
                # Если записей мало, сохраняем в один файл
                output_path = self.output_dir / f'{category}.json'
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(records, f, ensure_ascii=False, indent=2)
                print(f"   ✅ {category}.json: {total_records} записей")
            else:
                # Разбиваем на чанки
                num_chunks = (total_records + chunk_size - 1) // chunk_size
                for i in range(0, total_records, chunk_size):
                    chunk = records[i:i + chunk_size]
                    chunk_num = i // chunk_size + 1
                    output_path = self.output_dir / f'{category}_{chunk_num:02d}.json'
                    
                    with open(output_path, 'w', encoding='utf-8') as f:
                        json.dump(chunk, f, ensure_ascii=False, indent=2)
                    
                    print(f"   ✅ {category}_{chunk_num:02d}.json: {len(chunk)} записей")
    
    def print_statistics(self) -> None:
        """Выводит статистику"""
        print("\n" + "="*60)
        print("📊 СТАТИСТИКА ПАРСИНГА")
        print("="*60)
        
        print(f"\n📝 Общая информация:")
        print(f"   Всего записей: {self.stats['total_entries']}")
        print(f"   С переменными: {self.stats.get('has_variables', 0)}")
        print(f"   Ошибок: {self.stats.get('errors', 0)}")
        
        print(f"\n👥 Гендерные варианты:")
        print(f"   Мужской (M): {self.stats.get('gender_M', 0)}")
        print(f"   Женский (F): {self.stats.get('gender_F', 0)}")
        print(f"   Нейтральный (N): {self.stats.get('gender_N', 0)}")
        
        grouped = self.group_by_base_guid()
        print(f"\n🔤 Уникальные записи:")
        print(f"   Базовых строк (без гендеров): {len(grouped)}")
        
        # Статистика по категориям
        categories = defaultdict(int)
        for entries in grouped.values():
            main_entry = next((e for e in entries if not e.gender), entries[0])
            category = self._categorize_source(main_entry.source_file)
            categories[category] += 1
        
        print(f"\n📂 По категориям:")
        for category, count in sorted(categories.items()):
            print(f"   {category}: {count} записей")


def main():
    """Основная функция"""
    print("="*60)
    print("🌍 ПАРСЕР ЛОКАЛИЗАЦИИ GENERATION EXILE")
    print("   Компактный формат для OpenAI API")
    print("="*60)
    
    parser = LocalizationParser()
    
    # Парсим все файлы
    parser.parse_all()
    
    # Экспортируем по категориям с разбивкой на чанки
    parser.export_by_category(chunk_size=150)
    
    # Статистика
    parser.print_statistics()
    
    print("\n✅ Готово! Файлы для перевода находятся в папке 'work/'")
    print("📝 Компактный формат готов для OpenAI API")
    print("💡 Начните с файла 'onboarding.json' (71 запись)")
    print("💡 Используйте tools/translate_openai.py для автоперевода")


if __name__ == '__main__':
    main()
