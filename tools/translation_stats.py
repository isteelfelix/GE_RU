#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Print translation coverage for Generation Exile localization exports."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = ROOT / "export"
TRANSLATIONS_FILE = ROOT / "translations" / "ru.json"

CATEGORY_ORDER = ["Onboarding", "UI", "Storylets", "Outcomes", "Memories", "System"]


def category_for(filename: str) -> str:
    if "OnboardingMessages" in filename:
        return "Onboarding"
    if "LocalizedStringTable" in filename:
        return "UI"
    if "Storylet" in filename or "StoryData" in filename:
        return "Storylets"
    if "OutcomeDictionary" in filename:
        return "Outcomes"
    if "Memories" in filename:
        return "Memories"
    return "System"


def load_source_guids() -> tuple[dict[str, set[str]], dict[str, list[str]]]:
    by_category: dict[str, set[str]] = defaultdict(set)
    locations: dict[str, list[str]] = defaultdict(list)

    for path in sorted(EXPORT_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        entries = data.get("_values", {}).get("Array", [])
        category = category_for(path.name)

        for item in entries:
            guid = item.get("_guid")
            text = item.get("_value")
            if not guid or not text:
                continue
            by_category[category].add(guid)
            locations[guid].append(path.name)

    return by_category, locations


def load_translation_guids() -> set[str]:
    data = json.loads(TRANSLATIONS_FILE.read_text(encoding="utf-8"))
    return {key for key in data if not key.startswith("_")}


def main() -> int:
    by_category, locations = load_source_guids()
    translated = load_translation_guids()
    all_source = set().union(*by_category.values()) if by_category else set()

    print("# Translation coverage")
    print()
    print("| Category | Translated | Total | Coverage |")
    print("|---|---:|---:|---:|")

    for category in CATEGORY_ORDER:
        guids = by_category.get(category, set())
        done = len(guids.intersection(translated))
        total = len(guids)
        coverage = (done / total * 100) if total else 100.0
        print(f"| {category} | {done:,} | {total:,} | {coverage:.1f}% |")

    missing = all_source.difference(translated)
    extra = translated.difference(all_source)
    duplicate_exports = {guid: files for guid, files in locations.items() if len(files) > 1}

    print()
    print(f"Source unique GUIDs: {len(all_source):,}")
    print(f"Translation keys: {len(translated):,}")
    print(f"Missing translations: {len(missing):,}")
    print(f"Extra translation keys: {len(extra):,}")
    print(f"Duplicate GUIDs in exports: {len(duplicate_exports):,}")

    if duplicate_exports:
        print("\nDuplicate export GUIDs:")
        for guid, files in sorted(duplicate_exports.items()):
            print(f"- {guid}: {', '.join(files)}")

    if missing:
        print("\nFirst missing GUIDs:")
        for guid in sorted(missing)[:20]:
            print(f"- {guid}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
