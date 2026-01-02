using System;
using HarmonyLib;
using MelonLoader;

namespace GenerationExileRU
{
    /// <summary>
    /// Harmony патчи для системы локализации Generation Exile
    /// Патчит класс Sonderlust.Utilities.LocalizationUtility
    /// </summary>
    [HarmonyPatch]
    public static class LocalizationPatch
    {
        /// <summary>
        /// Патч для метода LocalizationUtility.GetValue(string guid)
        /// Перехватывает получение локализованной строки и заменяет на русскую
        /// </summary>
        [HarmonyPatch("Sonderlust.Utilities.LocalizationUtility", "GetValue")]
        [HarmonyPrefix]
        public static bool GetValue_Prefix(string guid, ref string __result)
        {
            try
            {
                // Проверяем, есть ли перевод для этого GUID
                string translation = GenerationExileRUMod.GetTranslation(guid, null);
                
                if (translation != null)
                {
                    // Нашли перевод - возвращаем его и пропускаем оригинальный метод
                    __result = translation;
                    
                    #if DEBUG
                    MelonLogger.Msg($"[Патч] {guid} -> {translation}");
                    #endif
                    
                    return false; // Пропускаем оригинальный метод
                }
            }
            catch (Exception ex)
            {
                MelonLogger.Warning($"Ошибка в GetValue_Prefix: {ex.Message}");
            }
            
            // Перевода нет - пропускаем в оригинальный метод игры
            return true;
        }
    }
}
