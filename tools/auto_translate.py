#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Автоматический перевод Generation Exile через OpenAI API.
Использует продвинутую систему с глоссарием и прогрессом.

Запуск: python auto_translate.py
"""

import json
import os
import time
from typing import Dict, List, Optional
from pathlib import Path

try:
    from openai import OpenAI
    from dotenv import load_dotenv
except ImportError:
    print("❌ Установите зависимости:")
    print("   pip install openai python-dotenv")
    exit(1)

load_dotenv()

# ============================================================================
# НАСТРОЙКИ
# ============================================================================

API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL = "gpt-5-mini"

WORK_DIR = Path("../work")
OUTPUT_FILE = Path("../translations/ru.json")
PROGRESS_FILE = Path("progress.json")
GLOSSARY_FILE = Path("glossary.json")

BATCH_SIZE = 15
MAX_RETRIES = 3
RETRY_DELAY = 5

# ============================================================================
# УТИЛИТЫ
# ============================================================================

def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_progress():
    p = load_json(PROGRESS_FILE)
    if not p:
        p = {"file": None, "index": 0, "count": 0, "total": 0}
    return p

def save_progress(p):
    save_json(PROGRESS_FILE, p)

def load_glossary():
    return load_json(GLOSSARY_FILE)

def save_glossary(g):
    save_json(GLOSSARY_FILE, g)

def update_glossary(glossary: Dict, batch: List[Dict]):
    """Автоматически пополняет глоссарий из переводов."""
    for item in batch:
        en = item.get("text", "").strip()
        ru = item.get("ru", "").strip()
        
        if not en or not ru or len(en) > 80:
            continue
        if len(en.split()) > 4:
            continue
        if any(c in en for c in ["<", "{", "$"]):
            continue
        
        if en not in glossary:
            glossary[en] = ru

# ============================================================================
# ПЕРЕВОД
# ============================================================================

def translate_batch(client: OpenAI, batch: List[Dict], glossary: Dict, category: str) -> Optional[List[Dict]]:
    """Переводит батч через OpenAI - ПЛОСКИЙ формат (каждый GUID отдельно)."""
    
    items_text = []
    for i, item in enumerate(batch, 1):
        guid = item["guid"]
        text = item["text"]
        vars_str = ", ".join(item.get("vars", [])) or "нет"
        
        items_text.append(f'{i}. GUID: {guid}\\n   TEXT: "{text}"\\n   VARS: {vars_str}')
    
    # Глоссарий для промпта
    glossary_lines = [f'  "{k}" → "{v}"' for k, v in list(glossary.items())[-80:]]
    glossary_str = "\\n".join(glossary_lines) if glossary_lines else "Пока пуст"
    
    # Контекст категории
    cat_desc = {
        "onboarding": "Обучающие подсказки",
        "ui": "Интерфейс (кнопки, меню)",
        "storylet": "Сюжетные события и диалоги",
        "memories": "Воспоминания персонажей",
        "outcomes": "Результаты действий",
        "system": "Системные сообщения"
    }.get(category, "Игровой текст")
    
    system = f"""Ты — переводчик научно-фантастических игр (английский → русский).
Игра: Generation Exile (колония на чужой планете, выживание, драма).
Тип текста: {cat_desc}

ПРАВИЛА:
1. Сохраняй ВСЕ теги и переменные: <$NPC1:Fullname>, <style=...>, \\t, \\n
2. Используй глоссарий для единообразия
3. Стиль: литературный русский, официальный тон колонии
4. НФ термины переводи устоявшимися вариантами

ВАЖНО О ГЕНДЕРАХ:
- Некоторые GUID имеют суффиксы _M, _F, _N, _MM, _FM, _FF и т.д.
- Переводи каждый GUID НЕЗАВИСИМО, учитывая контекст:
  - _M, _MM, _FM, _NM = мужской род (он, его, ему)
  - _F, _MF, _FF, _NF = женский род (она, её, ей)
  - _N, _MN, _FN, _NN = нейтральный род (они, их, им)
- Сохраняй согласованность рода во всем предложении

Ответ: JSON {{"translations": [{{"guid": "...", "ru": "..."}}, ...]}}"""

    user = f"""Переведи {len(batch)} записей:

{chr(10).join(items_text)}

ГЛОССАРИЙ:
{glossary_str}

Верни JSON с ключом "translations"!"""

    for attempt in range(MAX_RETRIES):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}
                ],
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content or "{}")
            
            # Извлекаем массив переводов
            translations = None
            if isinstance(result, list):
                translations = result
            elif isinstance(result, dict):
                for key in ["translations", "result", "array", "items"]:
                    if key in result and isinstance(result[key], list):
                        translations = result[key]
                        break
            
            if not translations:
                print(f"  ⚠️ Пустой ответ")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY)
                    continue
                return None
            
            print(f"  ✓ Получено {len(translations)} переводов")
            return translations
            
        except Exception as e:
            print(f"  ❌ Ошибка ({attempt + 1}/{MAX_RETRIES}): {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
    
    return None

# ============================================================================
# ОБРАБОТКА ФАЙЛОВ
# ============================================================================

def process_file(client: OpenAI, filepath: Path, progress: Dict, glossary: Dict, output: Dict):
    """Переводит один файл."""
    
    print(f"\n{'='*80}")
    print(f"📄 {filepath.name}")
    print(f"{'='*80}")
    
    data = load_json(filepath)
    if not isinstance(data, list):
        print("❌ Неверный формат")
        return
    
    category = filepath.stem
    
    # Начинаем с сохранённой позиции
    start = 0
    if progress.get("file") == filepath.name:
        start = progress.get("index", 0)
    
    remaining = data[start:]
    if not remaining:
        print("✓ Уже переведён")
        return
    
    print(f"📝 К переводу: {len(remaining)}")
    
    batches = [remaining[i:i+BATCH_SIZE] for i in range(0, len(remaining), BATCH_SIZE)]
    
    for batch_idx, batch in enumerate(batches, 1):
        current = start + (batch_idx - 1) * BATCH_SIZE
        
        print(f"\n📦 Батч {batch_idx}/{len(batches)} | {current + 1}-{current + len(batch)}")
        print("🔄 Перевод...")
        
        translations = translate_batch(client, batch, glossary, category)
        
        if not translations:
            print("❌ Не удалось перевести")
            progress["file"] = filepath.name
            progress["index"] = current
            save_progress(progress)
            raise Exception("Ошибка перевода")
        
        # Применяем переводы - ПЛОСКИЙ формат (каждый GUID отдельно)
        for item, trans in zip(batch, translations):
            guid = item["guid"]
            ru = trans.get("ru", "")
            
            if not ru:
                print(f"  ⚠️ Пустой перевод: {guid}")
                continue
            
            # Просто сохраняем GUID → перевод (без обработки genders)
            output[guid] = ru
        
        # Обновляем глоссарий
        update_glossary(glossary, [
            {"text": i["text"], "ru": t.get("ru", "")}
            for i, t in zip(batch, translations)
        ])
        
        # Показываем примеры
        for item, trans in zip(batch[:2], translations[:2]):
            en = item["text"][:50]
            ru = trans.get("ru", "")[:50]
            print(f'  • "{en}..." → "{ru}..."')
        
        # Сохраняем
        progress["file"] = filepath.name
        progress["index"] = current + len(batch)
        progress["count"] = progress.get("count", 0) + len(batch)
        save_progress(progress)
        save_glossary(glossary)
        save_json(OUTPUT_FILE, output)
        
        time.sleep(1)
    
    print(f"\n✅ {filepath.name} завершён")

# ============================================================================
# MAIN
# ============================================================================

def main():
    print("="*80)
    print("🚀 GENERATION EXILE - AUTO TRANSLATION")
    print("="*80)
    print()
    
    if not API_KEY:
        print("❌ Установите OPENAI_API_KEY в tools/.env")
        return
    
    client = OpenAI(api_key=API_KEY)
    progress = load_progress()
    glossary = load_glossary()
    output = load_json(OUTPUT_FILE)
    if not isinstance(output, dict):
        output = {}
    
    print(f"✓ Модель: {MODEL}")
    print(f"✓ Батч: {BATCH_SIZE}")
    print(f"✓ Глоссарий: {len(glossary)} терминов")
    print(f"✓ Переводов: {len(output)}")
    print()
    
    files = sorted(WORK_DIR.glob("*.json"))
    if not files:
        print("❌ Нет файлов в work/")
        return
    
    print(f"📁 Файлов: {len(files)}")
    for f in files:
        print(f"   • {f.name}")
    print()
    
    # Подсчёт
    total = sum(len(load_json(f)) for f in files if isinstance(load_json(f), list))
    progress["total"] = total
    print(f"📊 Всего записей: {total}")
    print()
    
    try:
        for filepath in files:
            process_file(client, filepath, progress, glossary, output)
        
        print()
        print("="*80)
        print("✅ ГОТОВО!")
        print("="*80)
        print(f"📊 Переведено: {progress.get('count', 0)}")
        print(f"📊 Глоссарий: {len(glossary)} терминов")
        print(f"📊 Файл: {OUTPUT_FILE}")
        print()
        
    except KeyboardInterrupt:
        print("\n⚠️ Прервано")
        print("💾 Прогресс сохранён")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        raise

if __name__ == "__main__":
    main()
