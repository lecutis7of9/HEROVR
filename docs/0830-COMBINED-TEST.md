HERO VR 0.0.83 TEST 1 - one combined test build on top of 0.0.82 (not a release)
================================================================================

Everything below is in this ONE zip. Nothing here is a custom move: Slingshot, Web Line and the kick all send the
game's own inputs (pad buttons); Spider-Man 2 decides whether they do anything. Not tested in a headset yet.
Every new behaviour logs "0.0.83 ..." lines in the session report (Reports > Collect reports).

SLINGSHOT  (wrist holo > VR SETTINGS > BODY AND VIEW > SLINGSHOT ON/OFF; live.txt slingshot = on|off; default ON)
  On the ground (not swinging / flying / climbing, no menu): squeeze BOTH grips (within 0.5 s of each other),
  hold your hands out in front (>= 25 cm ahead of your head), then pull both back toward your chest
  (average >= 15 cm and each >= 8 cm within 1.5 s). The mod then holds the game's L2, and 0.10 s later the
  game's X / Cross: the game's own Slingshot Launch charge. Haptics rise with the pull (full pull = 45 cm).
  Let go of a grip, or push the hands forward again (< 5 cm pull), and the mod lets go of L2 + X: the game
  launches. Cancel (hands forward / a grip released before the charge started) sends nothing. 8 s hold limit.
  Normal webs and two-hand Web Lines are not touched; the first grip press can still shoot a normal web until
  the pull is recognised (then the mod takes both grips so the swing / web does not see them).

LAUNCHER TEXT  REAL ANCHORS reads 140 m. Build label "HERO VR 0.0.83 TEST 1 (commit ...)". The false "no
  BUILD-MANIFEST.txt" warning is gone: the test zip carries BUILD-MANIFEST.txt, and a package without one just
  skips the check quietly (the public release builder now also copies BUILD-MANIFEST.txt / BUILD-ID.txt).

FLIGHT
  (A) Right stick X yaws you while flying (snap/smooth turn setting). FLY ROLL now defaults to OFF; the
      hologram's FLY ROLL COMFORT / FULL moves roll onto the stick instead of the turn. Hover has no drift.
  (B) NORMAL fly speed 16 -> 23 m/s, faster acceleration (x1.5). SLOW 8, FAST 40, SUPERSONIC unchanged.
  (C) REALISTIC FLIPS while flying: with hand_flips on, a FAST arm swing (hand speed >= 2.5 m/s against the
      head; the flip it adds is scaled x0.6 so the view turns gently) flips you; slow arm poses still only steer.
  (D) Arm-swing flips are off while an enemy is within 15 m (stick flips stay).

WEBLINES TWO HAND + TIE  Tap anchor A, tap anchor B (as in 0.0.82), then bring both hands together
  (12 cm, keep 17 cm) and hold: a ring fills over webline_hold_ms (default 400 ms); only then the game's own
  Web Line (L2 held, then L2 + Y) is sent. 6 s without the tie cancels. Parting hands cancels.

SWING KICK  (wrist holo > BODY AND VIEW > SWING KICK; live.txt swing_kick = off|on; default OFF)
  While swinging with an enemy within 3 m, holding either trigger holds the game's own melee button (pad X /
  Square) until released. Whether the game turns that into a swing kick is the thing to test. Not strictly
  "ahead of you": the enemy distance is the scan's nearest enemy. If it fires the wrong thing, leave it OFF.

DAREDEVIL BATON SONAR  (wrist holo > combat > DAREDEVIL ABILITIES: OFF / ON TAP / ON ALWAYS; live.txt
  daredevil = off | on_tap | on_always; ON TAP is the value this test uses; ON ALWAYS is 0.0.82's sonar)
  TAP: normal look. Strike the two drawn batons together (tips < 12 cm and closing > 1.2 m/s), or a drawn
  baton's tip against a surface the hand's aim ray finds (< 15 cm, closing > 1.5 m/s): haptic click on both
  hands and the sonar look for 2.5 s with its rings restarting at the strike; cooldown 0.3 s. Punches without
  a baton strike do nothing. LIMITS: the sonar is a whole-screen post-process (no depth), so it is NOT an
  expanding world sphere from the impact point, and it cuts out at 2.5 s with no fade. The surface strike
  needs the aim sampler, which only runs while some web feature asks: the baton-on-baton clack is the
  reliable trigger.
