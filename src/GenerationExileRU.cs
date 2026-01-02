using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using MelonLoader;
using Newtonsoft.Json;
using UnityEngine;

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
            MelonLogger.Msg("=== Generation Exile RU Localization ===");
            MelonLogger.Msg("Загрузка русской локализации...");

            try
            {
                LoadTranslations();
                ApplyPatches();
                
                MelonLogger.Msg($"Загружено переводов: {translations.Count}");
                MelonLogger.Msg("Русская локализация успешно инициализирована!");
            }
            catch (Exception ex)
            {
                MelonLogger.Error($"Ошибка инициализации мода: {ex}");
            }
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
        /// Применяет Harmony патчи для перехвата методов локализации
        /// </summary>
        private void ApplyPatches()
        {
            // Патчи будут применены через класс LocalizationPatch
            MelonLogger.Msg("Применение Harmony патчей...");
        }

        /// <summary>
        /// Получает перевод по GUID
        /// </summary>
        /// <param name="guid">GUID строки из Unity Localization</param>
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
