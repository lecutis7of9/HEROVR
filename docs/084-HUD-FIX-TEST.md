# HERO VR 0.0.84 HUD TEST 1 - HUD FIX (private test, not a release)

Built on live 0.0.83 (main 5d0fc4f) on 'experiment/084-hud'. Only the game's UI layer cards changed: the health /
focus / minimap / abilities HUD and the game's world markers (objective diamond, waypoints, POI icons, the white webzip
circle, enemy icons, prompts). Webs, combat, rendering and performance are untouched. Both Classic and Performance get
the same gameplay DLL. The wrist footer and BUILD-ID say 0.0.84 HUD TEST 1.

## Why A and B were never fixed (root causes)
- **0.0.83 (what is live):** every lit piece of the game's UI layer is drawn at its flat-screen spot in each eye's lens.
  So everything is stuck to the headset: world markers follow your head (B). Each card's place and size come from that
  piece's 100 ms outline, with a size cap that changes with it, so a health bar that shrinks or a minimap that turns
  moves and resizes its card every 100 ms (A).
- **cut23 / cut24:** markers were re-aimed from the headset's own view, 6 m and then 1024 m out. They still dragged with
  the head: the game draws its markers from its own camera (a few metres behind the hero), not from the headset.
- **82.1:** the right idea (pin markers in the world) with the wrong inputs: the game camera's position with a guessed
  72 degree lens (the real lens check failed every time in VR), the newest camera position rather than the one the
  picture was drawn with (so during a turn the pin swings with your head), a fixed 40 m depth (wrong for near enemies and
  zip points), a crop from an old outline on a newer picture (icons slide out of their card), and the health / map on a
  lazy panel that drifts and glides after you turn.

## What 0.0.84 does
- Every frame, the game's own camera (position AND lens) and the headset view are kept with a time stamp, and every read
  of the UI layer is matched to the camera of the frame it came from. Never a newer one.
- Which camera the game's UI uses (its own camera or the headset view) and how many frames late the picture is are
  measured while you play: a pinned marker read through the right camera keeps the same world direction when the camera
  turns. The best one wins. The log names it.
- Markers: the rays from successive reads are crossed for the real distance (60 m until then; far objectives are
  pushed far). The marker is then a point in the world, drawn from each eye's own view, so it stays over its target in
  both eyes when you turn your head. Its crop follows it into the newest picture, so it does not slide out of its card.
- HUD (pieces that stay put on the screen while the camera turns, and anything the game clamps to the screen edge):
  one fixed head-locked frame 1.5 m in front of you, about 58 degrees wide, pulled in so the corners are readable. The
  map never changes and each piece's crop is held (grows at once, shrinks after 1.5 s), so no jitter, no float, no lazy
  follow.
- Same GPU work as 0.0.83 (one colour copy and one alpha read-back of the layer). Only the game's own UI pixels.

## live.txt (live, no restart)
- 'hud_fix = on' (default) / 'off' = exactly the 0.0.83 cards. This is the fallback if anything is worse.
- 'hud_source = auto' (default) / 'game' / 'head': force which camera the UI is read through.
- 'hud_frame_size = 100' (60-150): the in-view HUD frame's size in percent.

## What to check in the headset
1. Health / focus / minimap / abilities: must sit still in your view while you look around, swing and fight. No jitter
   when health drops or the map turns. Corners readable without turning your eyes hard.
2. Look at the yellow objective diamond and turn your head slowly left, right, up, down: it must stay over the same spot.
3. Same for a zip point's white circle, an enemy's icon and a Y / LB+RB prompt on an object.
4. Swing toward the objective: it should stay over its target as you travel.
5. If anything is worse: set 'hud_fix = off', compare, and send the report. In the log, the line
   "HERO VR 0.0.84 HUD FIX (TEST)" every 10 s says which camera won (game+N or head+N), its scores, and the piece counts.

Not confirmed without a headset: which camera SM2 projects its markers with (this build measures it), and that the
classification of every HUD piece is right in every mode. Never a full 2D flat screen in VR: only small cards cut from
the layer, as before.
