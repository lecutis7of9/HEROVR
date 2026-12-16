# HERO VR 0.0.85 WINDOWS TEST 1

Private test build. Not a release. Built on live 0.0.83 (v0.0.83, 5d0fc4f). The HUD test (0.0.84) is not in it.

## The problem

At night, windows on far buildings stay dark and only light up as you get close.

## What we found (from the game's code)

Far buildings are drawn as flat stand-ins. A building only gets its full model, with the lit windows and the rooms
behind them, inside a set distance. That distance is about 145 m, and every view (the game view and each eye) gets it
from the same place. So past about 145 m the windows stay dark, and they light up as you come inside it.

An older test (update 38.3, FAR WINDOWS) raised that distance for the eyes only, and the windows flickered. The game
view still said 145 m, so the eyes and the game view argued about the same building every frame.

## What this build changes

- One raised distance for the game view and both eyes together, never the eyes alone.
- Nothing else: TAA, jitter, lens, the eye path and the HUD are the same as 0.0.83.

## live.txt

    window_fix = on      (default; off = the game's own 145 m, same as 0.0.83)
    window_reach = 200   (percent of the game's distance, 100-400; 200 is about 290-310 m)

Both apply live, no restart.

## Test

1. Night, standing still on a rooftop, looking at a far building with dark windows.
2. Wait 15 seconds. Then set window_fix = off, wait 15 seconds, then back to on.
3. Fly slowly toward the building until its windows light. Note roughly where.
4. Try window_reach = 300 for a minute and check FPS.
5. Send the game-vr log. It has a "HERO VR 0.0.85 WINDOWS (TEST)" line every 10 s.

## What the log line says

- writes game/left/right: should all climb together with window_fix = on. Zero with off.
- game distance / ours: the game's distance (about 145) and ours (about 290 at 200%).
- full models on, by distance band: how many buildings got their full model and how far. With the fix on, the
  150-250 m and 250-400 m bands should fill up and "farthest" should go past 145 m.

## Cost

More full building models drawn in the game view and both eyes. Expect some GPU cost, more at higher window_reach.
If FPS drops too much, lower window_reach or set window_fix = off.

## Risks

- The game's own screen-size check can still keep some far buildings as stand-ins, short of the new distance.
- More building data is streamed; at 300-400% memory use goes up.
- If the far buildings' lights flicker, set window_fix = off and send the log.
