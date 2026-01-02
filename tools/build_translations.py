#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Сборщик ru.json из переведенных данных
Объединяет переводы и создает финальный ru.json для мода
"""

import json
from pathlib import Path
from typing import Dict


class TranslationBuilder:
    """Сборщик финального ru.json из переведенных файлов"""
    
    def __init__(self, work_dir: str = 'work', output_dir: str = 'translations'):
        self.work_dir = Path(work_dir)
        self.output_dir = Path(output_dir)
        self.translations: Dict[str, str] = {}
        self.stats = {
            'total_entries': 0,
            'translated': 0,
            'untranslated': 0,
            'gender_variants': 0
        }
    
    def load_translation_file(self, filepath: Path) -> None:
        """Загружает один файл с переводами (компактный формат)"""
        print(f"📄 Загрузка: {filepath.name}")
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            file_translated = 0
            file_total = 0
            
            for record in data:
                file_total += 1
                
                guid = record['guid']
                
                # Русский перевод
                translation = record.get('ru', '').strip()
                
                if translation:
                    self.translations[guid] = translation
                    file_translated += 1
                    self.stats['translated'] += 1
                else:
                    self.stats['untranslated'] += 1
                
                # Гендерные варианты
                ru_genders = record.get('ru_genders', {})
                for gender, gender_text in ru_genders.items():
                    if isinstance(gender_text, str) and gender_text.strip():
                        full_guid = f"{guid}_{gender}"
                        self.translations[full_guid] = gender_text.strip()
                        file_translated += 1
                        self.stats['gender_variants'] += 1
                
                self.stats['total_entries'] += 1
            
            print(f"   ✅ Переведено: {file_translated}/{file_total}")
            
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")
    
    def load_all_translations(self) -> None:
        """Загружает все файлы переводов из work/"""
        print("\n🔍 Поиск файлов переводов...")
        
        # Ищем переведенные файлы (translated_*.json) или обычные (*.json)
        translated_files = list(self.work_dir.glob('translated_*.json'))
        if not translated_files:
            # Если нет переведенных, берем обычные
            translated_files = list(self.work_dir.glob('*.json'))
        
        if not translated_files:
            print("⚠️ Файлы переводов не найдены в папке work/")
            return
        
        print(f"Найдено файлов: {len(translated_files)}\n")
        
        for filepath in sorted(translated_files):
            self.load_translation_file(filepath)
    
    def load_main_file(self) -> None:
        """Загружает основной файл localization_data.json"""
        main_file = self.work_dir / 'localization_data.json'
        
        if main_file.exists():
            print("\n📄 Загрузка основного файла: localization_data.json")
            self.load_translation_file(main_file)
    
    def build_ru_json(self, output_file: str = 'ru.json') -> None:
        """Создает финальный ru.json"""
        if not self.translations:
            print("\n⚠️ Нет переводов для сборки!")
            return
        
        output_path = self.output_dir / output_file
        
        # Добавляем метаданные
        output_data = {
            '_comment': 'Файл русской локализации для Generation Exile',
            '_format': 'GUID из Unity Localization -> русский перевод',
            '_stats': {
                'total_translations': len(self.translations),
                'base_entries': self.stats['translated'],
                'gender_variants': self.stats['gender_variants']
            }
        }
        
        # Добавляем переводы (сортируем для читаемости)
        output_data.update(sorted(self.translations.items()))
        
        # Сохраняем
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ Создан файл: {output_path}")
        print(f"   📊 Всего переводов: {len(self.translations)}")
    
    def validate_translations(self) -> None:
        """Проверяет переводы на базовые ошибки"""
        print("\n🔍 Проверка переводов...")
        
        warnings = []
        
        for guid, translation in self.translations.items():
            # Проверка на пустые строки
            if not translation.strip():
                warnings.append(f"⚠️ Пустой перевод: {guid}")
            
            # Проверка на кавычки (возможные проблемы с JSON)
            if '\\' in translation and '\\t' not in translation:
                warnings.append(f"⚠️ Возможны проблемы с экранированием: {guid}")
        
        if warnings:
            print(f"⚠️ Найдено предупреждений: {len(warnings)}")
            for warning in warnings[:10]:  # Показываем первые 10
                print(f"   {warning}")
            if len(warnings) > 10:
                print(f"   ... и еще {len(warnings) - 10}")
        else:
            print("✅ Проблем не обнаружено")
    
    def print_statistics(self) -> None:
        """Выводит статистику"""
        print("\n" + "="*60)
        print("📊 СТАТИСТИКА СБОРКИ")
        print("="*60)
        
        total = self.stats['total_entries']
        translated = self.stats['translated']
        untranslated = self.stats['untranslated']
        gender = self.stats['gender_variants']
        
        print(f"\n📝 Обработано записей: {total}")
        print(f"   ✅ Переведено: {translated}")
        print(f"   ⏳ Не переведено: {untranslated}")
        print(f"   👥 Гендерных вариантов: {gender}")
        
        if total > 0:
            percentage = (translated / total) * 100
            print(f"\n📈 Прогресс перевода: {percentage:.1f}%")
        
        print(f"\n📦 Итого в ru.json: {len(self.translations)} переводов")


def main():
    """Основная функция"""
    print("="*60)
    print("🔨 СБОРЩИК ru.json ДЛЯ GENERATION EXILE")
    print("="*60)
    
    builder = TranslationBuilder()
    
    # Загружаем переводы из файлов по категориям
    builder.load_all_translations()
    
    # Или загружаем из основного файла
    # builder.load_main_file()
    
    # Проверяем переводы
    builder.validate_translations()
    
    # Создаем ru.json
    builder.build_ru_json()
    
    # Статистика
    builder.print_statistics()
    
    print("\n✅ Готово! Файл ru.json создан в папке 'translations/'")
    print("📋 Скопируйте его в D:\\Steam\\steamapps\\common\\GenerationExile\\Mods\\")


if __name__ == '__main__':
    main()
