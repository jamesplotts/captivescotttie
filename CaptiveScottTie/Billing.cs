using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using Model.Ops;
using Model.Ops.AutoDestinations;

namespace CaptiveScottTie
{
    // A car of ties from the captive tie track costs what the same car ordered from an
    // interchange does: the ties at the interchange price plus the interchange's $30 handling.
    //
    // The game's IndustrySeller already fills cars waybilled to it ("Buy" on an empty car) from
    // the industry's stock and bills the ties when the car is full; it just has no handling fee.
    // While our seller runs, InterchangePricing.CostForQuantity adds the handling, so the bill,
    // the "insufficient funds" balance and the message all include it.
    internal static class Billing
    {
        internal const string IndustryId = "captive-scott-ties";
        internal const int HandlingPerCar = 30;   // InterchangedIndustryLoader's handling per car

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

    [HarmonyPatch(typeof(InterchangePricing), nameof(InterchangePricing.CostForQuantity))]
    internal static class CostPatch
    {
        private static void Postfix(ref int __result)
        {
            if (Billing.InOurSeller && __result > 0)
                __result += Billing.HandlingPerCar;
        }
    }

    // The "Buy" choice for an empty car shows the same price as the interchange's, handling included.
    [HarmonyPatch(typeof(IndustrySeller), nameof(IndustrySeller.EnumerateAutoDestinations))]
    internal static class SellerMenuPatch
    {
        private static IEnumerable<AutoDestinationOption> Postfix(IEnumerable<AutoDestinationOption> __result, IndustrySeller __instance)
        {
            bool ours = Billing.IsOurs(__instance);
            foreach (AutoDestinationOption o in __result)
            {
                if (ours && o.Terms == AutoDestinationTerms.Buy && o.PricePerCar.HasValue)
                    yield return new AutoDestinationOption(o.Component, o.Tag, o.Terms, o.Load, o.PricePerCar.Value + Billing.HandlingPerCar, Billing.HandlingPerCar);
                else
                    yield return o;
            }
        }
    }

    // The plant's tie stock is held by a loader that only stores ties (it shares the tie track so the
    // game doesn't warn about a part with no track), so it shouldn't be
    // offered as a "Captive service" destination (that would load cars for free).
    [HarmonyPatch(typeof(IndustryLoaderBase), nameof(IndustryLoaderBase.EnumerateAutoDestinations))]
    internal static class StockMenuPatch
    {
        private static IEnumerable<AutoDestinationOption> Postfix(IEnumerable<AutoDestinationOption> __result, IndustryLoaderBase __instance) =>
            Billing.IsOurs(__instance) ? Enumerable.Empty<AutoDestinationOption>() : __result;
    }
}
