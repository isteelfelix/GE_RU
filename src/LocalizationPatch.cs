using System;
using HarmonyLib;
using System.Reflection;

namespace GenerationExileRU
{
    /// <summary>
    /// Harmony патчи для системы локализации Generation Exile
    /// Патчим LocalizedStringValueTable - самый низкий уровень, откуда все компоненты получают строки
    /// </summary>
    [HarmonyPatch]
    public static class LocalizationPatch
    {
        /// <summary>
        /// Патч для LocalizedStringValueTable.TryGetValue
        /// Этот метод вызывается всеми UI компонентами для получения локализованного текста
        /// </summary>
        [HarmonyPatch]
        public static class TryGetValuePatch
        {
            static MethodBase TargetMethod()
            {
                var type = AccessTools.TypeByName("Sonderlust.Utilities.LocalizedStringValueTable");
                return AccessTools.Method(type, "TryGetValue", new Type[] { typeof(string), typeof(string).MakeByRefType() });
            }

            [HarmonyPrefix]
            static bool Prefix(string guid, ref string value, ref bool __result)
            {
                if (string.IsNullOrEmpty(guid))
                    return true;

                var translation = GenerationExileRUMod.GetTranslation(guid, null);
                if (translation != null)
                {
                    value = translation;
                    __result = true;
                    return false; // Пропускаем оригинальный метод
                }

                return true; // Нет перевода - используем оригинальный метод
            }
        }

        /// <summary>
        /// Патч для LocalizedStringValueTable.GetValue
        /// Альтернативный метод получения строк из таблицы локализации
        /// </summary>
        [HarmonyPatch]
        public static class GetValuePatch
        {
            static MethodBase TargetMethod()
            {
                var type = AccessTools.TypeByName("Sonderlust.Utilities.LocalizedStringValueTable");
                return AccessTools.Method(type, "GetValue", new Type[] { typeof(string) });
            }

            [HarmonyPrefix]
            static bool Prefix(string guid, ref string __result)
            {
                if (string.IsNullOrEmpty(guid))
                    return true;

                var translation = GenerationExileRUMod.GetTranslation(guid, null);
                if (translation != null)
                {
                    __result = translation;
                    return false; // Пропускаем оригинальный метод
                }

                return true; // Нет перевода - используем оригинальный метод
            }
        }
    }
}
