# Captive Scott Tie Service

A Railroader 0.6 mod: make your own ties at the Scott Tie Plant in Sylva.

It adds two spurs at the plant, between its south track and the main line, branching off the plant lead just past the main-line switch:

- **Log track (L2)**, the north one: bring loaded **log cars** here. Set each car's destination to **Captive Scott Tie Service L2: Unload Logs**.
- **Tie track (TO2)**, the south one: bring **empty flatcars or gondolas** here. Set each car's destination to **Captive Scott Tie Service TO2: Buy**.

The plant turns logs into ties at about **two log cars for one flatcar of ties** (half the logs' weight comes out as ties; a gondola holds about twice what a flatcar does, so it takes four or five log cars). It works through up to eight log cars a day and holds up to six log cars' worth and about nine flatcars of ties in stock.

The ties are treated with the **Scott Tie Plant's own creosote**, at the plant's own rate (about 2,300 gallons for a full day's captive ties, roughly an eighth more than the plant uses on its own). The plant orders creosote tank cars to its C1 track as usual, so it just orders a little more often. If the plant's creosote runs dry, captive tie making stops until the next tank car is unloaded.

It only runs on what you bring: it never orders log cars or empties, and never sends cars away. Unloaded log cars stay put for you to collect, and a filled tie car is left on the track with no waybill, ready for you to take where the ties are needed.

## Billing

Each car of ties is **billed to the railroad when it's filled** (Maintenance of Way), at the same price as ordering that car of ties from an interchange: the ties at the interchange price plus the interchange's **$30 handling**. The **Buy** choice on an empty car shows that price. If the railroad can't afford it, the bill is held as a balance due and tie loading waits until it's paid, as at the game's own tie plant.

This is separate from the Scott Tie Plant's own contract traffic and tracks, which are unchanged.

## Install

1. In Railroader, turn on **Preferences > Features > Experimental > Allow Unsafe DLL Mods**, then restart the game.
2. Unzip into `Documents\Railroader\Mods\` (you should get `Mods\CaptiveScottTie\`).
3. On the main menu, open **Mods** and enable Captive Scott Tie Service.

## Building

Copy `Paths.user.example` to `Paths.user`, set `GameDir`, then `dotnet build CaptiveScottTie/CaptiveScottTie.csproj` (Debug deploys to the `ModDevDir` in `Paths.user`; `-c Release` makes `bin/CaptiveScottTie_<version>.zip`). `tools/design.py` lays out the track and `tools/frogcheck.py` checks the switches.

## License

MIT
