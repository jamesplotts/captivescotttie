# Captive Scott Tie Service

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

**Download:** [railroadermods.com/mod/captivescotttie](https://railroadermods.com/mod/captivescotttie) (virus-scanned releases), or install and keep it updated with the [Switchyard mod manager](https://github.com/jamesplotts/switchyard).

![Captive Scott Tie Service yard at Sylva](docs/overview.jpg)

A Railroader 0.6 mod: make your own ties at the Scott Tie Plant in Sylva.

Requires **[Load Broker](https://github.com/jamesplotts/loadbroker)** to order creosote tank cars from Sylva Interchange.

It adds two spurs at the plant, between its south track and the main line, branching off the plant lead just past the main-line switch:

- **Log track (L2)**, the north spur: bring loaded **log cars** here. Set each car's destination to **Captive Scott Tie Service L2: Unload Logs**.
- **Creosote spot (C2)**, at the west (bumper) end of the L2 spur: spot **creosote tank cars** here. Set each car's destination to **Captive Scott Tie Service C2: Unload Creosote**.
- **Tie track (TO2)**, the south spur: bring **empty flatcars or gondolas** here. Set each car's destination to **Captive Scott Tie Service TO2: Buy**.

## Production & Creosote

The plant turns logs into ties at about **two log cars for one flatcar of ties** (half the logs' weight comes out as ties; a gondola holds about twice what a flatcar does, so it takes four or five log cars). It works through up to eight log cars a day and holds up to six log cars' worth of logs, 16,000 gallons of creosote (two tank cars), and about nine flatcars of ties in stock.

Creosote is consumed at the **Scott Tie Plant's own ratio** (17,500 gal per 1,500,000 lb of ties — 2,310 gal/day at full rate, or about 583 gal per 50,000-lb flatcar). One 8,000-gallon tank car treats roughly **13–14 flatcars** (or 6–7 gondolas) of ties.

This mod adds **Creosote** from **Carolina Chemical Co.** to **Sylva Interchange**'s Via Interchange price list at **$0.15/gal** (~$1,230 per 8,000-gal tank car including the interchange's $30 handling). Order tank cars with Load Broker's **+** button; when empty at C2, Load Broker automatically sends the leased tank car back to Sylva Interchange. If your captive creosote tank runs dry, tie production pauses until another tank car is unloaded.

It only runs on what you bring: it never orders cars or sends cars away. Unloaded log cars stay put for you to collect, and a filled tie car is left on TO2 with no waybill, ready for you to take where the ties are needed.

## Billing

Because you supply your own logs and buy your own creosote, the plant bills a **labor/treating fee** on each car of ties filled at TO2 (**$0.0004/lb**, Maintenance of Way — about **$20 per flatcar** or **$40 per gondola**, with no interchange handling charge). Combined with the creosote cost (~$90 per flatcar), self-made ties come out to roughly **$110/flatcar** vs. ~$130/flatcar ordered from Sylva Interchange.

The **Buy** choice on an empty car shows the labor charge for that car. If the railroad can't afford it, the bill is held as a balance due and tie loading waits until it's paid, as at the game's own tie plant.

This is separate from the Scott Tie Plant's own contract traffic and tracks, which are unchanged.

## Scenery & Yard Access

- **Access road & crossing:** A new road branches off the highway along the main line, crosses the main line west of C2's bumper, and sweeps east through the middle of the tie plant yard (compatible with Cruisin' traffic and crossing stops).
- **Plant buildings & tank farm:** Creosote tank-car unloading racks, bulk creosote storage tanks, and a pump house alongside C2; brick workshop, treating shed, tool shed, yard office, and parked dump truck built from stock in-game assets.
- **Tie yard, canopies & lighting:** Rows of open-crib green oak seasoning tie stacks and bundled dark creosote-treated tie stacks sheltered under two illuminated heavy-timber canopy sheds, a 1950s yellow wheel loader carrying a bundle of ties, and nine gooseneck yard light poles that switch on automatically at dusk and off at dawn.

## Install

1. Install **[Load Broker](https://github.com/jamesplotts/loadbroker)**.
2. In Railroader, turn on **Preferences > Features > Experimental > Allow Unsafe DLL Mods**, then restart the game.
3. Unzip into `Documents\Railroader\Mods\` (you should get `Mods\CaptiveScottTie\`).
4. On the main menu, open **Mods** and enable Captive Scott Tie Service (and Load Broker).

## Building

Copy `Paths.user.example` to `Paths.user`, set `GameDir`, then `dotnet build CaptiveScottTie/CaptiveScottTie.csproj` (Debug deploys to the `ModDevDir` in `Paths.user`; `-c Release` makes `bin/CaptiveScottTie_<version>.zip`). `tools/design.py` lays out the track and `tools/frogcheck.py` checks the switches.

## Changelog

### 0.2.5 (2026-12-22)
- Added a wooden-plank timber grade crossing deck (flush with the steel railheads with flangeway slots and beveled outer approach ramps) plus twin wooden railroad crossbuck signs at the main-line road crossing west of C2.

### 0.2.4 (2026-12-14)
- Flipped the switch stand on node `N7j8` (`flipSwitchStand: true`) so the switch stand and selector sit on the north (plant) side of the lead instead of in the main line.

### 0.2.3 (2026-12-13)
- Fixed creosote pricing at Sylva Interchange and Load Broker (`$0.15/gal` + `$30` handling, e.g. `$1,430` per 9,333 gal catalog tank car) by setting `rr/creosote`'s `costPerUnit` directly on the `Load` object instead of patching `InterchangePricing.CostForQuantity` (which Mono JIT inlined).
- Rounded the catalog tank-car gallon display for creosote to whole gallons (`9,333 gal` instead of `9,333.3 gal`).
- Hardened TO2 labor billing (`$0.0004/lb`) against JIT inlining via Harmony transpilers on `IndustrySeller.Service` / `TryGetTarget` and a direct `BuildPanel` prefix.

### 0.2.2 (2026-12-13)
- Added level gravel pads at track-roadbed elevation (`pad-tank-farm`, `pad-ties-north`, `pad-ties-south`) so the vertical creosote tanks, tie rows, canopy sheds, and wheel loader bay all sit on flat ground flush with the bottom of the roadbed.
- Snapped the parked yard dump truck flush onto the terrain so it no longer floats above the ground.

### 0.2.1 (2026-12-13)
- Added a yard access road branching off the highway west of C2, crossing the main line, and turning east into the tie plant yard.
- Added stock in-game buildings and creosote unloading/storage infrastructure (tanks and unloading racks at C2, pump house, brick workshop, treating shed, tool shed, plant office, and parked dump truck) plus gravel yard clearing masks.
- Added procedural rows of green oak seasoning tie stacks and dark creosote-treated tie stacks under two illuminated heavy-timber canopy sheds, a 1950s yellow wheel loader carrying ties, and nine dusk-to-dawn gooseneck yard light poles.

### 0.2.0 (2026-12-13)
- Extended the L2 spur one car length west and added **C2 (`cst-creosote`)**, a dedicated creosote unloader (`16,000 gal` storage, `64,000 gal/day` unload rate), replacing the shared-tank hook into the main Scott Tie Plant.
- Added **Creosote** from **Carolina Chemical Co.** (`$0.15/gal` + `$30` handling) to Sylva Interchange so tank cars can be ordered via **Load Broker**.
- Changed TO2 billing from full interchange tie price to a per-pound plant labor/treating fee (`$0.0004/lb`, ~$20/flatcar, ~$40/gondola).
- Added `jamesplotts/loadbroker` as a required dependency in `Info.json`.

### 0.1.2 (2026-12-12)
- Captive ties draw creosote from the Scott Tie Plant's tank at the plant's own rate and pause when its tank is dry.

### 0.1.1 (2026-12-12)
- Shared the tie track with the internal tie stock loader so the game doesn't warn about a trackless component.

### 0.1.0 (2026-12-12)
- Initial build: log (L2) and tie (TO2) spurs at the Scott Tie Plant, billed at the interchange price.

## License

[MIT + NO CLAUDE (MITNC-1.0)](LICENSE)
