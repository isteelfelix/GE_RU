using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using MelonLoader;
using Newtonsoft.Json;

namespace GenerationExileRU
{
    /// <summary>
    /// Главный класс мода локализации для Generation Exile
    /// </summary>
    public class GenerationExileRUMod : MelonMod
    {
        // Словарь с переводами: GUID -> русский текст
        private static Dictionary<string, string> translations;

        public override void OnInitializeMelon()
        {
            MelonLogger.Msg("===================================");
            MelonLogger.Msg("Русская локализация Generation Exile");
            MelonLogger.Msg("===================================");
            
            LoadTranslations();
            ApplyPatches();
            
            if (translations != null && translations.Count > 0)
            {
                MelonLogger.Msg($"✅ Загружено переводов: {translations.Count}");
                MelonLogger.Msg("✅ Harmony патчи применены успешно");
                MelonLogger.Msg("Мод загружен успешно!");
            }
            else
            {
                MelonLogger.Warning("⚠ Переводы не загружены. Проверьте наличие ru.json в папке Mods.");
            }
        }

        /// <summary>
        /// Применяет Harmony патчи для перехвата методов локализации
        /// </summary>
        private void ApplyPatches()
        {
            MelonLogger.Msg("Применение Harmony патчей...");
            // Патчи применяются автоматически через атрибут [HarmonyPatch]
        }

        /// <summary>
        /// Загружает переводы из внешнего файла ru.json в папке Mods
        /// </summary>
        private void LoadTranslations()
        {
            translations = new Dictionary<string, string>();

            try
            {
                // Путь к ru.json в папке Mods (рядом с DLL мода)
                string modsFolder = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
                string translationFile = Path.Combine(modsFolder, "ru.json");

                MelonLogger.Msg($"Поиск файла переводов: {translationFile}");

                if (!File.Exists(translationFile))
                {
                    MelonLogger.Warning($"Файл переводов не найден: {translationFile}");
                    MelonLogger.Warning("Создайте файл ru.json в папке Mods с переводами.");
                    return;
                }

                string json = File.ReadAllText(translationFile);
                translations = JsonConvert.DeserializeObject<Dictionary<string, string>>(json);

                if (translations == null)
                {
                    translations = new Dictionary<string, string>();
                    MelonLogger.Warning("ru.json пустой или неверный формат.");
                }
                else
                {
                    MelonLogger.Msg($"Загружен файл: {translationFile}");
                }
            }
            catch (Exception ex)
            {
                MelonLogger.Error($"Ошибка загрузки ru.json: {ex.Message}");
                translations = new Dictionary<string, string>();
            }
        }

        /// <summary>
        /// Получает перевод по GUID
        /// </summary>
        /// <param name="guid">GUID строки из системы локализации</param>
        /// <param name="fallback">Значение по умолчанию, если перевод не найден</param>
        /// <returns>Русский перевод или fallback</returns>
        public static string GetTranslation(string guid, string fallback = null)
        {
            if (translations == null)
                return fallback;

            if (translations.TryGetValue(guid, out string translation))
            {
                return translation;
            }

            return fallback;
        }

        /// <summary>
        /// Получает перевод с учетом гендерного варианта
        /// </summary>
        /// <param name="guid">Базовый GUID</param>
        /// <param name="gender">Род: M, F, N</param>
        /// <param name="fallback">Значение по умолчанию</param>
        /// <returns>Русский перевод с учетом рода</returns>
        public static string GetTranslationWithGender(string guid, string gender, string fallback = null)
        {
            if (string.IsNullOrEmpty(gender))
                return GetTranslation(guid, fallback);

            // Пытаемся найти гендерный вариант
            string genderedGuid = $"{guid}_{gender.ToUpper()}";
            string genderedTranslation = GetTranslation(genderedGuid, null);
            
            if (genderedTranslation != null)
                return genderedTranslation;

            // Если гендерный вариант не найден, возвращаем базовый
            return GetTranslation(guid, fallback);
        }
    }
}
