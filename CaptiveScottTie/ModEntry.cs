using HarmonyLib;
using Railroader.Modding;

namespace CaptiveScottTie
{
    // Entry point for Railroader's built-in mod loader (0.6+). The spurs, captive industry and
    // Sylva Interchange creosote supplier come from Data/Map.json (merged by Scripts/Data.rl);
    // this DLL prices creosote at the interchange and sets the captive tie labor charge on TO2.
    public sealed class ModEntry : IModEntryPoint
    {
        internal static IModLogger Log;
        private const string HarmonyId = "jamesplotts.captivescotttie";
        private Harmony _harmony;

        public void OnModLoad(IModContext context)
        {
            Log = context.Log;
            _harmony = new Harmony(HarmonyId);
            _harmony.PatchAll(typeof(ModEntry).Assembly);
        }

        public void OnModUnload()
        {
            _harmony?.UnpatchAll(HarmonyId);
            _harmony = null;
            Log = null;
        }
    }
}
