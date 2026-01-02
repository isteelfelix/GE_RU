using System;
using HarmonyLib;
using MelonLoader;
using UnityEngine.Localization.Tables;
using UnityEngine.Localization;

namespace GenerationExileRU
{
    /// <summary>
    /// Harmony патчи для перехвата Unity Localization System
    /// </summary>
    [HarmonyPatch]
    public static class LocalizationPatch
    {
        /// <summary>
        /// Патч для метода GetLocalizedString в StringTable
        /// Перехватывает получение локализованной строки и заменяет на русскую
        /// </summary>
        [HarmonyPatch(typeof(StringTable), "GetEntry", typeof(string))]
        [HarmonyPostfix]
        public static void StringTable_GetEntry_Postfix(string key, ref StringTableEntry __result)
        {
            try
            {
                if (__result != null && !string.IsNullOrEmpty(__result.Key))
                {
                    // Получаем GUID записи
                    string guid = __result.Key;
                    
                    // Пытаемся найти перевод
                    string translation = GenerationExileRUMod.GetTranslation(guid, null);
                    
                    if (translation != null)
                    {
                        // Заменяем значение на русский перевод
                        __result.Value = translation;
                        
                        #if DEBUG
                        MelonLogger.Msg($"[Patch] {guid} -> {translation}");
                        #endif
                    }
                }
            }
            catch (Exception ex)
            {
                MelonLogger.Warning($"Ошибка в StringTable_GetEntry_Postfix: {ex.Message}");
            }
        }

        /// <summary>
        /// Патч для LocalizedString.GetLocalizedString()
        /// Перехватывает получение локализованной строки напрямую
        /// </summary>
        [HarmonyPatch(typeof(LocalizedString), "GetLocalizedString")]
        [HarmonyPostfix]
        public static void LocalizedString_GetLocalizedString_Postfix(ref string __result, LocalizedString __instance)
        {
            try
            {
                if (__instance != null && __instance.TableReference != null)
                {
                    // Получаем ключ/GUID из LocalizedString
                    string key = __instance.TableEntryReference.Key;
                    
                    if (!string.IsNullOrEmpty(key))
                    {
                        string translation = GenerationExileRUMod.GetTranslation(key, null);
                        
                        if (translation != null)
                        {
                            __result = translation;
                            
                            #if DEBUG
                            MelonLogger.Msg($"[LocalizedString] {key} -> {translation}");
                            #endif
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                MelonLogger.Warning($"Ошибка в LocalizedString_GetLocalizedString_Postfix: {ex.Message}");
            }
        }

        /// <summary>
        /// Патч для получения значения из StringTableEntry
        /// </summary>
        [HarmonyPatch(typeof(StringTableEntry), "get_Value")]
        [HarmonyPostfix]
        public static void StringTableEntry_Value_Postfix(ref string __result, StringTableEntry __instance)
        {
            try
            {
                if (__instance != null && !string.IsNullOrEmpty(__instance.Key))
                {
                    string translation = GenerationExileRUMod.GetTranslation(__instance.Key, null);
                    
                    if (translation != null)
                    {
                        __result = translation;
                    }
                }
            }
            catch (Exception ex)
            {
                MelonLogger.Warning($"Ошибка в StringTableEntry_Value_Postfix: {ex.Message}");
            }
        }
    }
}
