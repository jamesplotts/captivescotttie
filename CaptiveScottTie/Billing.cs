using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using Model.Ops;
using Model.Ops.AutoDestinations;
using Model.Ops.Definition;
using UnityEngine;

namespace CaptiveScottTie
{
    // Pricing for Captive Scott Tie Service:
    //  1. Creosote at Sylva Interchange (Carolina Chemical Co.) — base game rr/creosote has
    //     costPerUnit = 0, so we supply a 1940s-50s bulk price ($0.15/gal, ~$1,230 per 8,000-gal
    //     tank car with the interchange's $30 handling). Both the interchange price table and
    //     Load Broker use InterchangePricing.CostForQuantity.
    //  2. Treating/labor fee on TO2 — since the railroad supplies its own logs and buys its own
    //     creosote, the plant bills a labor fee per pound of ties loaded ($0.0004/lb: ~$20 per
    //     50,000-lb flatcar, ~$40 per 100,000-lb gondola) instead of the full interchange tie
    //     price, with no interchange handling charge.
    internal static class Billing
    {
        internal const string IndustryId = "captive-scott-ties";
        internal const string CreosoteLoadId = "rr/creosote";
        internal const string TiesLoadId = "rr/ties";
        internal const float CreosoteCostPerGallon = 0.15f;
        internal const float TieLaborCostPerPound = 0.0004f;

        [ThreadStatic] internal static bool InOurSeller;

        internal static bool IsOurs(IndustryComponent c)
        {
            try
            {
                return c != null && c.Industry != null && c.Industry.identifier == IndustryId;
            }
            catch (Exception)
            {
                return false;
            }
        }

        internal static int LaborCost(float pounds) =>
            pounds > 0f ? Mathf.RoundToInt(pounds * TieLaborCostPerPound) : 0;

        internal static int CreosoteCost(float gallons) =>
            gallons > 0f ? Mathf.RoundToInt(gallons * CreosoteCostPerGallon) : 0;
    }

    [HarmonyPatch(typeof(IndustrySeller), nameof(IndustrySeller.Service))]
    internal static class SellerServicePatch
    {
        private static void Prefix(IndustrySeller __instance) => Billing.InOurSeller = Billing.IsOurs(__instance);
        private static Exception Finalizer(Exception __exception)
        {
            Billing.InOurSeller = false;
            return __exception;
        }
    }

    [HarmonyPatch(typeof(IndustrySeller), nameof(IndustrySeller.BuildPanel))]
    internal static class SellerPanelPatch
    {
        private static void Prefix(IndustrySeller __instance) => Billing.InOurSeller = Billing.IsOurs(__instance);
        private static Exception Finalizer(Exception __exception)
        {
            Billing.InOurSeller = false;
            return __exception;
        }
    }

    [HarmonyPatch(typeof(InterchangePricing), nameof(InterchangePricing.CostForQuantity))]
    internal static class CostPatch
    {
        private static void Postfix(Load load, float quantity, ref int __result)
        {
            if (load == null || quantity <= 0f)
                return;
            if (Billing.InOurSeller && load.id == Billing.TiesLoadId)
            {
                __result = Billing.LaborCost(quantity);
                return;
            }
            if (load.id == Billing.CreosoteLoadId && load.costPerUnit <= 0f)
                __result = Billing.CreosoteCost(quantity);
        }
    }

    // The "Buy" choice for an empty car at TO2 shows the plant's labor charge for that car's capacity.
    [HarmonyPatch(typeof(IndustrySeller), nameof(IndustrySeller.EnumerateAutoDestinations))]
    internal static class SellerMenuPatch
    {
        private static IEnumerable<AutoDestinationOption> Postfix(
            IEnumerable<AutoDestinationOption> __result,
            IndustrySeller __instance,
            IOpsCar car)
        {
            bool ours = Billing.IsOurs(__instance);
            foreach (AutoDestinationOption o in __result)
            {
                if (ours && o.Terms == AutoDestinationTerms.Buy && o.Load != null && car != null)
                {
                    int labor = Billing.LaborCost(car.QuantityOfLoad(o.Load).capacity);
                    yield return new AutoDestinationOption(o.Component, o.Tag, o.Terms, o.Load, labor);
                }
                else
                {
                    yield return o;
                }
            }
        }
    }

    // The plant's tie stock is held by a loader that only stores ties (it shares the tie track so the
    // game doesn't warn about a part with no track), so it shouldn't be offered as a "Captive service"
    // destination (that would load cars without paying the labor charge).
    [HarmonyPatch(typeof(IndustryLoaderBase), nameof(IndustryLoaderBase.EnumerateAutoDestinations))]
    internal static class StockMenuPatch
    {
        private static IEnumerable<AutoDestinationOption> Postfix(IEnumerable<AutoDestinationOption> __result, IndustryLoaderBase __instance) =>
            Billing.IsOurs(__instance) ? Enumerable.Empty<AutoDestinationOption>() : __result;
    }
}
