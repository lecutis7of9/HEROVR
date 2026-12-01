# HERO VR 0.0.83

Everything else is the same as 0.0.82 (Classic and Performance, same gameplay DLL).

## What's new

**Slingshot Launch from a VR gesture.** On the ground, hold both grips, hold your hands out in front, then pull both back toward your chest. The mod holds the game's own L2, then X / Cross (the same pad path weblines use). Let go and the game does its own Slingshot Launch. Cancel before the charge starts and nothing is sent. Normal webs and weblines are left alone. Wrist holo: **VR SETTINGS > BODY AND VIEW > SLINGSHOT** (ON by default; `live.txt slingshot`).

**Daredevil baton sonar, TAP or ALWAYS.** **DAREDEVIL ABILITIES** is now **OFF / ON TAP / ON ALWAYS**. ON TAP (the new mode) shows the existing sonar look for about 2.5 seconds after you strike the two drawn batons together, or strike a baton against a surface, with a haptic click. ON ALWAYS is 0.0.82's sonar (on the whole time). Punches without a baton strike do nothing. The look is the existing full-screen sonar, not a world-space sphere from the impact point.

**Swing kick, opt-in and off by default.** Wrist holo: **VR SETTINGS > BODY AND VIEW > SWING KICK** (`live.txt swing_kick`). While swinging with an enemy within about 3 m, holding a trigger holds the game's own melee button (pad X / Square). The game decides whether that becomes a swing kick.

**TWO HAND weblines need a tie.** After you place anchors A and B, bring both hands together (a ring fills over `webline_hold_ms`, default 400 ms). Only then is the game's own Web Line sent (L2, then L2 + Y). No custom rope.

**Flight feel.** The right stick's X axis yaws you while flying (snap or smooth, same as on the ground). **FLY ROLL** now defaults to OFF; COMFORT or FULL puts roll on the stick instead of the turn. Hover has no drift. NORMAL fly speed is 23 m/s (was 16); SLOW, FAST and SUPERSONIC are unchanged, with snappier acceleration. With realistic / hand flips on, only a fast arm swing flips you in flight (slow arm poses still steer). Arm-swing flips are off when an enemy is within 15 m; stick flips stay.

**Launcher text.** REAL ANCHORS reads 140 m, matching the 0.0.82 range. The false "no BUILD-MANIFEST.txt" warning on launch is gone.

This release has not been tested in a headset.

## Install and update

Download **HERO-VR-Launcher-0.0.83.zip**, extract it into a **new empty folder**, and double-click **HERO VR Launcher.cmd**.

If you already have the HERO VR launcher (0.0.82 or earlier), open it and use **Check for Update**. It will offer 0.0.83.

Need an earlier release? On the first screen, *Use a previous version*.

Spider-Man 2 only (SM1 is paused).
