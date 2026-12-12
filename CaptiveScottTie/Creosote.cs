using System;
using HarmonyLib;
using Model.Ops;
using Model.Ops.Definition;

namespace CaptiveScottTie
{
    // Captive ties are treated with the Scott Tie Plant's own creosote. Our formula takes creosote
    // at the plant's ratio (17,500 gal per 1,500,000 lb of ties), and before it runs we draw a little
    // from the plant's tank (C1) into ours. The plant orders tank cars as its tank runs down, so it
    // simply orders a bit more; if the tank is dry, captive tie making stops until creosote arrives.
    [HarmonyPatch(typeof(FormulaicIndustryComponent), nameof(FormulaicIndustryComponent.Service))]
    internal static class CreosotePatch
    {
        internal const string PlantId = "sylva-ties";
        private const string LoadId = "rr/creosote";
        private const float Keep = 300f;      // gallons held on our side, a few hours' worth
        private const float Cap = 1000f;

        private static Load _load;

        private static void Prefix(FormulaicIndustryComponent __instance, IIndustryContext ctx)
        {
            if (!Billing.IsOurs(__instance))
                return;
            try
            {
                _load = _load ?? CarLoadLibrary.GetLoad(LoadId);
                Industry plant = OpsController.Shared?.IndustryForId(PlantId);
                if (_load == null || plant?.Storage == null)
                    return;
                float have = ctx.QuantityInStorage(_load);
                if (have >= Keep)
                    return;
                float got = plant.Storage.RemoveFromStorage(_load, Keep - have);
                if (got > 0f)
                    ctx.AddToStorage(_load, got, Cap);
            }
            catch (Exception e)
            {
                ModEntry.Log?.Warning("Captive Scott Tie: couldn't draw creosote from the plant: " + e.Message);
            }
        }
    }
}
