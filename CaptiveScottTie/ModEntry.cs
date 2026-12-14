using HarmonyLib;
using Railroader.Modding;
using UnityEngine;

namespace CaptiveScottTie
{
    // Entry point for Railroader's built-in mod loader (0.6+). The spurs, captive industry,
    // access road, stock buildings and Sylva Interchange creosote supplier come from Data/Map.json
    // (merged by Scripts/Data.rl); this DLL prices creosote, sets the captive tie labor charge on
    // TO2, and places the procedural tie piles and wheel loader in the yard.
    public sealed class ModEntry : IModEntryPoint, IWorldLifecycle
    {
        internal static IModLogger Log;
        internal static string Dir;
        private const string HarmonyId = "jamesplotts.captivescotttie";
        private Harmony _harmony;
        private static GameObject _host;

        public void OnModLoad(IModContext context)
        {
            Log = context.Log;
            Dir = context.ModDirectory;
            _harmony = new Harmony(HarmonyId);
            _harmony.PatchAll(typeof(ModEntry).Assembly);
            Billing.EnsureCreosotePrice();
        }

        public void OnModUnload()
        {
            OnWorldUnload();
            _harmony?.UnpatchAll(HarmonyId);
            _harmony = null;
            Log = null;
        }

        public void OnWorldLoad()
        {
            Billing.EnsureCreosotePrice();
            if (_host != null)
                return;
            _host = new GameObject("CaptiveScottTie");
            Object.DontDestroyOnLoad(_host);
            _host.AddComponent<YardScenery>();
        }

        public void OnWorldUnload()
        {
            if (_host != null)
                Object.Destroy(_host);
            _host = null;
        }
    }
}
