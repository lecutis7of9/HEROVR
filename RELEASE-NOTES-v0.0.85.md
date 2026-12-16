# HERO VR 0.0.85

Everything else is the same as 0.0.83 (Classic and Performance, same gameplay DLL).

## What's new

Two new fixes. Both are OFF by default because they have not been tried in a headset yet. Turn them on from the wrist holo. With both OFF, 0.0.85 plays the same as 0.0.83.

**HUD Fix.** Wrist holo: **VR SETTINGS > GRAPHICS > HUD FIX** (`live.txt hud_fix`). The health, focus and map HUD holds still in one fixed frame in your view, and the world icons (objective, waypoints, zip points, enemy icons, prompts) stay pinned to their spot in the world instead of following your head. Optional: `hud_source = auto|game|head` and `hud_frame_size` (60 to 150, default 100) in live.txt.

**Window Fix.** Wrist holo: **VR SETTINGS > GRAPHICS > WINDOW FIX** (`live.txt window_fix`). At night, far buildings keep their windows lit instead of lighting up only as you get close. One distance is used for the game view and both eyes, so the windows do not flicker. It costs some GPU. Optional: `window_reach` (100 to 400, default 200) in live.txt sets how far.

Each toggle works right away and is saved, so it stays the way you left it next time. If something looks worse, turn it back OFF.

The log writes one HUD FIX line and one WINDOWS line every 10 seconds. Send it if something looks off.

## Install and update

Download **HERO-VR-Launcher-0.0.85.zip**, extract it into a **new empty folder**, and double-click **HERO VR Launcher.cmd**.

If you already have the HERO VR launcher (0.0.83 or earlier), open it and use **Check for Update**. It will offer 0.0.85.

Need an earlier release? On the first screen, *Use a previous version*.

Spider-Man 2 only (SM1 is paused).
