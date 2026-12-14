using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;
using HarmonyLib;
using Model.Ops;
using Model.Ops.AutoDestinations;
using Model.Ops.Definition;
using UI.Builder;
using UnityEngine;

namespace CaptiveScottTie
{
    // Pricing for Captive Scott Tie Service:
    //  1. Creosote at Sylva Interchange (Carolina Chemical Co.) — base game rr/creosote has
    //     costPerUnit = 0. Because Mono JIT inlines the tiny InterchangePricing.CostForQuantity
    //     method into callers, we set rr/creosote's Load.costPerUnit backing field directly to
    //     $0.15/gal (~$1,430 per 9,333-gal catalog tank car including the $30 handling), so every
    //     price table, Load Broker, and direct Buy order sees the real price.
    //  2. Treating/labor fee on TO2 — since the railroad supplies its own logs and buys its own
    //     creosote, TO2 bills a labor fee per pound of ties loaded ($0.0004/lb: ~$20 per 50,000-lb
    //     flatcar, ~$40 per 100,000-lb gondola) instead of full interchange price, with no
    //     interchange handling charge. We transpile IndustrySeller.Service / TryGetTarget (immune
    //     to CostForQuantity inlining), prefix BuildPanel, and postfix EnumerateAutoDestinations.
    internal static class Billing
    {
        internal const string IndustryId = "captive-scott-ties";
        internal const string CreosoteLoadId = "rr/creosote";
        internal const string TiesLoadId = "rr/ties";
        internal const float CreosoteCostPerGallon = 0.15f;
        internal const float TieLaborCostPerPound = 0.0004f;

        private static readonly FieldInfo CostPerUnitField =
            AccessTools.Field(typeof(Load), "<costPerUnit>k__BackingField");

        private static readonly MethodInfo OrigCostForQuantity =
            AccessTools.Method(typeof(InterchangePricing), nameof(InterchangePricing.CostForQuantity), new[] { typeof(Load), typeof(float) });

        private static readonly MethodInfo RedirectCostForQuantity =
            AccessTools.Method(typeof(Billing), nameof(CostForSeller), new[] { typeof(Load), typeof(float) });

        private static readonly MethodInfo GetBalanceMethod =
            AccessTools.Method(typeof(IndustrySeller), "GetBalance");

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

        [MethodImpl(MethodImplOptions.NoInlining)]
        internal static int CostForSeller(Load load, float quantity)
        {
            if (InOurSeller && load != null && load.id == TiesLoadId)
                return LaborCost(quantity);
            return InterchangePricing.CostForQuantity(load, quantity);
        }

        internal static void ApplyCreosotePrice(Load load)
        {
            if (load == null || load.id != CreosoteLoadId || load.costPerUnit > 0f)
                return;
            if (CostPerUnitField == null)
            {
                ModEntry.Log?.Warning("Captive Scott Tie: couldn't find Load.costPerUnit backing field.");
                return;
            }
            CostPerUnitField.SetValue(load, CreosoteCostPerGallon);
            ModEntry.Log?.Info($"Captive Scott Tie: set {CreosoteLoadId} price to ${CreosoteCostPerGallon:0.00}/gal.");
        }

        internal static void EnsureCreosotePrice()
        {
            try
            {
                ApplyCreosotePrice(CarLoadLibrary.GetLoad(CreosoteLoadId));
            }
            catch (Exception e)
            {
                ModEntry.Log?.Warning("Captive Scott Tie: couldn't set creosote price: " + e.Message);
            }
        }

        internal static IEnumerable<CodeInstruction> RedirectCostCalls(IEnumerable<CodeInstruction> instructions)
        {
            foreach (CodeInstruction ci in instructions)
            {
                if (ci.opcode == OpCodes.Call && Equals(ci.operand, OrigCostForQuantity))
                    yield return new CodeInstruction(OpCodes.Call, RedirectCostForQuantity);
                else
                    yield return ci;
            }
        }

        internal static int ReadBalance(IndustrySeller seller)
        {
            try
            {
                return GetBalanceMethod != null ? (int)GetBalanceMethod.Invoke(seller, null) : 0;
            }
            catch (Exception)
            {
                return 0;
            }
        }
    }

    [HarmonyPatch(typeof(Load), nameof(Load.FromDefinition))]
    internal static class LoadFromDefinitionPatch
    {
        private static void Postfix(Load __result) => Billing.ApplyCreosotePrice(__result);
    }

    [HarmonyPatch(typeof(CarLoadLibrary), nameof(CarLoadLibrary.Initialize))]
    internal static class CarLoadLibraryInitPatch
    {
        private static void Postfix() => Billing.EnsureCreosotePrice();
    }

    // Round the catalog tank-car capacity for creosote to whole gallons (e.g. 9,333 gal instead of 9,333.3 gal).
    [HarmonyPatch(typeof(CarCapacityHelper), nameof(CarCapacityHelper.CatalogCarCapacity))]
    internal static class CreosoteCapacityPatch
    {
        private static void Postfix(Load load, ref float __result)
        {
            if (load != null && load.id == Billing.CreosoteLoadId)
                __result = Mathf.Round(__result);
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

        private static IEnumerable<CodeInstruction> Transpiler(IEnumerable<CodeInstruction> instructions) =>
            Billing.RedirectCostCalls(instructions);
    }

    [HarmonyPatch(typeof(IndustrySeller), "TryGetTarget")]
    internal static class SellerTryGetTargetPatch
    {
        private static IEnumerable<CodeInstruction> Transpiler(IEnumerable<CodeInstruction> instructions) =>
            Billing.RedirectCostCalls(instructions);
    }

    // Industry panel for TO2 shows the plant's labor cost per catalog car.
    [HarmonyPatch(typeof(IndustrySeller), nameof(IndustrySeller.BuildPanel))]
    internal static class SellerPanelPatch
    {
        private static bool Prefix(IndustrySeller __instance, UIPanelBuilder builder)
        {
            if (!Billing.IsOurs(__instance))
                return true;
            Load load = CarLoadLibrary.GetLoad(__instance.loadId);
            if (load == null)
                return true;
            builder.AddSection(__instance.ShortName(__instance.Industry) + " - " + load.description, panel =>
            {
                float quantity = CarCapacityHelper.CatalogCarCapacity(__instance.carTypeFilter, load);
                panel.AddField("Loads Car Types", __instance.carTypeFilter.ToString());
                panel.AddField("Labor Cost", $"{Billing.LaborCost(quantity):C0} per {load.QuantityString(quantity)} car");
                int balance = Billing.ReadBalance(__instance);
                if (balance > 0)
                    panel.AddField("Balance Due", $"<sprite name=Warning> {balance:C0}");
            });
            return false;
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
