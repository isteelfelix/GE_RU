#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Парсер локализации Generation Exile
Извлекает все строки из export/*.json с сохранением полной информации
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict

class LocalizationEntry:
    """Запись локализации с полной информацией"""
    
    def __init__(self, guid: str, text: str, source_file: str, 
                 display_name: str = "", gender: Optional[str] = None):
        self.guid = guid  # Основной GUID (без суффикса пола)
        self.full_guid = guid  # Полный GUID (с суффиксом _M/_F/_N если есть)
        self.text = text
        self.source_file = source_file
        self.display_name = display_name
        self.gender = gender  # None, 'M', 'F', или 'N'
        self.base_guid = self._extract_base_guid(guid)
        self.has_variables = self._detect_variables(text)
        self.has_formatting = self._detect_formatting(text)
        
    def _extract_base_guid(self, guid: str) -> str:
        """Извлекает базовый GUID без суффикса пола"""
        if guid.endswith('_M') or guid.endswith('_F') or guid.endswith('_N'):
            return guid[:-2]
        return guid
    
    def _detect_variables(self, text: str) -> List[str]:
        """Определяет переменные в тексте типа <$NPC1:Fullname>"""
        pattern = r'<\$[^>]+>'
        return re.findall(pattern, text)
    
    def _detect_formatting(self, text: str) -> Dict[str, bool]:
        """Определяет форматирование в тексте"""
        return {
            'has_tabs': '\t' in text,
            'has_newlines': '\n' in text or '\r\n' in text,
            'has_style_tags': '<style=' in text,
            'trailing_space': text.endswith(' '),
            'leading_space': text.startswith(' ')
        }
    
    def to_dict(self) -> Dict:
        """Преобразует в словарь для JSON"""
        return {
            'guid': self.full_guid,
            'base_guid': self.base_guid,
            'gender': self.gender,
            'text': self.text,
            'source_file': self.source_file,
            'display_name': self.display_name,
            'has_variables': self.has_variables,
            'formatting': self.has_formatting,
            'translation': ''  # Поле для перевода (заполняется переводчиком)
        }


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
            
            source_file = filepath.stem  # Имя файла без расширения
            table_name = data.get('m_Name', 'Unknown')
            
            values_array = data.get('_values', {}).get('Array', [])
            
            for item in values_array:
                guid = item.get('_guid', '')
                text = item.get('_value', '')
                display_name = item.get('_displayName', '')
                
                if not guid or not text:
                    continue
                
                # Определяем пол по суффиксу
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
        """Группирует записи по базовому GUID (без учета пола)"""
        grouped = defaultdict(list)
        
        for entry in self.entries:
            grouped[entry.base_guid].append(entry)
        
        return grouped
    
    def export_for_translation(self, output_file: str = 'localization_data.json') -> None:
        """
        Экспортирует данные в формате для переводчиков
        Группирует гендерные варианты вместе
        """
        print("\n📝 Подготовка данных для перевода...")
        
        grouped = self.group_by_base_guid()
        output_data = []
        
        for base_guid, entries in sorted(grouped.items()):
            # Основная запись (без гендера или первая)
            main_entry = next((e for e in entries if not e.gender), entries[0])
            
            # Гендерные варианты
            gender_variants = {
                e.gender: e.text for e in entries if e.gender
            }
            
            record = {
                'id': len(output_data) + 1,
                'guid': main_entry.base_guid,
                'source_file': main_entry.source_file,
                'category': self._categorize_source(main_entry.source_file),
                'original_text': main_entry.text,
                'translation': '',  # Заполняется переводчиком
                'gender_variants': gender_variants,
                'gender_translations': {  # Заполняется переводчиком
                    'M': '' if 'M' in gender_variants else None,
                    'F': '' if 'F' in gender_variants else None,
                    'N': '' if 'N' in gender_variants else None
                },
                'context': {
                    'has_variables': main_entry.has_variables,
                    'variables': main_entry.has_variables,
                    'formatting': main_entry.has_formatting,
                    'display_name': main_entry.display_name
                },
                'notes': ''  # Для комментариев переводчика
            }
            
            # Удаляем пустые гендерные варианты
            record['gender_translations'] = {
                k: v for k, v in record['gender_translations'].items() if v is not None
            }
            
            output_data.append(record)
        
        # Сохраняем
        output_path = self.output_dir / output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Данные сохранены: {output_path}")
        print(f"   📊 Уникальных записей: {len(output_data)}")
        print(f"   📊 Всего строк (с гендерами): {len(self.entries)}")
    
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
        """Экспортирует данные по категориям (отдельные файлы)"""
        print("\n📂 Создание файлов по категориям...")
        
        grouped = self.group_by_base_guid()
        by_category = defaultdict(list)
        
        for base_guid, entries in grouped.items():
            main_entry = next((e for e in entries if not e.gender), entries[0])
            category = self._categorize_source(main_entry.source_file)
            
            gender_variants = {e.gender: e.text for e in entries if e.gender}
            
            record = {
                'guid': main_entry.base_guid,
                'source_file': main_entry.source_file,
                'original_text': main_entry.text,
                'translation': '',
                'gender_variants': gender_variants,
                'gender_translations': {
                    k: '' for k in gender_variants.keys()
                },
                'has_variables': main_entry.has_variables,
                'variables': main_entry.has_variables
            }
            
            by_category[category].append(record)
        
        # Сохраняем каждую категорию в отдельный файл
        for category, records in by_category.items():
            output_path = self.output_dir / f'{category}_translation.json'
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(records, f, ensure_ascii=False, indent=2)
            print(f"   ✅ {category}: {len(records)} записей → {output_path.name}")
    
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
    print("="*60)
    
    parser = LocalizationParser()
    
    # Парсим все файлы
    parser.parse_all()
    
    # Экспортируем единый файл для перевода
    parser.export_for_translation('localization_data.json')
    
    # Экспортируем по категориям
    parser.export_by_category()
    
    # Статистика
    parser.print_statistics()
    
    print("\n✅ Готово! Файлы для перевода находятся в папке 'work/'")
    print("📝 Начните перевод с файла 'onboarding_translation.json' (обучение)")


if __name__ == '__main__':
    main()
