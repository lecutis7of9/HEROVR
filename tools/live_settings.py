# SM2 VR (port of SpidyVR to Marvel's Spider-Man 2). GPLv3, as SpidyVR (Ilya Mezerowsky).
"""Visual settings changed while the game runs, from a text file the player edits.

live.txt (in the project folder, next to tools) holds lines such as

    reach = 100
    monitor = 15

and is read again whenever it is saved. Only the settings the mod applies at once are here:

    reach    the far buildings' full-model distance, percent (50-400; -BuildingReach)
    monitor  the game window's left-eye refreshes a second (0-240, 0 every frame; -MonitorRate)
    aa       the mod's eye anti-aliasing: 1 FXAA, 0 off (-EyeAA)
    history  the eye history: this percent of each eye picture is the one before it, turned to the
             new view (0-95, 0 off; Update 21: was 0-80, and from 50 the old picture is held less
             tightly, so 80-95 is plainly heavy): fine detail that shimmers settles, at the price of a
             soft trail behind what moves fast (include/spidy/eye_history.hpp)
    web_width  the webs' thickness in cm, one width the whole way along (0.4-4, decimals allowed,
             default 1.3; include/spidy/web_visual.hpp)
    web_travel  the web shot's flight (Update 15): 1 the tip flies from the palm to the anchor
             (default), 0 the web is drawn whole at once. Only the picture: the swing attaches as before
    web_speed  that tip's speed in m/s (20-2000, default 180); a flight lasts 0.03-0.11 s either way
    hud      the wrist hologram (Update 14): 1 on, 0 off (default 1). Off hides it and frees the
             wrist-touch trigger; 1 also brings it back after a fault switched it off
    hud_hand the wrist the hologram stands on: left (default) or right. With left, bring the right hand
             within about 15 cm of the left wrist or forearm (anywhere from the hand to near the elbow) and
             pull the right trigger; right mirrors it. Update 20: F8 on the PC keyboard toggles it too
    hud_scale  the hologram's size, 0.5-2 (1 is about 18 x 22 cm), or a percent such as 120%
    sharpen  (Update 16) the headset images' contrast-adaptive sharpening, 0-200 (0 off, default: no
             pass at all; 1-100 CAS, Update 21's 101-200 a strong mode past CAS's top, with halos). Only the headset: the desktop window shows the unsharpened picture
    reticles (Update 16) the swing aim reticles: 1 shown (default), 0 hidden. Only the picture:
             aiming and swinging stay exactly the same
    hud_height  (Update 17) the hologram's lower edge over the wrist light, cm 0-25 (default 9)
    hud_text  (Update 17) the settings pages' text size, percent 75-175 (default 100); bigger text
             wraps onto more lines and the page scrolls
    hud_theme  (Update 17) the colours: spiderman (default, red/blue), contrast (high contrast),
             deutan (blue/orange, for red-green colour blindness, protan too), tritan (red/teal), mono or
             (Update 36) raimi ("2000s Raimi": the 2004 handheld game's orange/yellow pixel text on navy)
    hud_text_color  (Update 17) the text: theme (default, the theme's own), white, yellow or cyan
    web_style  (Update 18) how the webs look: messy (default since Update 20: a frayed silvery strand), modern
             (tight and clean), 90s (the old cartoon rope with its coils, the default until Update 20), symbiote
             (black tendrils) or energy (plasma fibres) (or 0-4). Since Update 24 all are twisted fibre strands
             with loose fibres near the eye.
             Only the look: swinging is the same. It shows on the mod's own overlay webs (launch with
             -OverlayWebs, or when the game's own web lines are not available); the game's own web lines
             keep their look
    web_color  (Update 18) the shade of the style chosen now, from that style's own list; each style
             keeps its own (web_color_90s, web_color_messy, web_color_modern, web_color_symbiote,
             web_color_energy):
               90s: cream (default), ivory, parchment, warm_grey
               messy: silver (default), pearl, smoke, frost
               modern: bright_white (default), platinum, ice, chrome
               symbiote: blue_sheen (default), purple_sheen, crimson_sheen, matte
               energy: blue (default), red, green, orange, purple, gold
             (spaces or hyphens instead of underscores, or the number in the list from 0, also work).
             A shade's name belongs to one style only, so web_color = gold sets ENERGY's
    music_volume  (Update 19) the hologram MUSIC page's loudness, percent 0-100 (default 70). Only the
             mod's music: the game's own sound is not changed
    music_visualizer  (Update 19) the picture that moves with the music: original (default, red/blue
             bars and a waveform), bars, fractal_bloom, tunnel or starburst (or 0-4)
    web_start  (Update 23) where the webs are drawn leaving the hand: wrist (default, the drawn suit's web
             shooter on the inside of the wrist) or palm (Update 20's spot, a little under the palm). Only
             the picture: where webs aim and stick is the same either way
    eye_debug  (Update 24) a test for far-away flicker: same (both eyes are shown the LEFT eye's picture,
             so the world looks flat but the two eyes can no longer disagree) or off (normal 3D, the
             default). Applied as soon as live.txt is saved; never kept for the next session
    address_finder  (Update 27) on starts a ~60 s read-only scan for missing shadow/AA data; off stops
             early. Candidates only (reports/address-finder-*.json|.txt). Never kept for the next session
    eye_lod  (Update 28) on gives the eyes the flat game's model detail and texture distances (the
             hologram's EYE LOD); off (the default) leaves the eye lens's own. Never kept for the next
             session; turns itself off for the session if the value it changes stops matching
    music_track  (Update 19) the song the MUSIC page starts from, 1 the first of the Music folder's songs
             in A-Z order (0 none, the default); it is only picked, never played by itself

The wrist hologram's pages (Update 15) set web_width, web_speed, aa, history, reach and monitor
(and, Update 16, sharpen and reticles; Update 17, hud_height, hud_scale, hud_text, hud_theme and
hud_text_color; Update 18, web_style and web_color_<style>; Update 19, music_volume, music_visualizer
and music_track) too: the launcher reads what they set back from the mod once a second (SpidyHudSettings) and writes
it into this file (only the lines naming those settings change; comments stay), so a value set on
the hologram is kept. Those (PERSISTED) are also applied when the next session starts, from the
live.txt there (Update 23: web_start too); the other settings in it still wait until it is saved again. The page's NEXT LAUNCH
eye supersample goes to next-launch.txt instead: it is never applied live, only read by the launcher
at the next start (when -Supersample is not given, i.e. is 100).

The others need a new session: the render scale sizes the eye buffers when the session starts,
and the eyes' reflections, shadows and temporal AA stay off in Spider-Man 2 either way.
"""
import hashlib
import os
import pathlib
import shutil

# name: (range, the export that applies it, what the console says)
SETTINGS = {
    'reach': ((50, 400), 'SpidyImpostorReach', 'building reach {}%'),
    'monitor': ((0, 240), 'SpidyMonitorRate', 'monitor rate {} a second'),
    'aa': ((0, 1), 'SpidyEyeAA', 'eye anti-aliasing {} (0 off, 1 FXAA)'),
    'history': ((0, 95), 'SpidyEyeHistory', 'eye history {}% (0 off; settles shimmer, 80-95 heavy: trails when moving)'),
    'web_width': ((0.4, 4), 'SpidyWebWidth', 'web width {} cm'),
    'web_travel': ((0, 1), 'SpidyWebTravel', 'web shot flight {} (0 drawn at once, 1 flies)'),
    'walk_legs': ((0, 1), 'SpidyWalkLegs', "WALK LEGS {} (0 on: the suit's and Player 2's legs step in time as you walk or run, stick or room; 1 off: they stand still; live, no restart)"),  # Version 0.0.74 test 11
    'web_speed': ((20, 2000), 'SpidyWebSpeed', 'web shot speed {} m/s'),
    # Update 23 (include/spidy/tracking.hpp webStart)
    'web_start': ((0, 1), 'SpidyWebStart', 'webs drawn from the {} (0 wrist, 1 palm)'),
    # Update 24 (include/spidy/eye_debug.hpp): a diagnostic, never persisted
    'eye_debug': ((0, 1), 'SpidyEyeDebug',
                  "eye debug {} (off: normal 3D; same: both eyes show the left eye's picture, flat - a flicker test)"),
    # Update 27: ADDRESS FINDER, never persisted
    'address_finder': ((0, 1), 'SpidyAddressFinder',
                       'ADDRESS FINDER {} (off idle/stop; on ~60 s read-only scan, candidates only)'),
    # Update 28: EYE LOD (stereo_probe.cpp eyeLod), never persisted
    'eye_lod': ((0, 1), 'SpidyEyeLod',
                'EYE LOD {} (off: the eye lens default; on: the flat game\'s detail distances)'),
    # Update 32: shadow_camera (Update 31's SHADOW CAMERA test) retired: no visible effect.
    'hud': ((0, 1), 'SpidyWristHud', 'wrist hologram {} (0 off, 1 on)'),
    'hud_hand': ((0, 1), 'SpidyWristHudHand', 'wrist hologram on the {} wrist'),
    'hud_scale': ((0.5, 2), 'SpidyWristHudScale', 'wrist hologram size {}'),
    'sharpen': ((0, 200), 'SpidyEyeSharpen', 'headset sharpening {}% (0 off, 1-100 CAS, 101-200 strong)'),
    'reticles': ((0, 1), 'SpidyReticles', 'aim reticles {} (0 hidden, 1 shown)'),
    'hud_height': ((0, 25), 'SpidyWristHudHeight', 'wrist hologram {} cm over the wrist'),
    'hud_text': ((75, 175), 'SpidyWristHudText', 'wrist hologram text {}%'),
    'hud_theme': ((0, 5), 'SpidyWristHudTheme', 'wrist hologram theme {}'),
    'hud_text_color': ((0, 3), 'SpidyWristHudTextColor', 'wrist hologram text colour {}'),
    # Update 18 (include/spidy/web_visual.hpp web_style)
    'web_style': ((0, 4), 'SpidyWebStyle', 'web style {}'),
    'web_color': ((0, 5), 'SpidyWebColor', 'web colour {}'),
    # Update 19 (include/spidy/music_player.hpp, music_audio.hpp): the MUSIC page
    'music_volume': ((0, 100), 'SpidyMusicVolume', 'music volume {}%'),
    'music_visualizer': ((0, 4), 'SpidyMusicVisualizer', 'music visualizer {}'),
    'music_track': ((0, 65535), 'SpidyMusicTrack', 'music song {} (0 none)'),
    # Update 34.2: EYE AA's history kept at swing speed (eye_history::movedWeight), live
    'trail': ((0, 100), 'SpidyEyeTrail', 'EYE AA trail {}% at swing speed (0 none: sharpest motion, 100 full blend)'),
    # Update 34.2: ENGINE TAA's jitter (engine_taa::JitterMode) and its scale, live, never persisted
    'taa_jitter': ((0, 3), 'SpidyEngineTaaJitter', 'ENGINE TAA jitter {} (0 ours, 1 game camera, 2 pixels, 3 none)'),
    'taa_jitter_scale': ((0, 200), 'SpidyEngineTaaJitterScale', 'ENGINE TAA jitter scale {}% (100 as made)'),
    # Update 35: FAR SHADOWS (include/spidy/far_shadows.hpp), live, never persisted
    'far_shadows': ((0, 2), 'SpidyFarShadows',
                    'FAR SHADOWS {} (0 off, 1 eyes: far cascades for both eyes, 2 eyes+cache: plan B)'),
    # Update 36: EYE BLOOM (include/spidy/eye_bloom.hpp), live, never persisted
    'eye_bloom': ((0, 2), 'SpidyEyeBloom', "EYE BLOOM {} (0 off, 1 copy: the game view's bloom, 2 gate: plan B)"),
    # Update 36: SHARED LOD (include/spidy/shared_lod.hpp), live, never persisted
    'shared_lod': ((0, 2), 'SpidySharedLod',
                   "SHARED LOD {} (0 off, 1 game view's detail scale for the eyes, 2 higher: plan B)"),
    # ---- Update 37 (every one live unless it says RESTART; one sentence each) ----
    # The eyes' view gates (include/spidy/view_gates.hpp): SpidyViewGate(selector << 16 | value).
    'bloom_fx': ((0, 2), 'SpidyViewGate', 'BLOOM FX {} (0 off, 1 lens: removes the head-locked lens effects, 2 lens+: plan B)'),
    'lod_fade': ((0, 2), 'SpidyViewGate', 'LOD FADE {} (0 off: trees pop, 1 left eye fades them in, 2 both: plan B)'),
    'lod_reach': ((100, 300), 'SpidyViewGate', "LOD REACH {}% (the eyes keep full detail this much farther)"),
    'impostors': ((0, 1), 'SpidyViewGate', 'IMPOSTORS {} (1 far buildings as full models for the eyes, 0 the game\'s stand-ins)'),
    # RESTART: the eyes' occlusion is made when VR starts (no export: kept for the next start).
    'eye_occlusion': ((0, 1), None, 'EYE OCCLUSION {} (1 the eyes cull hidden objects, 0 off) - RESTART NOTICE: '
                      'takes effect the next time VR starts'),
    # 0.0.74 test 10 SM1STYLE: SpidyVR's eye anti-aliasing (the game's TAA in each eye, eyes at 67%), the
    # default. live.txt only (no hologram row); RESTART: decided when VR starts (run_game_vr reads sm1style_on()).
    'sm1style': ((0, 1), None, 'SM1STYLE {} (0 on: SpidyVR\'s eye anti-aliasing, the game\'s TAA in each eye at '
                 '67%, our FXAA, history and sharpen locked off; 1 off: the 0.0.72 eye picture) - RESTART NOTICE: '
                 'takes effect the next time VR starts'),
    # 0.0.76 VISUAL: the game's picture settings VR starts the game with (vr_display.SESSION_OFF, put back when the
    # game closes). live.txt only (no hologram row); RESTART: the game reads them at launch (run_game_vr reads
    # vr_aa_taa() and vr_textures_high()).
    # 0.0.76 SPIDY TAA: the eyes' anti-aliasing (include/spidy/vr_aa.hpp): our own per-eye TAA in the mod's pass, the
    # default; SMAA per eye, the no-shake fallback; game: the SM1STYLE / 0.0.72 picture as before.
    'vr_aa': ((0, 1, 2, 3), None, "VR AA {} (0 ours: SpidyVR's own TAA, one history per eye moved by that eye's own "
             "pose, the game's TAA kept off the eyes; 1 keep: the same with your own game Anti-Aliasing left as set; "
             '2 smaa: SMAA in each eye, no history so nothing can shake or ghost, a little more shimmer; 3 game: the '
             'old SM1STYLE picture, the game\'s TAA in each eye) - RESTART NOTICE: takes effect the next time VR starts'),
    'vr_textures': ((0, 1), None, "VR TEXTURES {} (0 high: Texture Quality at least High and Texture Filtering 16x "
                   'while VR runs, your own put back after; 1 keep: your own) - RESTART NOTICE: takes effect the next '
                   'time VR starts'),
    'vr_render': ((0, 1), None, "VR RENDER {} (0 native: SM1STYLE's eyes at their full size, the game's TAA with no "
                 "upscaling; 1 upscaled: SpidyVR's 67%, faster but softer) - RESTART NOTICE: takes effect the next "
                 'time VR starts'),
    # 0.0.76 SPIDY TAA TUNE (tools/run_game_vr.py apply_vr_aa): the eyes rendered larger and filtered down before our
    # TAA; off by default (the 509bdc9 run was GPU-bound at 45 new pictures/s on a 90 Hz headset: no headroom).
    # 0.0.76 A-depth TRACE D: 3 110, a test only (1.21x the pixels; never the default).
    'vr_ss': ((0, 1, 2, 3), None, "VR SS {} (0 off: the eyes at the headset's size, the default; 1 125: the eyes "
             "rendered at 125% per side and filtered down before SpidyVR's TAA, smoother windows but about a third "
             "more GPU work; 2 150: 150% per side, about twice the GPU work, only with frame rate to spare; 3 110: "
             "110% per side, 1.21x the pixels, a test) - RESTART NOTICE: takes effect the next time VR starts"),
    # 0.0.76 TEXTURE DETAIL (tools/run_game_vr.py apply_vr_aa, vr_picture_plan): surface detail in the eyes, no
    # sharpening; off by default, kept between sessions (RESTART). aniso: 16x anisotropic filtering on the material
    # samplers the game biases negatively and leaves trilinear (SpidyMipBiasStart, the game's mip bias kept); quality:
    # Texture Quality Very High (TextureQuality 3) while VR runs, yours put back after; on: both.
    'vr_texture_detail': ((0, 1, 2, 3), None, "VR TEXTURE DETAIL {} (1 on: more surface detail in the headset with "
                          "no sharpening - 16x anisotropic filtering on the game's material textures it leaves "
                          "trilinear and Texture Quality Very High while VR runs, a little more video memory; 2 "
                          "aniso: the filtering only; 3 quality: Very High textures only; 0 off, the default) - "
                          "RESTART NOTICE: takes effect the next time VR starts"),
    # 0.0.76 AO (tools/run_game_vr.py vr_picture_plan, vr_display.SESSION_OFF ambient_occlusion): the game's Ambient
    # Occlusion at XeGTAO (AmbientOcclusionQuality 3, CONFIRMED) while VR runs where the player's is Off; kept between
    # sessions (RESTART). 0.0.76 HARLEYS fix: OFF by default again - 0d48cf3's report (game-vr-20261102-233712) had
    # every eye AA value as the good 47cd349 runs and only Ambient Occlusion Off -> XeGTAO changed: XeGTAO's noise is
    # left for the game's TAA, which never runs on the eyes, so it shimmered as worse aliasing. vr_ao = on opts in.
    'vr_ao': ((0, 1), None, "VR AMBIENT OCCLUSION {} (1 on: the game's Ambient Occlusion at XeGTAO while VR runs if "
             "yours is Off, soft contact shading that gives the world depth but some shimmer in the eyes, a little GPU "
             "time, yours put back after; 0 off, the default: yours as set) - RESTART NOTICE: takes effect the next "
             "time VR starts"),
    # 0.0.76 SHADOW STABLE (include/spidy/shadow_stable.hpp, stereo_probe SpidyShadowStable): live, off by default.
    'vr_shadow_stable': ((0, 1), 'SpidyShadowStable', "VR SHADOW STABLE {} (1 on: the far building shadows are made "
                         "once a frame from your head's view and shared by both eyes, instead of the left eye "
                         "making them again, to stop them flickering; only changes anything with far_shadows at "
                         "eyes+cache, the default; 0 off, the default) - live, no restart needed"),
    # 0.0.76 FAR SHAKE (include/spidy/sm1style.hpp eyeJitterFor, gameViewJitter): live, never persisted.
    # 79.4 (t2188): a level, not on / off (include/spidy/jitter_check.hpp): 0 off, 1 low (about 0.10 px), 2 med (0.22 px, the
    # default), 3 full (0.44 px), 4 e5d2746 (0.88 px, the old walk; here only). 'on' is full. Live; the hologram's EYE JITTER row.
    'vr_jitter': ((0, 4), 'SpidyVrJitterLevel', "VR JITTER {} (0 off: one fixed offset, no far shake, rougher edges; 1 low, "
                 "about 0.10 px; 2 med, 0.22 px, the default; 3 full, 0.44 px, the sharpest the far shake allowed; "
                 "4 e5d2746, 0.88 px, the old walk) - live, no restart needed"),
    'vr_game_jitter': ((0, 1), 'SpidyVrGameJitter', "VR GAME JITTER {} (1 off, the default since 0.0.76 JITTER "
                      "FIX: the game's own unseen head views give the lens no jitter instead of feeding its stored "
                      "jitter back in, which doubled it and flipped it upside down; 0 keep: c71a59c's doubled jitter, "
                      "to compare) - live, no restart needed"),
    # 0.0.76 SFX DIAG (src/sfx_win.cpp, game_xr SpidySfxLayer): a diagnostic, live, never persisted.
    'vr_sfx_layer': ((0, 1), 'SpidySfxLayer', "VR SFX LAYER {} (0 on, the default; 1 off: only the mod's own XAudio2 "
                     "sound effects are stopped, the game's audio and music untouched, to tell whether a strange "
                     "sound is ours) - live, no restart needed"),
    # 0.0.76 A-depth (include/spidy/taa_depth.hpp, native_eye_gpu.cpp drawHistory): live, never persisted.
    'vr_taa_depth': ((0, 1, 2), 'SpidyVrTaaDepth', "VR TAA DEPTH {} (1 on: SpidyVR's TAA history is turned with the "
                     "eyes' depth, so windows and building edges keep their history as your head moves; 0 off, the "
                     "default: the head turn only, as 509bdc9; 2 auto: on once the TAA WATCH depth log has CONFIRMED "
                     "the eye depth; either way the depth is only used once its convention check has passed, and an eye pair "
                     "missing either eye's depth is turned by the head alone) - live, no restart needed"),
    # 0.0.76 SEAM TRACE (native_eye_gpu SpidyVrTaaSeam, taa_depth_trace.hpp): a read-only diagnostic, never persisted.
    'vr_taa_seam': ((0, 1), 'SpidyVrTaaSeam', "VR TAA SEAM {} (1 on: a read-only trace of SpidyVR's TAA at sharp "
                    "edges - the eye picture before the TAA against what it shows, by angle and distance, and the "
                    "bright frame edges' history age, weight and rejection - with vr_taa_depth off too, where it "
                    "reads the eyes' depth for the trace alone; 0 off, the default; the picture is the same either "
                    "way) - live, no restart needed"),
    # 0.0.76 TAA JITTER (native_eye_gpu SpidyVrTaaJitter, game_xr's eye_taa::step): a diagnostic, never persisted.
    'vr_taa_jitter': ((0, 3), 'SpidyVrTaaJitter', "VR TAA JITTER {} (a test of SpidyVR's own Halton sub-pixel step "
                     "only - on the 16-step walk, the default; off no step; fixed one constant offset; half the same "
                     "walk at half size - while SPIDY TAA, each eye's history and the game's jitter stay as they "
                     "are) - live, no restart needed"),
    # 0.0.76 TAA STILL (taa_still.hpp, SpidyVrTaaStill, thousandths): never persisted; unset is the build's own.
    'vr_taa_still': ((0.6, 0.99), 'SpidyVrTaaStill', "VR TAA STILL {} (SPIDY TAA's history share with a still head "
                    "only, in place of this build's own 0.9 - C-still094 0.94 - with the moving share 0.6 and "
                    "everything else unchanged) - live, no restart needed"),
    'history_cut': ((25, 400), 'SpidyEyeHistoryCut', 'HISTORY CUT {}% (lower drops old history sooner when you move: fewer trails; higher keeps it longer: smoother, more trail)'),
    'aa_quality': ((0, 1), 'SpidyEyeAAQuality', 'AA QUALITY {} (0 FXAA, 1 strong FXAA: smoother edges, a little softer)'),
    # The ring on the wrist (health_ring::Place).
    'ring_face': ((0, 1), 'SpidyRingFace', 'RING FACE {} (1 flat on the web shooter, fading as it turns away; 0 faces your eyes)'),
    'ring_offset': ((0, 150), 'SpidyRingOffset', 'RING OFFSET {} mm (how far the ring sits out from the wrist)'),
    'ring_tilt': ((-60, 60), 'SpidyRingTilt', 'RING TILT {} degrees (tips the flat ring toward or away from you)'),
    # Gadgets by gesture, fired through the game's own gadget input (combat_input.hpp).
    'combat': ((0, 1), 'SpidyCombat', 'GADGET GESTURES {} (0 off: the triggers only swing and shoot webs)'),
    'tap_ms': ((100, 800), 'SpidyCombatTapMs', 'TAP TIME {} ms (a trigger pull shorter than this is a tap: the web ball)'),
    'gesture_ms': ((300, 3000), 'SpidyCombatGestureMs', 'GESTURE TIME {} ms (how long a held trigger waits for a gadget move)'),
    'grabber_slot': ((0, 4), 'SpidyGrabberSlot', 'WEB GRABBER button {} (0 off, 1 RB+A, 2 RB+B, 3 RB+X, 4 RB+Y; candidate)'),
    'sonic_slot': ((0, 4), 'SpidySonicSlot', 'SONIC BURST button {} (0 off, 1 RB+A, 2 RB+B, 3 RB+X, 4 RB+Y; candidate)'),
    'upshot_slot': ((0, 4), 'SpidyUpshotSlot', 'UPSHOT button {} (0 off, 1 RB+A, 2 RB+B, 3 RB+X, 4 RB+Y; candidate)'),
    'ricochet_slot': ((0, 4), 'SpidyRicochetSlot', 'RICOCHET WEB button {} (0 off, 1 RB+A, 2 RB+B, 3 RB+X, 4 RB+Y; candidate)'),
    'yank_speed': ((50, 500), 'SpidyYankSpeed', 'YANK SPEED {} cm/s (how fast the hand pulls back to fire the Web Grabber)'),
    'upshot_speed': ((50, 500), 'SpidyUpshotSpeed', 'UPSHOT SPEED {} cm/s (how fast the upward swing must be)'),
    'upshot_low': ((0, 60), 'SpidyUpshotLow', 'UPSHOT LOW {} degrees (how far below level the wrist must aim first)'),
    'flick_speed': ((50, 500), 'SpidyFlickSpeed', 'FLICK SPEED {} cm/s (the forward wrist flick for the Ricochet Web)'),
    'sonic_gap': ((5, 60), 'SpidySonicGap', 'SONIC GAP {} cm (how close the hands must be for the Sonic Burst)'),
    'sonic_reach': ((5, 70), 'SpidySonicReach', 'SONIC REACH {} cm (how far forward the hands must be for the Sonic Burst)'),
    'punch': ((0, 1), 'SpidyPunch', 'HAND HITS {} (1 a fast hand is a punch: the game\'s attack, with a buzz)'),
    'punch_speed': ((100, 800), 'SpidyPunchSpeed', 'PUNCH SPEED {} cm/s (how fast a hand must move to punch)'),
    'aim_steer': ((0, 1), 'SpidyAimSteer', 'LOCK-ON {} (1 the wrist aim steers the game\'s lock-on; candidate)'),
    'aim_cone': ((0, 60), 'SpidyAimCone', 'AIM CONE {} degrees (how far off the wrist may point and still lock)'),
    'lock_stick': ((0, 45), 'SpidyLockStick', 'LOCK STICK {} degrees (how far the aim must move to switch target)'),
    'looseness': ((50, 200), 'SpidyLooseness', 'LOOSENESS {}% (every gesture threshold at once: higher is more forgiving)'),
    # Web strands (web_visual.hpp).
    'web_physics': ((0, 1), 'SpidyWebPhysics', 'WEB PHYSICS {} (1 strands fly, wiggle and bend; 0 straight lines)'),
    'web_wiggle': ((0, 300), 'SpidyWebWiggle', 'WEB WIGGLE {}% (how much a strand ripples as it flies)'),
    'web_bend': ((0, 300), 'SpidyWebBend', 'WEB BEND {}% (how much a strand sags and bows when you move)'),
    # Heal and walls.
    'heal': ((0, 1), 'SpidyHeal', "HEAL {} (1 right stick down heals; also holds the stick's up-zip back)"),
    'heal_hold_ms': ((50, 1000), 'SpidyHealHold', 'HEAL HOLD {} ms (how long the stick stays down before healing)'),
    'wall_crawl': ((0, 1), 'SpidyWallCrawl', "WALL CRAWL {} (1 the game's own crawl lays the body on walls, 0 the old stand-on-walls; candidate)"),
    'hand_climb': ((0, 1), 'SpidyHandClimb', 'HAND CLIMB {} (1 pull yourself along walls hand over hand; 0 the stick: plan B)'),
    'climb_pull': ((25, 300), 'SpidyClimbPull', 'CLIMB PULL {}% (how far a hand pull moves you)'),
    'climb_grip': ((0, 2), 'SpidyClimbGrip', 'CLIMB GRIP {} (0 grip, 1 trigger, 2 either holds the wall)'),
    # The MIRROR (vr_mirror.hpp; also on the hologram's VR SETTINGS page).
    'mirror': ((0, 1), 'SpidyMirror', 'MIRROR {} (1 your tracked head and hands reflected in front of you; 0 off costs nothing)'),
    'mirror_distance': ((50, 300), 'SpidyMirrorDistance', 'MIRROR DISTANCE {} cm (how far in front the mirror stands)'),
    'mirror_size': ((25, 200), 'SpidyMirrorSize', 'MIRROR SIZE {}% (100 life size)'),
    'mirror_spot': ((0, 2), 'SpidyMirrorSpot', 'MIRROR SPOT {} (0 left, 1 centre, 2 right of where it was placed)'),
    'mirror_anchor': ((0, 1), 'SpidyMirrorAnchor', 'MIRROR ANCHOR {} (0 playspace: travels with you, 1 world: pinned in the city)'),
    'mirror_style': ((0, 1), 'SpidyMirrorStyle', 'MIRROR STYLE {} (0 see-through figure, 1 panel with a dark backing: plan B)'),
    'mirror_recentre': ((0, 1), 'SpidyMirrorRecentre', 'MIRROR RECENTRE {} (change it, 0 or 1, to place the mirror in front of you again now)'),
    # Update 37: the WORLD LOG tracers (world_trace.hpp: read-only, silent, on by default) and BLOOD SPLATTER.
    'world_log': ((0, 1), 'SpidyWorldLog', 'WORLD LOG {} (1 quietly notes NPC talk, spawns and missions into the reports; 0 stops it)'),
    'npc_log': ((0, 1), 'SpidyWorldLogKind', 'NPC LOG {} (1 notes who spoke near you and whether you looked at them)'),
    'spawn_log': ((0, 1), 'SpidyWorldLogKind', 'SPAWN LOG {} (1 notes what appeared and vanished around you)'),
    'mission_log': ((0, 1), 'SpidyWorldLogKind', 'MISSION LOG {} (1 notes missions and objectives starting and stopping)'),
    'blood_splatter': ((0, 200), 'SpidyBloodSplatter', 'BLOOD SPLATTER {}% (0 off costs nothing; 100 a short splash where your punch meets a near enemy; 150+ BRUTAL; 200 EXTREME)'),
    'blood_visor': ((0, 1), 'SpidyBloodVisor', 'VISOR DROPS {} (EXTREME only: 1 a few drops land on your visor after a close hit and run off; 0 none, the default)'),
    # Update 38.5 EXTRAS (extras385.hpp), each 0 by default; the cheats start OFF every session.
    'invincible': ((0, 1), 'SpidyInvincible', 'INVINCIBLE {} (1 keeps your health topped up; one-shot and scripted deaths still happen)'),
    'double_health': ((0, 1), 'SpidyDoubleHealth', 'DOUBLE HEALTH {} (1 every hit takes half the health it would, for every hero, a blow past your health still downs you; 0 off, the default; live, no restart)'),  # 0.0.76 DOUBLE HEALTH
    'fly_mode': ((0, 3), 'SpidyFlyMode', 'FLY MODE {} (0 off, 1 slow, 2 normal, 3 fast: free flight in the air, jump to take off)'),
    'fly_vignette': ((0, 1), 'SpidyFlyVignette', 'FLY VIGNETTE {} (1 darkens the edges of your view while you fly fast, for comfort)'),
    'fly_roll': ((0, 2), 'SpidyFlyRoll', 'FLY ROLL {} (0 off, 1 comfort: the view stays level and only the body rolls - fly_classic tilts up to 45 degrees with a dark edge - 2 full roll; needs a restart)'),
    'fly_roll_speed': ((30, 180), 'SpidyFlyRollSpeed', 'FLY ROLL SPEED {} (degrees a second the right stick rolls you while flying)'),
    'fly_auto_level': ((0, 1), 'SpidyFlyAutoLevel', 'FLY AUTO LEVEL {} (1 levels the roll back when you let go of the stick)'),
    'van_no_flips': ((0, 1), 'SpidyVanNoFlips', "VAN NO FLIPS {} (0 on: realistic flips turn off by themselves while you drive the van or a Batmobile so sharp turns don't roll you; 1 off: keeps your REALISTIC FLIPS choice; live, no restart)"),  # 0.0.74 test 10
    'car_collision': ((0, 1), 'SpidyCarCollision', "CAR COLLISION {} (0 on: you can't walk through the Batmobile or the van; 1 off: lets you pass through like before; live, no restart)"),  # 0.0.74 test 10
    'fly_hold': ((0, 1), 'SpidyFlyHold', "FLY HOLD {} (0 on: hold a grip for half a second in the air, or with a hand up on the ground, to start flying and you keep flying when you let go; 1 off: flight starts by itself as before; live, no restart)"),  # 0.0.74 test 10 FLY FEEL
    'fly_steer': ((0, 1), 'SpidyFlySteer', "FLY STEER {} (0 on: a raised hand and the right stick climb toward your body's up even upside down or sideways, with smoother turns; 1 off: always the world's up as before; live, no restart)"),  # 0.0.74 test 10 FLY FEEL
    'fly_flips': ((0, 1), 'SpidyFlyFlips', "FLY FLIPS {} (0 on: your REALISTIC FLIPS react more readily while you fly, driving still turns them off; 1 off: keeps your own flip rows; live, no restart)"),  # 0.0.74 test 10 FLY FEEL
    'fly_look_up': ((0, 1), 'SpidyFlyLookUp', "FLY LOOK UP {} (0 on, the default: a tap of Y while flying smoothly pans your view and your arms up toward your body's head, so lying flat you look ahead instead of down, off each session until you tap it, another tap pans back; 1 off: no Y switch, and a value it can't read is off too; live, no restart)"),  # 0.0.74 test 10 FLY FEEL
    'fly_classic': ((0, 1), 'SpidyFlyClassic', "FLY CLASSIC {} (off, the default: flyers take off with both hands straight up or A held and hover still until you move: the left stick moves and strafes the way you look, the right stick up or down climbs or sinks, an arm reached out flies you along it, full forward is SUPERSONIC, B brakes, held Y rights you and the right stick's left or right rolls your body; on: the 0.0.75 flight with grip to take off, the poses and trigger thrust; live, no restart)"),  # HERO VR 0.0.76 FLIGHT
    'symbiote_look': ((0, 1), 'SpidySymbioteLook', 'SYMBIOTE LOOK {} (1 black goo hands, symbiote webs and a black mirror; not the game suit)'),
    'prompt_handling': ((0, 1), 'SpidyPromptHandling', 'PROMPT HANDLING {} (0 manual PAD MODE; 1 auto, which needs the prompts hooked: not yet in SM2)'),
    'gesture_moves': ((0, 2), 'SpidyGestureMoves', 'GESTURE MOVES {} (0 off; 1 TRAINING draws the picked move path in the air (TRAIN MOVE) and names each move, sends nothing; 2 ON sends abilities, parry and wings)'),
    # Update 37 performance pass (perf37.hpp).
    'holo_reuse': ((0, 1), 'SpidyHoloReuse', 'HOLO REUSE {} (1 redraws the hologram every other frame while it sits still, to save CPU; 0 every frame)'),
    # ---- Update 37.2 (live; one sentence each) ----
    'eye_temporal': ((0, 1), 'SpidyEyeAaStart', 'EYE AA AT START {} (1 EYE AA goes on when the game starts, 0 it starts off)'),
    'wall_body': ((0, 1), 'SpidyWallBody', 'WALL BODY {} (1 your drawn body lies against a wall instead of standing out from it)'),
    'zip_strike': ((0, 1), 'SpidyZipStrike', 'ZIP STRIKE {} (1 a punch at an enemy 5-10 m away zips you to them)'),
    'web_yank': ((0, 1), 'SpidyWebYank', 'WEB YANK {} (1, the 38.3 default: with an enemy webbed by GRAB WEB, a pull back yanks him; 0 off)'),
    'yank_slot': ((0, 7), 'SpidyYankSlot', 'WEB YANK button {} (0 off: a grab-web pull sends the Grabber input as in 38.4, 1 RB+A, 2 RB+B, 3 RB+X, 4 RB+Y, 5 RB hold, 6 Y alone, 7 Y hold: the default, the game\'s hold Triangle)'),
    'npc_fade': ((0, 2), 'SpidyNpcFade', "NPC NEAR FADE {} (0 game: people near you fade as on the flat screen, 1 off: they stay, 2 switch only; candidate)"),
    # COLOR / ATMOSPHERE (eye_color.hpp; the hologram's COLOR page), both eyes alike, default OFF.
    'color_fx': ((0, 1), 'SpidyColorFx', 'COLOR FX {} (1 the colour grade below is drawn on both eyes; 0 the game\'s own colours)'),
    'color_filter': ((0, 11), 'SpidyColorFilter', 'FILTER {} (a look: none, vivid, golden, neon, raimi, noir, animated (the 90s cartoon), metropolis, smallville, gotham, cyberpunk or synthwave)'),
    # Update 38.5: 90s ANIMATED's own (eye_color.hpp toon), live; nothing under another filter.
    'color_cartoon': ((0, 100), 'SpidyColorCartoon', 'CARTOON STRENGTH {}% (90s ANIMATED: how flat and painted it looks, and how bold the ink lines are)'),
    'color_outlines': ((0, 1), 'SpidyColorOutlines', 'OUTLINES {} (90s ANIMATED: 1 dark ink lines around shapes, the same in both eyes; 0 none)'),
    'color_bands': ((3, 5), 'SpidyColorBands', 'BANDS {} (90s ANIMATED: how many flat shades each colour gets; 3 the most cartoony)'),
    'color_strength': ((0, 100), 'SpidyColorStrength', 'STRENGTH {}% (how much of the filter is mixed in)'),
    'exposure': ((-2, 2), 'SpidyExposure', 'EXPOSURE {} EV (brighter or darker before contrast and saturation; 0 the game\'s)'),
    'contrast': ((50, 150), 'SpidyContrast', 'CONTRAST {}% (100 the game\'s; higher deeper shadows and brighter highlights)'),
    'saturation': ((0, 200), 'SpidySaturation', 'SATURATION {}% (100 the game\'s; 0 black and white)'),
    'vibrance': ((0, 100), 'SpidyVibrance', 'VIBRANCE {}% (lifts dull colours more than strong ones, sparing skin tones)'),
    'warmth': ((-100, 100), 'SpidyWarmth', 'WARMTH {} (above 0 warmer orange, below 0 cooler blue)'),
    'tint': ((-100, 100), 'SpidyTint', 'TINT {} (above 0 toward magenta, below 0 toward green)'),
    'vignette': ((0, 100), 'SpidyVignette', 'VIGNETTE {}% (darkens the lens edges; 0 off, fixed to the lens)'),
    # FOVEATED (EXPERIMENTAL, foveation.hpp): D3D12 VRS tier 2 on the eye passes, default OFF.
    'foveated': ((0, 3), 'SpidyFoveated', 'FOVEATED {} (EXPERIMENTAL: off, light, balanced or aggressive lower-rate lens edges for FPS)'),
    'fovea_inner': ((50, 150), 'SpidyFoveaInner', 'INNER SIZE {}% (the full-detail middle of each lens; bigger is safer, smaller faster)'),
    'fovea_debug': ((0, 1), 'SpidyFoveaDebug', 'FOVEATED DEBUG {} (1 tints the zones green, yellow and red to check them)'),
    # ---- Update 38: the COMBAT settings (combat38.hpp; the hologram's VR SETTINGS page), all live,
    # each 0 the recommended fix and the others its plan B. ----
    'crawl_cap': ((0, 2), 'SpidyCrawlCap', 'CRAWL CAP {} (0 auto: crouch only under a ceiling below 1.6 m, never in a fight; 1 also on the crawl flag; 2 off)'),
    'zip_mode': ((0, 3), 'SpidyZipMode', 'ZIP MODE {} (0 SpidyVR: a fist thrown at the enemy you look at lunges, 1 both, 2 distance: an enemy 3-20 m away, 3 aimed: your wrist on an enemy)'),
    'aim_assist': ((0, 3), 'SpidyAimAssist', "BALL AIM {} (0 smart: the enemy nearest your aim by angle weighted by distance, at his chest, kept 0.35 s; 1 38.1's SpidyVR line; 2 within 20 degrees; 3 off)"),
    'ball_look': ((0, 3), 'SpidyBallLook', 'BALL LOOK {} (0 ours: one mod web ball per press from the pulled wrist, bent to the enemy by AIM STRENGTH, no game ball, Version 0.0.2; 1 wrist: the game\'s own ball from the wrist, 38.5\'s; 2 glob: that plus our white glob; 3 game only: the game\'s ball where the game puts it)'),
    'punch_mode': ((0, 3), 'SpidyPunchMode', 'PUNCH MODE {} (0 targeted: a real outward punch with an enemy in reach or locked only; 1 both as 38.1; 2 fast punches only; 3 a hand touching an enemy only)'),
    'ring_anchor': ((0, 2), 'SpidyRingAnchor', "RING ANCHOR {} (0 wrist: the health ring pinned to the drawn hand's web shooter; 1 hand: 38.1's tracked hand; 2 world: as 37.2 drew it)"),
    'holo_open': ((0, 3), 'SpidyHoloOpen', "HOLO OPEN {} (0 forearm: point at your other forearm and pull the trigger; 1 palm look: looking opens it; 2 click: Update 20's trigger click; 3 F8 only; the hand at the forearm never reaches the game)"),
    'wall_tilt': ((0, 1), 'SpidyWallTilt', 'WALL TILT {} (0 safe: the view levels on death or respawn and off a wall past 60 degrees; 1 off)'),
    'web_rope': ((0, 1), 'SpidyWebRope', 'WEB ROPE {} (0 the swing web a thick bending rope, 1 the 37.2 frayed fibre)'),
    # Update 38, the SpidyVR fold-in
    'lunge': ((0, 1), 'SpidyLunge', "LUNGE {} (0 game button: the game's own web strike, 1 SpidyVR move: the swing bridge flies you to him, EXPERIMENTAL)"),
    'ball_fire': ((0, 1), 'SpidyBallFire', 'BALL FIRE {} (0 press: the web ball the moment the trigger goes down, 1 release: on letting go, as 37.2)'),
    # Update 38.1 (run38/DIAGNOSIS.md): each fix 0, its plan B the others; all live.
    'aim_axis': ((0, 2), 'SpidyAimAxis', "AIM AXIS {} (0 hand -Y: balls, punches and blood aim along the hand like the swing webs; 1 the controller's aim pose; 2 38's grip -Z)"),
    'ring_layer': ((0, 2), 'SpidyRingLayer', "RING LAYER {} (0 hold: the ring and hologram never hidden, a bad pose keeps the last good one; 1 newest: 38.1, hidden in a stale picture (it flickered); 2 image: as 38)"),
    'lunge_from': ((0, 2), 'SpidyLungeFrom', 'LUNGE FROM {} (0 2.5 m: nearer swings punch; 1 1.3 m as 38; 2 4 m)'),
    'lunge_speed': ((0, 2), 'SpidyLungeSpeed', 'LUNGE SPEED {} (0 2.2 m/s; 1 2.6 as 38; 2 1.9)'),
    'lunge_aim': ((0, 1), 'SpidyLungeAim', 'LUNGE AIM {} (0 steady: only at a visible enemy you look at, held 0.5 s; 1 as 38)'),
    'punch_angle': ((0, 2), 'SpidyPunchAngle', 'PUNCH ANGLE {} (0 wide: cos 0.2; 1 cos 0.35 as 38; 2 any direction)'),
    'ball_lead': ((0, 1), 'SpidyBallLead', "BALL LEAD {} (0 on target: no target, the RB at once; 1 always: every shot's RB waits 30 ms)"),
    'blood_look': ((0, 2), 'SpidyBloodLook', 'BLOOD LOOK {} (0 brutal: 2.2 s, 3-8 cm dark drops, an 8 s floor pool and blood on your glove; 1 big as 38.1; 2 37 small; blood_splatter still sets how much, default off)'),
    # Update 38.2 (run381/DIAGNOSIS.md): each fix 0, its plan B the others; all live.
    'melee_anim': ((0, 2), 'SpidyMeleeAnim', "MELEE ANIM {} (0 every hit: each blow its own short X tap at once, stick neutral, 0.13 s apart at most (Version 0.0.4); 1 game: as 38.1, chained X may kick; 2 spaced: 0.0.3's punch only, at least 0.65 s apart, fast blows ride one tap)"),
    'gadget_keys': ((0, 2), 'SpidyGadgetKeys', 'GADGET KEYS {} (0 38.2: Grabber RB+B (CONFIRMED), Sonic RB+X, Upshot RB+Y, Ricochet RB+A (CANDIDATE); 1 game default: Grabber RB+X, Sonic RB+B; 2 custom: grabber_slot ... ricochet_slot)'),
    'grab_web': ((0, 2), 'SpidyGrabWeb', 'GRAB WEB {} (0 assist: a grip web within 12 degrees of an enemy sticks to him, pull back to yank; 1 exact: 38.2\'s ray hit; 2 off)'),
    'mirror_look': ((0, 1), 'SpidyMirrorLook', "MIRROR LOOK {} (0 suit: a Spider-Man on your solved body pose in colours read from the eye images; 1 figure: 37's stand-in)"),
    'gadget_feel': ((0, 1), 'SpidyGadgetFeel', 'GADGET FEEL {} (0 easy: simpler, looser gadget moves, any order, a buzz when one is recognised; 1 38.1 strict)'),
    # ---- Update 38.3 (combat38.hpp's lookLock ... gadgetHint, codes 5325-5328), each 0 the fix ----
    'look_lock': ((0, 1), 'SpidyLookLock', 'LOOK LOCK {} (0 quick: the lock moves to the enemy you look straight at for 0.15 s; 1 steady: 38.2\'s)'),
    'strike_steer': ((0, 1), 'SpidyStrikeSteer', 'STRIKE STEER {} (0 to lock: the zip strike and jump go to your locked enemy; 1 off: 38.2\'s)'),
    'far_windows': ((0, 3), 'SpidyFarWindowsOption', 'FAR WINDOWS {} (0 2x, 1 3x, 2 1.5x the eyes\' building detail reach so night windows light sooner; 3 game; costs GPU)'),
    'gadget_hint': ((0, 1), 'SpidyGadgetHint', 'GADGET HINT {} (0 on: the gadget\'s name at your wrist as it fires and a Sonic aim tip after a miss; 1 off)'),
    # ---- Version 0.0.2 (combat38.hpp's aimStrength, ballHit, codes 5329-5330), for BALL LOOK OURS ----
    'aim_strength': ((0, 4), 'SpidyAimStrength', 'AIM STRENGTH {} (0 strong: a 45 degree cone (70 near), the lock to 90, homing and lead (Version 0.0.4; was 28); 1 max: 65 degrees, homes hardest; 2 off: straight; 3 low; 4 normal)'),
    'ball_hit': ((0, 1), 'SpidyBallHit', 'BALL HIT {} (0 ours only: a hit buzzes and splashes; 1 +game web: also asks the game for its web ball at the enemy, EXPERIMENTAL)'),
    # Version 0.0.3
    'rope_grab': ((0, 1), 'SpidyRopeGrab', 'ROPE GRAB {} (0 off; 1 on: grip to rope an enemy 3-9 m away; he is not moved yet, EXPERIMENTAL)'),
    'rope_strength': ((0, 2), 'SpidyRopeStrength', 'ROPE STRENGTH {} (0 normal; 1 low; 2 strong)'),
    'wall_stick': ((0, 2), 'SpidyWallStick', 'WALL STICK {} (0 off; 1 low health only; 2 always: a web net where a thrown or punched enemy hits, EXPERIMENTAL)'),
    'auto_perf': ((0, 1), 'SpidyAutoPerf', 'AUTO PERFORMANCE {} (0 off: your values back exactly; 1 on: lowers live graphics when frames drop, EXPERIMENTAL)'),
    'perf_target': ((0, 4), 'SpidyPerfTarget', 'TARGET FPS {} (0 auto: the headset rate; 1 72; 2 80; 3 90; 4 120)'),
    'perf_floor': ((0, 2), 'SpidyPerfFloor', 'QUALITY FLOOR {} (0 medium; 1 high; 2 low)'),
    'perf_status': ((0, 1), 'SpidyPerfStatus', 'SHOW STATUS {} (0 on; 1 off)'),
    # Version 0.0.4
    'iron_man': ((0, 1), 'SpidyShooterType', 'IRON MAN ABILITIES {} (0 off: Spider-Man; 1 on: palm repulsor blasts and, both triggers held, a chest beam every 30 s; no web of any kind (no swing, zip, web shooter, gadgets, grab or rope); blasts and beam do real damage; one hero at a time, EXPERIMENTAL)'),
    'mirror_view': ((0, 1), 'SpidyMirrorView', 'MIRROR VIEW {} (0 off; 1 test: a small picture of you in your suit, low in your view, made when VR starts: RESTART to run it; needs BODY ON; it turns itself OFF on any problem, EXPERIMENTAL)'),
    # Version 0.0.5
    'hero_height': ((0, 4), 'SpidyHeroHeight', 'HERO HEIGHT {} (0 1.00x: your size; 1 1.15x; 2 1.30x; 3 1.45x; 4 1.60x: the VR body grows for a big skin like Hulk, live)'),
    'hero_damage': ((0, 1), 'SpidyHeroDamage', 'WEB BALL DAMAGE {} (0 off; 1 on: Spider-Man\'s web ball hits ask the game for damage directly; the heroes\' hits always do, EXPERIMENTAL)'),
    'punch_sense': ((0, 3), 'SpidyPunchSense', 'PUNCH SENSITIVITY {} (0 forgiving: slow, sloppy jabs count; 1 max; 2 0.0.4; 3 strict, live)'),
    'sfx_volume': ((0, 4), 'SpidySfxVolume', 'SFX VOLUME {} (0 100%; 1 75%; 2 50%; 3 25%; 4 off: the mod\'s own sounds, live)'),
    'supersonic': ((0, 1), 'SpidySupersonic', 'SUPERSONIC {} (0 on; 1 off: in FLY MODE, both hands out and the left stick forward is a sonic boom dash, live)'),
    'supersonic_speed': ((0, 3), 'SpidySupersonicSpeed', 'SUPERSONIC SPEED {} (0 2x; 1 1.5x; 2 2.5x; 3 3x the FAST fly speed, live)'),
    # Version 0.0.6 (Update 39.0): one hero toggle at a time (turning one on turns the others off)
    'daredevil': ((0, 2), 'SpidyDaredevil', 'DAREDEVIL ABILITIES {} (0 off; 1 on with TAP sonar (0.0.83: sonar look for 2.5 s after a baton strike); 2 on with ALWAYS sonar (0.0.82); a baton in each hand, the trigger throws it (strong aim assist, bounces to 2 more enemies within 5 m, always comes back), punches hit DAREDEVIL PUNCH times harder, sonar colours; no web of any kind; one hero at a time, EXPERIMENTAL, live)'),
    'hulk': ((0, 1), 'SpidyHulk', 'HULK ABILITIES {} (0 off; 1 on: the charged jump (hold A) goes 4x as high and far, a punch knocks a normal enemy out, brutes take 2-3; no web of any kind; one hero at a time, EXPERIMENTAL, live)'),
    'daredevil_punch': ((0, 4), 'SpidyDaredevilPunch', 'DAREDEVIL PUNCH {} (0 3x; 1 1x; 2 2x; 3 4x; 4 5x a normal punch, live)'),
    # Version 0.0.62
    'hit_indicator': ((0, 1), 'SpidyHitIndicator', 'HIT INDICATOR {} (0 off; 1 on: a brief white X where your punches, batons, blasts and webs land, live)'),
    'hand_flips': ((0, 1), 'SpidyHandFlips', 'HAND FLIPS {} (0 on: hand swings add to REALISTIC FLIPS as in 0.0.6; 1 off: moving your hands never starts a flip, live)'),
    'lens_flares': ((0, 1), 'SpidyLensFlares', 'LENS FLARES {} (0 game: the game\'s own setting; 1 off in vr: the game\'s lens flares off while VR runs, put back after; RESTART)'),
    'punch_hits': ((0, 2), 'SpidyPunchHits', 'PUNCH HITS {} (0 game + instant: a small blow lands the moment your fist touches, as SpidyVR, and the game\'s move still plays; 1 game move: the X only, as 0.0.6; 2 instant only: no game move, live)'),
    'beacons_vision': ((0, 1), 'SpidyBeaconsVision', 'BEACONS IN VISION {} (0 on: DAREDEVIL\'s sonar keeps bright coloured beacons and markers in colour, outlined and pulsing; 1 off: 0.0.6\'s sonar, live)'),
    'foe_track': ((0, 1), 'SpidyFoeTrack', 'ENEMY TRACKING {} (0 live: enemies by their world positions, 30 a second; 1 0.0.6: by their offset from you, 10 a second, live)'),
    # Version 0.0.7 HERO PROFILES (one hero toggle at a time with the 0.0.6 ones; each off by default)
    'batman': ((0, 1), 'SpidyBatman', 'BATMAN ABILITIES {} (0 off; 1 on: hold a trigger and a batarang appears in that hand, let go to throw it on a slight curve (strong aim assist, BATARANG CHAIN rolls to bounce on, 3 enemies at most, always comes back), the trigger aimed above level with no enemy in your sights fires the grapple gun up to a rooftop or ledge, both arms out in the air glide on the cape (dip an arm to turn, tuck to dive, raise them to pull up, drop them to let go), grip at the front of the belt for a smoke pellet and let go to throw it (it bursts into smoke, a look only); no web of any kind and no flight; one hero at a time, EXPERIMENTAL, live)'),
    'wolverine': ((0, 1), 'SpidyWolverine', 'WOLVERINE ABILITIES {} (0 off; 1 on: hold the trigger for that hand\'s claws (their sweep hits), health climbs back 3 s after a hit (never a revive, never past the game\'s cap); no web of any kind; one hero at a time, EXPERIMENTAL, live)'),
    'superman': ((0, 1), 'SpidySuperman', 'SUPERMAN ABILITIES {} (0 off; 1 on: both triggers burn HEAT VISION along your gaze, with a hand at your mouth COLD BREATH (damage and a frosty look only: nobody freezes), punches hit harder, FLY MODE\'s SUPERSONIC is his speed; no web of any kind; one hero at a time, EXPERIMENTAL, live)'),
    'punisher': ((0, 1), 'SpidyPunisher', 'PUNISHER ABILITIES {} (0 off; 1 on: a pistol on each hip and a sawed-off on your back, grip at the holster to draw, let go there to holster; each trigger fires its own gun; no web of any kind; one hero at a time, EXPERIMENTAL, live)'),
    'batarang_chain': ((0, 4), 'SpidyBatarangChain', 'BATARANG CHAIN {} (0 25%; 1 50%; 2 75%; 3 100%; 4 off: each batarang hit\'s chance to bounce on, 3 enemies at most, live)'),
    'easy_reload': ((0, 1), 'SpidyEasyReload', 'EASY RELOAD {} (0 auto: an empty gun refills by itself; 1 realistic: flick the gun down to drop the magazine (or open the sawed-off), touch your hip to reload, live)'),
    'holster_hands': ((0, 1), 'SpidyHolsterHands', 'HOLSTER HANDS {} (0 same side: each hand draws only from its own hip; 1 either hand: cross draws too; the back is either hand\'s, live)'),
    'baton_holsters': ((0, 1), 'SpidyBatonHolsters', 'BATON HOLSTERS {} (0.0.72: always on whatever the value - DAREDEVIL\'s batons worn on the back, grip over a shoulder to draw, let go there to holster; no trigger spawn, live)'),
    'baton_look': ((0, 2), 'SpidyBatonLook', 'BATON LOOK {} (0 classic: the old red bar, as 0.0.63; 1 club: the 0.0.7 billy club; 2 model: the two converted batons in Models\\Baton, CLUB when missing, live)'),
    'batarang_style': ((0, 3), 'SpidyBatarangStyle', 'BATARANG STYLE {} (0 default: the built-in batarang; 1 eira, 2 clooney, 3 joker: the model dropped in Models\\Batarang\\<STYLE>, DEFAULT when missing or broken, live)'),
    'gun_models': ((0, 1), 'SpidyGunModels', 'GUN MODELS {} (0 built-in: the drawn pistols and sawed-off; 1 models: the converted models in Models\\Pistol and Models\\SawedOff, built-in when missing, live)'),
    # Version 0.0.7 CAPTAIN AMERICA (a hero toggle; his shield's settings, each its first value by default)
    'captain_america': ((0, 1), 'SpidyCaptainAmerica', 'CAPTAIN AMERICA ABILITIES {} (0 off; 1 on: his shield on your back, grip over the SHIELD ARM\'s shoulder to draw it onto that forearm, the trigger throws it backhand (flat spin, ricochets, comes back to the hand), a swing of its rim bashes; no web of any kind; one hero at a time, EXPERIMENTAL, live)'),
    'shield_arm': ((0, 1), 'SpidyShieldArm', 'SHIELD ARM {} (0 right: worn on the right forearm, drawn by the right hand; 1 left, live)'),
    'shield_damage': ((0, 3), 'SpidyShieldDamage', 'SHIELD DAMAGE {} (0 35 hp; 1 20 hp; 2 50 hp; 3 70 hp: each thrown shield hit, live)'),
    'shield_chain': ((0, 1), 'SpidyShieldChain', 'SHIELD CHAIN {} (0 on: a thrown shield ricochets on to two more enemies like the batons, then comes back; 1 off: one enemy, then back, live)'),
    'shield_block': ((0, 1), 'SpidyShieldBlock', 'SHIELD BLOCK {} (0 off; 1 experimental: CANDIDATE, a hit taken while the shield on your arm faces the nearest enemy is given back, never a revive, never past the cap, live)'),
    'shield_look': ((0, 1), 'SpidyShieldLook', 'SHIELD LOOK {} (0 built-in: drawn rings and star; 1 model: the converted shield in Models\\Shield, built-in when missing, live)'),
    # Version 0.0.72 (TEST): THOR, GREEN LANTERN and the 0.0.72 list
    'thor': ((0, 1), 'SpidyThor', 'THOR ABILITIES {} (0 off; 1 on: the hammer on your back, grip over a shoulder to draw it, trigger throws it (it chains and flies back, each hit electrocutes), hold it straight up overhead 1 s for a lightning strike (a gesture, no trigger); no webs; one hero at a time, EXPERIMENTAL, live)'),
    'thor_lightning': ((0, 1), 'SpidyThorLightning', 'THOR LIGHTNING {} (0 on: lightning on his arms and hammer in a fight; 1 off, live)'),
    'thor_storm': ((0, 1), 'SpidyThorStorm', 'THOR STORM {} (0 on: the hammer held straight up overhead for 1 s calls a radial lightning strike, no trigger; 1 off, live)'),
    'thor_chain': ((0, 1), 'SpidyThorChain', 'HAMMER CHAIN {} (0 on: a thrown hammer jumps to two more enemies; 1 off: one, then home, live)'),
    'green_lantern': ((0, 1), 'SpidyGreenLantern', 'GREEN LANTERN ABILITIES {} (0 off; 1 on: ring flight, construct fist, ring beam, shield bubble, chain construct, ring charge; no webs; one hero at a time, EXPERIMENTAL, live)'),
    'gl_flight': ((0, 1), 'SpidyGlFlight', "RING FLIGHT {} (0 on: GREEN LANTERN takes off with both arms straight up overhead, then the hands steer (FLY MODE's poses), never the triggers, even with FLY MODE off; 1 off, live)"),
    'gl_fist': ((0, 1), 'SpidyGlFist', 'CONSTRUCT FIST {} (0 on: the right grip held and a fast punch throw a giant green fist; 1 off, live)'),
    'gl_beam': ((0, 1), 'SpidyGlBeam', "RING BEAM {} (0 on: the right trigger fires the ring's beam (a projectile); 1 off, live)"),
    'gl_bubble': ((0, 1), 'SpidyGlBubble', 'SHIELD BUBBLE {} (0 on: both grips held and the hands pulled apart raise a bubble that blocks hits, CANDIDATE; 1 off, live)'),
    'gl_chain': ((0, 1), 'SpidyGlChain', 'CHAIN CONSTRUCT {} (0 on: the left trigger throws a green chain (a projectile) that yanks the enemy it hits; 1 off, live)'),
    'gl_charge': ((0, 1), 'SpidyGlCharge', "RING CHARGE {} (0 on: the left wrist's ring charge drains with the powers (not flight) and refills at rest; 1 off: unlimited, live)"),
    'spider_climb_only': ((0, 1), 'SpidySpiderClimbOnly', 'SPIDER CLIMB ONLY {} (always on for the other heroes since 0.0.76: only SPIDER-MAN climbs or sticks to walls, 1 off changes nothing; live, no restart)'),
    'uppercut': ((0, 1), 'SpidyUppercut', 'UPPERCUT LAUNCH {} (0 on: a fast upward punch that lands launches the enemy; 1 off, live)'),
    'smoke_blind': ((0, 1), 'SpidySmokeBlind', "SMOKE BLIND {} (0 on: enemies in BATMAN's smoke stagger blind; 1 off, live)"),
    'dd_grapple': ((0, 1), 'SpidyDdGrapple', "BATON GRAPPLE {} (0 on: DAREDEVIL's grip draws a baton from the back, the trigger grapples along it, a throw with the grip let go throws it, no glide; 1 off: the trigger throws, live)"),
    'dd_parry': ((0, 1), 'SpidyDdParry', 'BATON PARRY {} (0 on: batons crossed in front of the face block hits, CANDIDATE; 1 off, live)'),
    'iron_hud': ((0, 1), 'SpidyIronHud', 'IRON MAN HUD {} (0 on: the helmet frame, a lock box, HOSTILES DETECTED, TARGET LOCKED, ALL HOSTILES NEUTRALIZED, hostiles left, speed and altitude flying; 1 off, live)'),
    'punisher_rage': ((0, 1), 'SpidyPunisherRage', 'PUNISHER RAGE {} (0 on: damage taken or downs in a fight turn the view red and punches harder; 1 off, live)'),
    'reputation': ((0, 1), 'SpidyReputation', "HERO REPUTATION {} (0 on: each hero's own rank on the wrist, up for downs, cleared fights and fires out, down for fights walked away from and defeats; 1 off, live)"),
    'survival': ((0, 1), 'SpidySurvival', 'SURVIVAL MODE {} (0 off; 1 on: hits can hurt a limb (SPIDER-MAN, BATMAN, PUNISHER, DAREDEVIL, CAPTAIN AMERICA), healing over time, live)'),
    'punisher_suit': ((0, 1), 'SpidyPunisherSuit', 'PUNISHER SUIT {} (0 vest: the VEST kit by floh; 1 warzone: the WARZONE kit by spybg; which PunisherSuit kit you installed with Overstrike, live)'),
    'natural_invincible': ((0, 1), 'SpidyNaturalInvincible', 'NATURAL INVINCIBLE {} (0 on: THOR and SUPERMAN take no damage (fall and slam too) and no SURVIVAL injuries, never a revive; 1 off, live)'),
    'hulk_rage': ((0, 1), 'SpidyHulkRage', 'HULK RAGE {} (0 on: health HULK loses in a fight builds his punch damage up to 2x, a green tint shows it, it fades after the fight; 1 off, live)'),
    'rage_blood': ((0, 2), 'SpidyRageBlood', "RAGE BLOOD {} (0 extreme: lots of mod-drawn blood from enemies shot in PUNISHER RAGE, capped, off by itself on a frame drop; 1 normal; 2 off, live)"),
    'rage_tint': ((0, 3), 'SpidyRageTint', "RAGE TINT {} (0 normal, 1 strong, 2 subtle, 3 off: PUNISHER RAGE's red view pulsing like a heartbeat at the edges, live)"),
    'fire_douse': ((0, 1), 'SpidyFireDouse', "FIRE DOUSE {} (0 on: each hero's own way to put fires out; the game's fire hook is CANDIDATE, so a look only for now; 1 off, live)"),
    'shield_slam': ((0, 1), 'SpidyShieldSlam', "SHIELD SLAM {} (0 on: CAP's shield driven down fast knocks back and hurts enemies near and douses fire; 1 off, live)"),
    'punisher_hook': ((0, 1), 'SpidyPunisherHook', "GRAPPLE HOOK {} (0 on: the PUNISHER's tactical hook launcher, drawn by the grip at the chest, fired by the trigger, slower than BATMAN's; 1 off, live)"),
    'claw_climb': ((0, 1), 'SpidyClawClimb', "CLAW CLIMB {} (retired in 0.0.76: only SPIDER-MAN climbs walls, so WOLVERINE never does whatever this says; live, no restart)"),
    'npc_shove': ((0, 1), 'SpidyNpcShove', "SHOVE {} (0 on: both open hands pushed fast at a close enemy knock him back; grabbing people is CANDIDATE, not in; 1 off, live)"),
    'faction': ((0, 4), 'SpidyFaction', "ENEMY FACTION {} (0 auto: the enemies match the hero, Batman the joker gang; 1 vanilla, 2 the hand, 3 hydra, 4 joker gang (no model yet: vanilla); the game-side swap is CANDIDATE, so shown only; live)"),
    'hero_suit': ((0, 1), 'SpidyHeroSuit', "HERO SUIT {} (0 the hero's default suit, 1 his next unlocked one; suits unlock with that hero's reputation, live)"),
    'test_unlocks': ((0, 3), 'SpidyTestUnlocks', "TEST UNLOCKS {} (0 off: suits, ultimates and perks come with each hero's reputation, kept for good; 1 suits, 2 ultimates and suits, 3 all and perks, for testing; live)"),
    'ultimates': ((0, 1), 'SpidyUltimates', "ULTIMATES {} (0 on: at max reputation both fists crossed on the chest with both grips fire the hero's ultimate, long cooldown; 1 off, live)"),
    'perk_branch': ((0, 3), 'SpidyPerkBranch', "HERO PERKS {} (0 auto: the tree in order; 1 chain first; 2 hold points; 3 perks off; live)"),
    'own_suit': ((0, 1), 'SpidyOwnSuit', "USE MY OWN OR GAME SUIT {} (0 off: the picked HERO SUIT; 1 on: the fallback for a model glitch or crash, the game's or your own mod's suit; live)"),
    'perch_takedown': ((0, 1), 'SpidyPerchTakedown', "PERCH TAKEDOWN {} (0 on: BATMAN quick-presses the game's takedown prompt button from a perch or a glide to hang the enemy by a rope; 1 off; live)"),
    'takedown_light': ((0, 1), 'SpidyTakedownLight', "TAKEDOWN LIGHT {} (0 on: GREEN over the target when no one sees it, RED when others would be alerted; 1 off; live)"),
    'punisher_van': ((0, 1), 'SpidyPunisherVan', "PUNISHER VAN (EXPERIMENTAL) {} (0 on, the default; 1 off. On: the PUNISHER taps X to summon his van near him on the street, grips the driver door handle to get in or out, grips the steering wheel's rim to steer; only a hand on the wheel works the pedals - its trigger drives, its trigger with its own stick back reverses, both hands on: RT drives, LT reverses, both brake; a van that cannot drive stays parked; live)"),
    'game_body': ((0, 1), 'SpidyGameBody', "GAME BODY (EXPERIMENTAL) {} (0 off: the body as before; 1 on: the game's own body only while every safety check passes, else hidden with gloves; live)"),
    'thor_hammer_model': ((0, 1), 'SpidyThorHammerModel', "THOR HAMMER MODEL {} (0 on: Thor draws the THOR HAMMER model; 1 off: no hammer model drawn (the hammer still works), a crash bisect key, live)"),
    'suit_body': ((0, 2), 'SpidySuitBody', "SUIT BODY {} (0 arms: your picked suit model's arms in first person; 1 full_body: everything below the neck; 2 off: none in first person - the mirror always shows the whole suit; live)"),
    'cap_sprint': ((0, 1), 'SpidyCapSprint', "CAP SPRINT {} (0 on: Captain America pumps his arms and pushes the left stick to super-sprint on the ground; 1 off: normal running; live)"),  # Version 0.0.73
    'cull_margin': ((0, 3), 'SpidyCullMargin', "CULL MARGIN {} (0 10deg: the game's view reaches 10 degrees past your eyes so far windows and street lights stay lit; 1 6deg as build 12; 2 15deg; 3 20deg; live)"),  # Version 0.0.73 test 2
    'shadow_match': ((0, 1), 'SpidyShadowMatch', "SHADOW MATCH {} (0 on, the default since 0.0.73 test 3: SpidyVR's and the Miles VR mod's shadow fix, both eyes' sun shadows fitted to one lens so they agree, CANDIDATE; 1 off as 0.0.73 test 2; live)"),  # Version 0.0.73 test 2
    'calib_look': ((0, 1), 'SpidyCalibLook', "calibration panel: holo checklist or classic"),  # Version 0.0.73 test 2
    'fly_pose': ((0, 1), 'SpidyFlyPose', "flying body: lean with speed or stay upright"),  # Version 0.0.73 test 2
    'weapon_collision': ((0, 1), 'SpidyWeaponCollision', "WEAPON COLLISION {} (0 on: thrown shields, batons, batarangs and the hammer bounce or stop off walls, cars and the ground, held ones are drawn short of them; 1 off: 0.0.73 test 2's flight; live)"),  # Version 0.0.73 test 3
    'light_hold': ((0, 2), 'SpidyLightHold', "LIGHT HOLD {} (0 on: steadier street lights and small bright lights - EYE AA's sub-pixel step no larger than the history can average, bright history held a little; 1 strong: no step, full hold; 2 off: 0.0.73 test 2; live)"),  # Version 0.0.73 test 3
    'van_screen': ((0, 1), 'SpidyVanScreen', "the Punisher van's dash screen: on or off"),  # Version 0.0.73 test 3
    'palm_blast': ((0, 1), 'SpidyPalmBlast', "PALM BLAST {} (0 palm: IRON MAN's blast leaves the open palm straight out of it; 1 aim: along the hand's aim, 0.0.73 fix 15; live)"),  # Version 0.0.73 test 3
    'hero_menu': ((0, 1), 'SpidyHeroMenu', "HERO MENU {} (0 holo_tiles: the wrist's ROSTER row opens the hero tiles on the hologram; 1 classic: the big roster popup, 0.0.73 fix 28; live)"),  # Version 0.0.73 test 3
    'rep_log': ((0, 1), 'SpidyRepLog', "REP LOG {} (0 on: each rep change is logged, with its hero and time, for the hologram's REP tab, kept in hero_rep_log.txt; 1 off; live)"),  # Version 0.0.73 test 3
    'van_pedals': ((0, 1), 'SpidyVanPedals', "VAN PEDALS {} (0 wheel_hand: a trigger drives only while its hand grips the wheel, the free hand's trigger fires its gun; 1 classic: 0.0.72 - either trigger is a pedal, no shots from the seat; live)"),  # Version 0.0.73 test 3
    'dd_baton_tip': ((0, 1), 'SpidyDdBatonTip', "BATON TIP {} (0 on: DAREDEVIL's held baton sits in the fist and the grapple fires its silver tip on a rope, reeled back after; 1 off: test 3's baton and grapple line, live)"),
    'iron_hands': ((0, 1), 'SpidyIronHands', "HERO HANDS {} (0 on: IRON MAN's own hands - each MARK's repulsor on the real palm, the raised hand palm out along the blast; 1 off: test 4's shared hands; live)"),  # Version 0.0.73 test 5
    'dd_grapple_aim': ((0, 1), 'SpidyDdGrappleAim', "GRAPPLE AIM {} (0 on: DAREDEVIL's baton turns its silver tip ahead along the aim while the grapple aims, flies and reels, then back to the fighting grip; 1 off; live)"),  # Version 0.0.73 test 5
    'wolverine_claws': ((0, 1), 'SpidyWolverineClaws', "CLAW LOOK {} (0 on: WOLVERINE's claws come out between the knuckles along the fist, fanned, bright steel; 1 off: test 4's; live)"),  # Version 0.0.73 test 5
    'claw_level': ((0, 1), 'SpidyClawLevel', "CLAW LEVEL {} (0 on: WOLVERINE's claws point level with the back of the hand, the same roots; 1 off: test 5's tilt; live)"),  # 0.0.73 test 6 CLAW LEVEL
    'mp_player2_body': ((0, 1), 'SpidyMpPlayer2Body', "PLAYER 2 BODY {} (0 suit_look: MP SOLO TEST's PLAYER 2 in a suit with no mod model, like Spider-Man's game suits, is a shaded hero body in the suit's colours; 1 figure: test 6's stick figure; live)"),  # 0.0.73 MPSUIT
    'hideouts': ((0, 1), 'SpidyHideouts', "HIDEOUTS {} (0 on: the van dash HOME page has GO TO SAFEHOUSE, the Batmobile dash GO TO BATCAVE, mod-built VR rooms you walk in, the car kept; 1 off; turning on needs a restart)"),  # 0.0.74 test 1 HIDEOUTS
    'car_music': ((0, 2), 'SpidyCarMusic', "CAR MUSIC {} (0 in_vehicles: the van dash MUSIC page plays your songs from Documents/HERO VR/Music while in the van; 1 always: on foot too; 2 off; live)"),  # 0.0.74 test 1 CAR MUSIC
    'seated_driving': ((0, 3), 'SpidySeatedDriving', "SEATED DRIVING {} (0 auto_sit: getting in sits you, your eye centred on the driver's seat at its height; 1 sit_button: the dash HOME page's SIT does it; 2 off; 3 height_only: test 1's SIT, the height only; a hand on the wheel holds it back; getting out stands you up; live)"),  # 0.0.74 test 1 SEATED DRIVING (test 10: AUTO SIT first, centred)
    'batmobile': ((0, 1), 'SpidyBatmobile', "BATMOBILE {} (0 on: Batman, every suit, summons a drivable Batmobile on X - bulletproof, the van's driving, its dash with GO TO BATCAVE, music, SIT and the car picker; 1 off; turning on needs a restart)"),  # 0.0.74 test 1 BATMOBILE
    'batmobile_choice': ((0, 3), 'SpidyBatmobileChoice', "BATMOBILE CHOICE {} (0 1989: Dreamloft3D's; 1 odami: Odami_3D's; 2 forever: SorroW's; 3 forever2: S.York-Designs'; the next summon; live)"),  # 0.0.74 test 1 BATMOBILE CHOICE
    'cabin_clear': ((0, 1), 'SpidyCabinClear', "CABIN CLEAR {} (0 on: the Batmobile's roof and pillars are not drawn while you sit or get in, so you see out; 1 off: drawn always; live)"),  # 0.0.74 test 2
    'car_paint': ((0, 2), 'SpidyCarPaint', "CAR PAINT {} (0 satin: the Batmobiles' satin black, metallic and roughness from the model; 1 flat: test 1's diffuse light; 2 classic (test_1 also read): flat paint and the whole car always drawn, the first look; live)"),  # 0.0.74 test 2
    'seated_tools': ((0, 1), 'SpidySeatedTools', "SEATED TOOLS {} (0 blocked: no hero tools or abilities in the Batmobile, the Punisher keeps his guns in the van, no grapple from any car, back on exit; 1 allowed; live)"),  # 0.0.74 test 2
    'dash_pointer': ((0, 1), 'SpidyDashPointer', "DASH POINTER {} (0 on: a ray, cursor and highlight on the van and Batmobile dash screens, the trigger clicks, a fingertip presses tabs; 1 off: touch only; live)"),  # 0.0.74 test 2
    'crime_gps': ((0, 1), 'SpidyCrimeGps', "CRIME GPS {} (0 on: in the Batmobile and van, a CRIME IN PROGRESS popup, its place on MAP and a HUD arrow; 1 off; live)"),  # 0.0.74 test 2b
    'wheel_first': ((0, 1), 'SpidyWheelFirst', "WHEEL FIRST {} (0 on: in every car a grip on or near the steering wheel takes the wheel, and the door handle only answers a hand off the wheel; 1 off; live)"),  # 0.0.74 test 3
    'cave_quiet': ((0, 1), 'SpidyCaveQuiet', "CAVE QUIET {} (0 on: in the Batcave and the Punisher safehouse the city sound is turned down and the car engine stops, both back on RETURN TO CITY; 1 off; live)"),  # 0.0.74 test 3
    'finger_ray': ((0, 1), 'SpidyFingerRay', "FINGER RAY {} (0 on: the dash / Batcomputer laser leaves the index fingertip along the finger and snaps to the nearest button; 1 off: test 2b (from the hand); live)"),  # 0.0.74 test 3
    'dash_inside': ((0, 1), 'SpidyDashInside', "DASH INSIDE {} (0 on: the Batmobile cockpit / dash and the van dash screen are not drawn from outside the car, and the door handle marker shows only near a hand; 1 off: test 2b; live)"),  # 0.0.74 test 3
    'entry_facing': ((0, 1), 'SpidyEntryFacing', "ENTRY FACING {} (0 play_space: getting in a car turns your play area to face its front, so your chair and body face it; 1 head: test 3, the way your head looked; live)"),  # 0.0.74 test 10
    'hideout_hold': ((0, 1), 'SpidyHideoutHold', "HIDEOUT HOLD {} (0 hold: the dash's GO TO BATCAVE / SAFEHOUSE, now at the bottom of HOME, goes after a 1-second hold; 1 tap: at once; live)"),  # 0.0.74 test 10
    'throw_swing': ((0, 1), 'SpidyThrowSwing', "THROW BY SWING {} (0 on: thrown things fly the way your arm swung, not where your hand pointed at release; 1 off: the old aim; live, no restart)"),  # 0.0.74 test 10 THROW BY SWING
    'mp_place': ((0, 1), 'SpidyMpPlace', "PLAYER 2 PLACE {} (0 world: your friend stands where he really is in the city, with his distance on his tag and an arrow when he is out of view; 1 buddy: the old spot 3 m ahead of you; live, no restart)"),  # 0.0.76 MP WORLD
    'punisher_arsenal': ((0, 1), 'SpidyPunisherArsenal', "PUNISHER ARSENAL {} (0 on: the Punisher carries a pump shotgun on his back, a suppressed pistol in his leg holster, a scoped sniper and a red-dot rifle over his shoulders, each reloaded by hand; 1 off: the 0.0.77 pistols and sawed-off; live, no restart)"),  # HERO VR 0.0.78
    'scope_zoom': ((0, 3), 'SpidyScopeZoom', "SCOPE ZOOM {} (0 4x, 1 6x, 2 8x, 3 2.5x: how much the Punisher sniper's scope magnifies; live, no restart)"),  # HERO VR 0.0.78
    'mag_eject': ((0, 2), 'SpidyMagEject', "MAG EJECT {} (0 b_y: the upper face button, 1 a_x: the lower face button, 2 stick: the thumbstick click, on the hand holding the Punisher pistol or rifle drops its magazine; live, no restart)"),  # HERO VR 0.0.78
    'glide_tilt': ((0, 1), 'SpidyGlideTilt', "GLIDE TILT {} (0 on: tilt your controllers to set the dive angle directly, like Shadow; 1 off: the old glide pitch from the arm poses; live, no restart)"),  # 0.0.74 test 10 GLIDE TILT
    'cockpit_glow': ((0, 1), 'SpidyCockpitGlow', "COCKPIT GLOW {} (0 on: a darker Batmobile cabin with low blue / amber accent light and softly backlit gauges, screens and switch tips; 1 off: test 2b; live)"),  # 0.0.74 test 3
    'punisher_quick_hook': ((0, 1), 'SpidyPunisherQuickHook', "QUICK HOOK {} (0 on: fires the Punisher's hook the instant you pull the trigger and never misses a press; 1 off: the old 0.25 s windup; takes effect immediately, no restart)"),  # 0.0.74 test 10
    'grapple_yank': ((0, 1), 'SpidyGrappleYank', "GRAPPLE YANK {} (0 on, CANDIDATE: a grapple line on an enemy also asks the game to knock him toward you, 1 HP; you still reel to him if he stays; 1 off: test 9's reel only; live)"),  # 0.0.74 test 10
    'sure_grapple': ((0, 1), 'SpidySureGrapple', "SURE GRAPPLE {} (0 on: every hero's grapple press is held until the game takes it, at most 150 ms, so no press is lost; 1 off: test 9's one-frame ask; live)"),  # 0.0.74 test 10
    'dd_quick_grapple': ((0, 1), 'SpidyDdQuickGrapple', "DD QUICK GRAPPLE {} (0 on: Daredevil's grapple pulls faster with a smooth start, and pressing grapple again with either baton while pulled cancels the line, keeps your speed and fires along the new aim, and a jump at any point of the grapple ends it and launches you up; 1 off: test 9's grapple; live, no restart)"),  # 0.0.74 test 10 DD QUICK GRAPPLE
    'suit_probe': ((0, 1), 'SpidySuitProbe', "SUIT PROBE {} (0 off: nothing is read; 1 on: reads, never writes, the game's memory near your Spider-Man and logs the .model files of the suit he wears, and with your sm2scan.json beside the launcher which of your suits' ids it finds deeper, to the console each time you change suit, for the remote-suit test; live, no restart)"),
    'game_webs': ((0, 1), 'SpidyGameWebs', "GAME WEBS ONLY {} (0 on: Spider-Man shows only the game's own web lines from your wrists, its web balls and its webbed-up enemies, none of HERO VR's drawn webs, web balls, nets or cocoons, and swinging, zips and aim work the same, and the game's own swing rope comes from your wrist through Spider-Man 2's rope hook (new in this test), and if that hook is refused or not running HERO VR's swing, grab and net lines still show; 1 off: HERO VR's webs as before; live, though the game's swing rope starts only if this was on when VR started, so turning it on later needs a restart)"),  # 0.0.76 GAME WEBS ONLY
    # 0.0.76 TRIGGER GUARD (include/spidy/combat_input.hpp Config::triggerGuard): live, Spider-Man only.
    'trigger_guard': ((0, 1), 'SpidyTriggerGuard', "TRIGGER GUARD {} (0 on: a web-shooter trigger press only ever shoots "
                      "a web ball, so the shooting arm's thrust never becomes a web-zip punch or PUNCH DASH at an enemy, "
                      "while punches from a free hand and the close snap work as before; 1 off: c8974f4's rules) - live, "
                      'no restart needed'),
    'belt_zones': ((0, 1), 'SpidyBeltZones', "BELT ZONES {} (0 on: BATMAN draws the grapple gun only at the left hip, a batarang only at the belt's front centre, a smoke pellet only by grabbing the other forearm, the nearest zone by a margin; 1 off: test 9's buckle smoke, side pouches and any-grip gun; live)"),  # 0.0.74 test 10
    'coming_soon': ((0, 1), 'SpidyComingSoon', "COMING SOON {} (0 on: the hologram's hero tiles show a SOON tab with the heroes coming in 0.0.74, not playable; 1 off: no SOON tab; live)"),  # 0.0.73 COMING SOON
    # HERO VR 0.0.77 STORY INPUTS (include/spidy/story077.hpp): live, Peter and the second spider.
    'story_swap': ((0, 3), 'SpidyStorySwap', "STORY SWAP {} (how the phone's SWITCH HERO card and a hand held flat on "
                   "top of your head for a second switch heroes with the game's own FNSM app - 0 view: hold View, then "
                   "X; 1 dpad_left / 2 dpad_right: that D-pad shortcut set to Open FNSM App in the game's controls, "
                   "then X; 3 off) - live, no restart needed"),
    'story_throw': ((0, 1), 'SpidyStoryThrow', "STORY THROW {} (0 on: both hands held out then yanked back together, "
                    "or the right stick's click, sends the game's LB + RB web throw on the ground, on walls and in the "
                    "air, for the debris Sandman throws; 1 off: 0.0.76's ground-only pull) - live, no restart needed"),
    # HERO VR 0.0.77 STORY MOVES (include/spidy/story077b.hpp): live, Peter and the second spider.
    'story_abilities': ((0, 1), 'SpidyStoryAbilities', "STORY ABILITIES {} (0 on: hold X and punch / Y / B / A for the "
                        "game's LB abilities, the right stick's click for the ultimate and the stick down for camo; "
                        "1 off: X is the gadget wheel and its tap the game's X, see x_button) - live, no restart needed"),
    # HERO VR 0.0.77 X IS THE GAME'S X (include/spidy/story077e.hpp): live.
    'x_button': ((0, 1), 'SpidyXButton', "X BUTTON {} (0 game: as Peter and the second spider a VR X tap is the "
                 "game's X for its prompts, and the game menu X used to open is the menu button held half a second; "
                 "1 view: X tap opens that menu again and the menu button pauses as you press it) - live, no restart "
                 "needed"),
    # HERO VR 0.0.77 HEAL ANYWHERE (include/spidy/story077f.hpp): live.
    'screen_heal': ((0, 1), 'SpidyScreenHeal', "SCREEN HEAL {} (0 on: hurt, the right stick held down is the game's "
                    "heal on the game screen too, as on its Focus Bar card; 1 off: there the right stick stays the "
                    "game's own) - live, no restart needed"),
    # HERO VR 0.0.77 CUTSCENES (include/spidy/cutscene077.hpp): live. 0.0.78 cut14: immersive is the default
    # (CUTSCENES_DEFAULT, cutscene077::defaultMode); a live.txt cutscenes line still wins.
    'cutscenes': ((0, 2), 'SpidyCutscenes', "CUTSCENES {} (how the game's scenes show in the headset - 0 flat: on "
                  "the virtual screen as before; 1 3d: on that screen in 3D, its subtitles on it; 2 immersive, the "
                  "default: the scene around you from your own eyes, nothing over it but a small card while a QTE is live; the "
                  "title and pause menus always on the flat screen; a pre-rendered video "
                  "has no 3D camera and stays on the flat screen) - live, no restart needed"),
    'story_throw_aim': ((0, 2), 'SpidyStoryThrowAim', "STORY THROW AIM {} (where the LB + RB web throw sends the "
                        "debris - 0 look: where your head looks; 1 point: where your right hand points; 2 off: the "
                        "game's own aim) - live, no restart needed"),
    'story_dodge': ((0, 1), 'SpidyStoryDodge', "STORY DODGE {} (0 on: B dodges at once anywhere, in the air and on "
                    "walls too, and both controllers buzz hard at spider-sense's moment to press it; 1 off: 0.0.76's "
                    "ground-only B) - live, no restart needed"),
    'story_sprint': ((0, 1), 'SpidyStorySprint', "STORY SPRINT {} (0 on: the left stick pushed all the way holds the "
                     "game's RT, its run, only while the game has your feet on the ground - never in the air, on a "
                     "wall, a ledge or a perch; 1 off, the default as in 0.0.76) - live, no restart needed"),
    # HERO VR 0.0.77 PROMPT WINDOW and BOSS DAMAGE (include/spidy/story077c.hpp, both CANDIDATE): live.
    # HERO VR 0.0.77 PROMPT CARDS (include/spidy/story077d.hpp, CANDIDATE): the PROMPT WINDOW of b8b33ce copied the
    # whole game screen into VR; it is a debug view now, off by default, and the old on / large / 0 / 2 lines are off.
    'prompt_window': ((0, 1), 'SpidyPromptWindow', "PROMPT WINDOW {} (debug only: 1 debug_full shows the WHOLE flat "
                      "game screen in a window low in your view, b8b33ce's view; 0 off, the default - the old on, "
                      "large and 2 lines are off too; the button prompts are prompt_cards now) - live, no restart "
                      "needed"),
    'prompt_cards': ((0, 1), 'SpidyPromptCards', "PROMPT CARDS {} (small VR cards for the game's button prompts and "
                     "QTEs - over debris you can throw and a web strike target, or a small card a bit below the "
                     "centre for a QTE - each naming the game's button and the VR control that sends it, never a "
                     "picture of the game; 0 on; 1 off) - live, no restart needed"),
    # HERO VR 0.0.77 WAYPOINT (include/spidy/story077g.hpp)
    'waypoints': ((0, 2), 'SpidyWaypoints', "WAYPOINTS {} (a yellow diamond in VR over the game's own objective "
                  "marker, with its distance, for about 8 seconds after you scan - hand to temple + trigger; 0 scan; "
                  "1 always; 2 off, the default until the game's objective source is found, the scan still logs "
                  "POI DUMP lines) - live, no restart needed"),
    # HERO VR 0.0.77 WRIST MAP (include/spidy/story077h.hpp, CANDIDATE)
    'wrist_map': ((0, 1), 'SpidyWristMap', "WRIST MAP {} (the left hand to the right wrist and the left trigger "
                  "shows or hides the game's own minimap, cropped from its screen, over your right wrist; 0 on, the "
                  "default; 1 off: the gesture is never taken) - live, no restart needed"),
    'wrist_map_size': ((5, 25), 'SpidyWristMapSize', "WRIST MAP SIZE {} (the wrist minimap's width in cm, 5-25, "
                       "default 10) - live, no restart needed"),
    'wrist_map_at': ((0, 20), 'SpidyWristMapAt', "WRIST MAP AT {} (how far over the right wrist the minimap's centre "
                     "sits, cm 0-20, default 6) - live, no restart needed"),
    'wrist_map_hud': ((50, 150), 'SpidyWristMapHud', "WRIST MAP HUD {} (set it to the game's own HUD scale, percent "
                      "50-150, default 100, so the crop lands on its minimap) - live, no restart needed"),
    # HERO VR 0.0.77 CUT7 (include/spidy/story077h.hpp, native_eye_gpu.cpp)
    'wrist_map_source': ((0, 1), 'SpidyWristMapSource', "WRIST MAP SOURCE {} (where the wrist minimap is read: 0 hud, "
                         "the default: the game's HUD panel texture, where the minimap really is in VR play; 1 frame: "
                         "the game's presented frame as in cut6, which in VR play shows the scene, not the minimap) - "
                         "live, no restart needed"),
    'wrist_map_holo': ((0, 1), 'SpidyWristMapHolo', "WRIST MAP HOLO {} (0 on, the default: while the wrist hologram is "
                       "open - the right hand to the left wrist and the right trigger - the minimap shows over that "
                       "wrist too; 1 off: only the left hand to the right wrist shows it) - live, no restart needed"),
    'see_through_depth': ((0, 1), 'SpidySeeThroughDepth', "SEE THROUGH DEPTH {} (0 auto, the default: the eyes' depth "
                          "is watched only while see-through models are drawn, saving frame time; 1 always, as cut6) - "
                          "live, no restart needed"),
    'diag_logs': ((0, 1), 'SpidyDiagLogs', "DIAG LOGS {} (0 quiet, the default: the FRAME line every 10 s and the other "
                  "periodic diagnostics every 30 s; 1 full: every second and every 10 s, as cut6) - live, no restart "
                  "needed"),
    # 79.6 (t2194): the game's own wall crawl and wall run animations, the wrist row GAME WALL ANIMS (VR SETTINGS > BODY AND
    # VIEW). 1 on = wall_crawl 1 + hand_climb 1 + wall_view level, applied once HEROVR's own wall does not hold you; 0 off, the
    # default = HEROVR's wall handling, as 79.5. Live; kept in live.txt.
    'game_wall_anims': ((0, 1), 'SpidyGameWallAnims', "GAME WALL ANIMS {} (0 off, the default: HEROVR's own wall run; 1 on: the "
                        "game's own wall crawl, wall run and hand climb animations take you on walls, the view level) - live, "
                        "no restart needed"),
    # 79.10: the Web Line's 40 px disc / red cross. 0 on (the default), 1 off. Wrist row WEB LINE MARKER (VR SETTINGS >
    # BODY AND VIEW). Live; kept in live.txt.
    'webline_marker': ((0, 1), 'SpidyWeblineMarkerMode', "WEB LINE MARKER {} (0 on, the default: the 40 px disc / red cross at "
                       "the Web Line's second spot, with a preview line; 1 off: no marker) - live, no restart needed"),
    'cut_note': ((0, 1), 'SpidyCutNote', "CUT NOTE {} (0 off, the default: why a scene is on the flat screen goes to "
                 "the log only; 1 on: also a line along the VR screen's top, as cut6) - live, no restart needed"),
    'wall_view': ((0, 1), 'SpidyWallView', "WALL VIEW {} (0 level, the default: the horizon stays world-up while you "
                  "crawl a wall or a ledge; 1 turned: the view turns onto the wall, as cut6) - live, no restart needed"),
    'ledge_jump': ((0, 1), 'SpidyLedgeJump', "LEDGE JUMP {} (0 all, the default: A or a web that holds takes you off a "
                   "ledge or roof edge as off a wall, with RT + A; 1 game: only off the game's wall crawl, as cut6) - "
                   "live, no restart needed"),
    'punch_web': ((0, 1), 'SpidyPunchWeb', "PUNCH WEB {} (0 on, the default: a hand whose swing web holds still punches "
                  "while an enemy is near or a boss within 40 m; 1 off: a webbing hand never punches, as cut6) - live, "
                  "no restart needed"),
    'throw_watch': ((0, 1), 'SpidyThrowWatch', "THROW WATCH {} (0 on, the default: each LB + RB throw logs the boss's HP "
                    "as it starts and over the next 2 s, the left stick sent, the throw's aim and the boss's distance; "
                    "1 off: no such log) - live, no restart needed"),
    # HERO VR 0.0.78 WORLD LIGHT (include/spidy/world_light.hpp, stereo_probe.cpp's frame-light hook)
    'world_light': ((0, 2), 'SpidyWorldLight', "WORLD LIGHT {} (0 game, the default: the mod's heroes, suits, props "
                    "and vehicles are lit by the game's own sun, sky and exposure of the frame; 1 game_soft: the same "
                    "with lighter shadow sides; 2 studio: the fixed light of 0.0.77) - live, no restart needed"),
    'world_shadow': ((0, 2), 'SpidyWorldShadow', "WORLD SHADOW {} (0 on, the default: where the game's buildings, cars "
                     "and props block its sun, the models lose that sun light, from the eyes' scene depth watched "
                     "every frame; 1 vehicles: only while a see-through car's depth is watched anyway, cheaper; 2 off) "
                     "- live, no restart needed"),
    'world_light_gain': ((25, 400), 'SpidyWorldLightGain', "WORLD LIGHT GAIN {} (how bright the game's light makes "
                         "the models, percent 25-400, default 100) - live, no restart needed"),
    # HERO VR 0.0.78 cut15 BOSS Y CARD (include/spidy/story077d.hpp)
    'boss_y_card': ((0, 1), 'SpidyBossYCard', "BOSS Y CARD {} (0 on, the default: the game's web strike target on a "
                    "boss gets the small Y card over him out to 200 m, for the Y zip to him; 1 off: Y cards only "
                    "within 30 m, as 0.0.77) - live, no restart needed"),
    # HERO VR 0.0.78 cut16 SANDMAN (include/spidy/cut16.hpp)
    'boss_gate': ((0, 1), 'SpidyBossGate', "BOSS GATE {} (0 on, the default: in a boss fight Y goes to the game as "
                  "pressed, and when his health stops falling to the debris throws a small Y card over him says it is "
                  "time for the Y web strike; 1 off: as 0.0.77) - live, no restart needed"),
    # HERO VR 0.0.78 cut18 UI DUMP (include/spidy/ui_dump.hpp), diagnostic
    'ui_dump': ((0, 1), 'SpidyUiDump', "UI DUMP {} (0 on: up to 3 times a session in VR play - 20 s in, a prompt in "
                "reach, the boss's Y moment - the game's frame and its UI layers are saved as pictures to "
                "%APPDATA%\\Spidy\\ui-dump, to find where its button prompts are, each save can hitch the game up "
                "to 2 s; 1 off, the default since cut21) - live, no restart needed"),
    # HERO VR 0.0.79.1 web-mechanics test (include/spidy/webline_native.hpp)
    'webline_gesture': ((0, 2), 'SpidyWeblineGesture', "WEBLINE GESTURE {} (0.0.82: 1 off is the default; 0 on: grip with a hand "
                        "aimed at a surface, keep holding and sweep to another surface, let go there: the game's own "
                        "Web Line input, L2 + Y - only while standing, perched or on a wall, so grip swings in the "
                        "air are untouched; 1 off, the default since 0.0.82; 2 anywhere, in the air too) - live, no restart needed"),
    # 0.0.82 WEBLINE MODES (include/spidy/webline_modes.hpp): which gesture asks for the game's own Web Line. Wrist row
    # WEBLINE MODE (VR SETTINGS > BODY AND VIEW); WEBLINES (webline_gesture on/off) stays the master switch.
    'webline_mode': ((0, 2), 'SpidyWeblineMode', "WEBLINE MODE {} (0 grip, the default: 0.0.81's grip, sweep, release; 1 wrists: retired in "
                     "0.0.82, plays as grip; "
                     "2 twohand: a grip tap on a surface places anchor A, the other hand's tap within 3 s places B) - live, "
                     "no restart needed"),
    # HERO VR 0.0.83 SLINGSHOT (include/spidy/slingshot.hpp): both grips pulled back on the ground hold the game's own Slingshot
    # Launch input (L2 + X). Wrist row SLINGSHOT (VR SETTINGS > BODY AND VIEW). Live; kept in live.txt.
    'slingshot': ((0, 1), 'SpidySlingshot', "SLINGSHOT {} (0 on, the default in 0.0.83: on the ground, hold both grips, pull both "
                  "hands back toward the chest, let go to launch with the game's own Slingshot Launch, L2 + X; 1 off) - live, no restart needed"),
    # HERO VR 0.0.83 SWING KICK (opt-in): while swinging with an enemy within 3 m, a held trigger holds the game's own melee button (X).
    'swing_kick': ((0, 1), 'SpidySwingKick', "SWING KICK {} (0 off, the default; 1 on: while swinging with an enemy within 3 m, hold a "
                   "trigger to send the game's own melee button, X; the game decides what it does) - live, no restart needed"),
    'webline_hold_ms': ((150, 2000), 'SpidyWeblineHoldMs', "WEBLINE HOLD {} ms (WRISTS: how long both wrists stay together "
                        "before the Web Line is asked for; 400 the default) - live, no restart needed"),
    # HERO VR 0.0.82 SWING ASSIST (include/spidy/swing.hpp SwingConfig::maxRange / assistDegrees, game_swing::Settings v9)
    'swing_anchor_range': ((20, 250), 'SpidySwingAnchorRange', "SWING ANCHOR RANGE {} m (how far a web press looks for a "
                           "surface to hold on; 140 the default, 100 before 0.0.82; open-air anchors stay at 100 m) - live, "
                           "no restart needed"),
    'swing_assist': ((0, 1), 'SpidySwingAssist', "SWING ASSIST {} (0 on, the default: a web press that would miss, or "
                     "hold in open air, snaps to a surface within swing_assist_deg of your aim; 1 off: webs go only "
                     "straight down the aim, as before 0.0.82) - live, no restart needed"),
    'swing_assist_deg': ((0, 30), 'SpidySwingAssistDeg', "SWING ASSIST CONE {} degrees (how far off your aim a near miss "
                         "still snaps to a surface; 10 the default, 0 none) - live, no restart needed"),
    'enemy_grip_split': ((0, 1), 'SpidyEnemyGripSplit', "ENEMY GRIP SPLIT {} (0 off, the default: combat as before "
                         "79.1's split - a grip on an enemy is the grab web at once, pull to yank, and Y in the air is "
                         "the game's web strike; 1 on: a grip aimed at an enemy is the game's web strike on the same "
                         "frame, a second grip within 0.24 s turns it into the two-hand grab and yank) - live, no "
                         "restart needed"),
    # HERO VR 79.9 CAMERA GESTURE (include/spidy/game_pad.hpp CameraPress)
    'camera_hero': ((0, 3), 'SpidyCameraHero', "CAMERA HERO {} (0 auto, the default: the left trigger pulled at the LEFT side of "
                    "the head holds the game's L2 while the game names L2 - the Prowler scan - else the game's D-pad Up, "
                    "Peter's camera gadget; 1 camera: always D-pad Up; 2 scanner: always L2; 3 off: that spot is the scan again "
                    "like the right side; the RIGHT trigger at the head is the scan whatever this says) - live, no restart "
                    "needed"),
    # HERO VR 79.2 PROP PROBE (t2166, READ-ONLY diagnostic; world_trace.cpp prop79)
    'prop_probe': ((0, 1), 'SpidyPropProbe', "PROP PROBE {} (0 on: read-only, VR gameplay only - finds the game's "
                   "throwables (bins, boxes) and its own web yank / throw, logs them as '79.2 PROP PROBE' lines, writes "
                   "nothing to the game; 1 off, the default) - live, no restart needed"),
    # HERO VR 0.0.78 cut21 PROMPT LAYER (include/spidy/prompt_layer.hpp), CANDIDATE
    'prompt_layer': ((0, 1), 'SpidyPromptLayer', "PROMPT LAYER {} (0 on, the default: in VR play the game's own button "
                     "prompts, waypoint and markers show as small cards where the game puts them, cut from its UI "
                     "layer, never the whole screen; 1 off) - live, no restart needed"),
    # HERO VR 0.0.85 HUD FIX (include/spidy/hud084.hpp). Wrist row HUD FIX (VR SETTINGS > GRAPHICS). Live; kept in live.txt.
    'hud_fix': ((0, 1), 'SpidyHudFix', "HUD FIX {} (1 off, the default in 0.0.85: the 0.0.83 cards; 0 on: the game's health / "
                "focus / minimap / abilities HUD held still on one fixed frame in your view, and its world markers - "
                "objective, waypoints, zip points, enemy icons, prompts - pinned to their place in the world) - live, no "
                "restart needed"),
    'hud_source': ((0, 2), 'SpidyHudSource', "HUD SOURCE {} (which camera the game's UI is read through: 0 auto, the "
                   "default, measured while you play; 1 game: the game's own camera; 2 head: the headset view) - live, "
                   "no restart needed"),
    'hud_frame_size': ((60, 150), 'SpidyHudFrameSize', "HUD FRAME SIZE {} (the in-view HUD frame's size in percent, 60-150, the default "
                 "100) - live, no restart needed"),
    # HERO VR 0.0.85 WINDOW FIX (include/spidy/window_fix085.hpp). Wrist row WINDOW FIX (VR SETTINGS > GRAPHICS). Live; kept.
    'window_fix': ((0, 1), 'SpidyWindowFix', "WINDOW FIX {} (1 off, the default in 0.0.85: the game's own distance, as "
                   "0.0.83; 0 on: far buildings keep their lit night windows out to window_reach, one distance for the "
                   "game view and both eyes) - live, no restart needed"),
    'window_reach': ((100, 400), 'SpidyWindowReach', "WINDOW REACH {} (how far lit windows reach, percent of the game's "
                     "145 m, 100-400, the default 200; higher costs GPU) - live, no restart needed"),
    'boss_damage': ((0, 2), 'SpidyBossDamage', "BOSS DAMAGE {} (the other heroes' own attacks - THOR's lightning, "
                    "IRON MAN's blasts and chest beam, HULK's thunder clap - hurt Sandman and the other bosses while "
                    "you face them; 0 on; 1 off; 2 strong: each hit x4) - live, no restart needed"),
    'head_dodge': ((0, 2), 'SpidyHeadDodge', "HEAD DODGE {} (a quick sideways step of your head dodges that way - "
                   "0 fight: only near enemies or a spider-sense warning; 1 always; 2 off) - live, no restart needed"),
    # 0.0.76 HITCH HOLD (include/spidy/hitch_hold.hpp): live, every hero.
    'hitch_hold': ((0, 1), 'SpidyHitchHold', "HITCH HOLD {} (0 on: when Virtual Desktop holds a frame for up to half a "
                   "second, VR play, your webs and the eye view carry on as one short step instead of dropping to the "
                   "game screen for up to two seconds; 1 off: c71a59c's rule, any frame over 0.1 s leaves VR play) - live, "
                   'no restart needed'),
    'light_checks': ((0, 1), 'SpidyLightChecks', "LIGHT CHECKS {} (0 on: each eye's street-light glow checks get the game view's query room, at least 1024; 1 off: the game's 256; next VR start)"),  # 0.0.73 LIGHT CHECKS
    'mp_solo_test': ((0, 1), 'SpidyMpSoloTest', "MP SOLO TEST {} (0 off, the 0.0.74 test 1 default; 1 on: your pose goes through the UDP multiplayer code to a 127.0.0.1 echo and back, drawn 3 m ahead as PLAYER 2, or the MP Test Buddy when it connects; live)"),  # Version 0.0.73 MP SOLO TEST
    'thor_flight': ((0, 1), 'SpidyThorFlight', "THOR FLIGHT {} (0 on: Thor takes off with both arms up and flies; 1 off: no flight for Thor, a crash bisect key, live)"),
    'thor_hammer': ((0, 3), 'SpidyThorHammer', "THOR HAMMER {} (0 boooop: Boooooop's Mjolnir; 1 devilseye: TheDevilsEye's; 2 love_thunder: Jesus Osco's Love and Thunder; 3 fccooper: fccooper's; live)"),
}
# Update 37: the view gates share one export (SpidyViewGate): the selector in the high half.
VIEW_GATES = {'bloom_fx': 0, 'lod_fade': 1, 'lod_reach': 2, 'impostors': 3}
# Update 37: the three world tracers share SpidyWorldLogKind: the kind in the high half.
WORLD_LOG_KINDS = {'npc_log': 0, 'spawn_log': 1, 'mission_log': 2}
# Update 37: settings that cannot change while VR runs: kept for the next start, with this notice.
RESTART = {'eye_occlusion': 'RESTART NOTICE: eye_occlusion takes effect the next time VR starts.',
           # 0.0.74 test 10 SM1STYLE: the eyes' targets are made when VR starts
           'sm1style': 'RESTART NOTICE: sm1style takes effect the next time VR starts (off: the 0.0.72 eye '
                       'picture, our FXAA, history and sharpen; on: SpidyVR\'s per-eye TAA, 100% eyes by default).',
           # 0.0.76 VISUAL: the game reads its graphics settings when it starts
           'vr_aa': "RESTART NOTICE: vr_aa takes effect the next time VR starts (ours: SpidyVR's own per-eye TAA; smaa: "
                    "SMAA in each eye, no shake; keep: our TAA with your own game AA; game: the old SM1STYLE picture).",
           'vr_textures': 'RESTART NOTICE: vr_textures takes effect the next time VR starts (high: Texture Quality at '
                          'least High and 16x filtering in VR; keep: your own).',
           'vr_render': 'RESTART NOTICE: vr_render takes effect the next time VR starts (native: the eyes at 100%, '
                        "no upscaling; upscaled: SpidyVR's 67%).",
           # 0.0.76 SPIDY TAA TUNE: the eye supersample is set when VR starts
           # 0.0.76 TEXTURE DETAIL: the sampler filtering and the game's Texture Quality are set when VR starts
           'vr_texture_detail': 'RESTART NOTICE: vr_texture_detail takes effect the next time VR starts (on: 16x '
                                'filtering on the game\'s trilinear material textures and Very High textures; aniso '
                                'or quality: one of the two; off: as before).',
           # 0.0.76 AO: the game reads Ambient Occlusion when it starts
           'vr_ao': 'RESTART NOTICE: vr_ao takes effect the next time VR starts (on: Ambient Occlusion XeGTAO while '
                    'VR runs if yours is Off, put back after; off, the default: yours as set).',
           'vr_ss': 'RESTART NOTICE: vr_ss takes effect the next time VR starts (off: the headset\'s size; 110, 125 or '
                    '150: the eyes rendered larger per side and filtered down, smoother but heavier on the GPU).',
           # Version 0.0.62: the game reads its Lens Flares setting when it starts
           # 0.0.76 LIGHTS LOCK: VR always turns them off; the value is only the flat game's
           'lens_flares': 'NOTICE: lens_flares stays off in VR for every hero (0.0.76); GAME only keeps the flat game\'s own setting.',
           # 0.0.73 LIGHT CHECKS: the eyes' query pools are sized when the eyes are made
           'light_checks': 'RESTART NOTICE: light_checks takes effect the next time VR starts.'}
# Update 37: the run36 closing settings, the defaults now (reach and monitor are the launcher's own
# -BuildingReach 150 and -MonitorRate 30 again in Update 37.2); applied at the start for any setting live.txt does not keep.
UPDATE37_DEFAULTS = {'history': 80, 'sharpen': 140, 'trail': 0, 'taa_jitter': 3, 'hud_theme': 'raimi',
                     'web_width': 1.8, 'web_speed': 70, 'reticles': 0, 'aa': 1,
                     # Update 37.2: web_width 1.8 cm (SM1's thick rope); EYE AA, FAR SHADOWS EYES+CACHE, EYE BLOOM
                     # COPY and SHARED LOD HIGHER started on every start (run371 started them OFF or low); the
                     # Update 36 values back (bloom_fx off, aim_steer off, the ring facing the eyes, wall_crawl
                     # the swing's wall); the medium web bend; the new 37.2 settings' defaults.
                     'eye_temporal': 1, 'far_shadows': 2, 'shared_lod': 2, 'bloom_fx': 0,
                     'eye_bloom': 0,  # 0.0.73 lights: EYE BLOOM OFF (SpidyVR's; COPY strobed the light halos)
                     'aim_steer': 0, 'ring_face': 0, 'wall_crawl': 0, 'web_bend': 100, 'wall_body': 0,
                     'zip_strike': 1, 'web_yank': 1, 'npc_fade': 'off', 'color_fx': 0, 'foveated': 'off',
                     'lod_fade': 0}  # Build 12 WINDOW LIGHTS: LOD FADE OFF
# Update 38: the COMBAT defaults, each the recommended fix (combat38.hpp index 0), sent at the start for
# whatever live.txt does not keep. All live: none needs a restart.
UPDATE38_DEFAULTS = {'crawl_cap': 'auto', 'zip_mode': 'spidyvr', 'aim_assist': 'spidyvr', 'ball_look': 'ours',
                     'punch_mode': 'both', 'ring_anchor': 'hand', 'holo_open': 'tap', 'wall_tilt': 'safe',
                     'web_rope': 'rope', 'lunge': 'game_button', 'ball_fire': 'press',
                     # Update 38.1
                     'aim_axis': 'hand_-y', 'ring_layer': 'newest', 'lunge_from': '2.5_m', 'lunge_speed': '2.2',
                     'lunge_aim': 'steady', 'punch_angle': 'wide_.2', 'ball_lead': 'on_target', 'blood_look': 'brutal',
                     # Update 38.2 (the first value of each, the fix): aim_assist smart, punch_mode targeted,
                     # ring_anchor wrist, holo_open forearm, ring_layer hold, blood_look brutal
                     'melee_anim': 'every_hit', 'gadget_keys': '38.2', 'grab_web': 'assist', 'mirror_look': 'suit',
                     'gadget_feel': 'easy',
                     # Update 38.3
                     'look_lock': 'quick', 'strike_steer': 'to_lock', 'far_windows': '2x', 'gadget_hint': 'on',
                     # Version 0.0.2
                     'aim_strength': 'strong', 'ball_hit': 'ours_only',
                     # Version 0.0.3 (each experimental one off)
                     'rope_grab': 'off', 'rope_strength': 'normal', 'wall_stick': 'off', 'auto_perf': 'off',
                     'perf_target': 'auto', 'perf_floor': 'medium', 'perf_status': 'on',
                     'iron_man': 'off', 'mirror_view': 'off',
                     # Version 0.0.5
                     'hero_height': '1.00x', 'hero_damage': 'off',
                     'punch_sense': 'forgiving', 'sfx_volume': '100%', 'supersonic': 'on', 'supersonic_speed': '2x',
                     # Version 0.0.6 (the heroes experimental: off)
                     'daredevil': 'off', 'hulk': 'off', 'daredevil_punch': '3x',
                     # Version 0.0.62 (HIT INDICATOR off: the user's call; HAND FLIPS on: 0.0.6's behaviour).
                     # 0.0.73 lights: LENS FLARES OFF IN VR (was game; test 4: flare streaks strobing, headlights
                     # ghosting; SpidyVR's PC had them off). A RESTART setting: run_game_vr reads lens_flares_off().
                     'hit_indicator': 'off', 'hand_flips': 'on', 'lens_flares': 'off_in_vr',
                     # Version 0.0.62 (the SpidyVR comparison; 0.0.6's: game_move, 0.0.6)
                     'punch_hits': 'game_instant', 'foe_track': 'live',
                     'beacons_vision': 'on',  # Version 0.0.62 (the user's call)
                     # Version 0.0.7 (the heroes experimental: off; the rest as 0.0.62)
                     'batman': 'off', 'wolverine': 'off', 'superman': 'off', 'punisher': 'off',
                     'batarang_chain': '25%', 'easy_reload': 'auto', 'holster_hands': 'same_side',
                     'baton_holsters': 'on', 'baton_look': 'classic', 'batarang_style': 'default',
                     'gun_models': 'built-in',
                     # Version 0.0.7 CAPTAIN AMERICA (off; RIGHT arm (LEFT selectable), 35 HP, chain on, block off, built-in)
                     'captain_america': 'off', 'shield_arm': 'right', 'shield_damage': '35hp', 'shield_chain': 'on',
                     'shield_block': 'off', 'shield_look': 'built-in',
                     # Version 0.0.72 (TEST)
                     'thor': 'off', 'thor_lightning': 'on', 'thor_storm': 'on', 'thor_chain': 'on', 'green_lantern': 'off', 'gl_flight': 'on', 'gl_fist': 'on', 'gl_beam': 'on', 'gl_bubble': 'on', 'gl_chain': 'on', 'gl_charge': 'on', 'spider_climb_only': 'on', 'uppercut': 'on', 'smoke_blind': 'on', 'dd_grapple': 'on', 'dd_parry': 'on', 'iron_hud': 'on', 'punisher_rage': 'on', 'reputation': 'on', 'survival': 'off', 'punisher_suit': 'vest', 'natural_invincible': 'on', 'hulk_rage': 'on', 'rage_blood': 'extreme', 'rage_tint': 'normal', 'fire_douse': 'on', 'shield_slam': 'on', 'punisher_hook': 'on', 'claw_climb': 'off', 'npc_shove': 'on', 'faction': 'auto', 'hero_suit': 'default', 'test_unlocks': 'off', 'ultimates': 'on', 'perk_branch': 'auto', 'own_suit': 'off', 'perch_takedown': 'on', 'takedown_light': 'on', 'punisher_van': 'on', 'thor_hammer': 'boooop', 'game_body': 'off', 'thor_hammer_model': 'on', 'thor_flight': 'on', 'suit_body': 'arms', 'cap_sprint': 'on', 'cull_margin': '10deg', 'shadow_match': 'on', 'calib_look': 'holo', 'fly_pose': 'lean', 'weapon_collision': 'on', 'light_hold': 'on', 'van_screen': 'on', 'palm_blast': 'palm', 'hero_menu': 'holo_tiles', 'rep_log': 'on', 'van_pedals': 'wheel_hand', 'iron_hands': 'on', 'dd_grapple_aim': 'on', 'wolverine_claws': 'on',
                     'dd_baton_tip': 'on',  # 0.0.73 DD BATON: ON (new features ship on, switchable off)
                     'light_checks': 'on', 'mp_solo_test': 'off',
                     'claw_level': 'on', 'mp_player2_body': 'suit_look', 'coming_soon': 'on', 'hideouts': 'on', 'car_music': 'in_vehicles', 'seated_driving': 'auto_sit', 'entry_facing': 'play_space', 'hideout_hold': 'hold', 'throw_swing': 'on', 'glide_tilt': 'on', 'mp_place': 'world', 'punisher_arsenal': 'on', 'scope_zoom': '4x', 'mag_eject': 'b_y', 'batmobile': 'on', 'batmobile_choice': '1989', 'cabin_clear': 'on', 'car_paint': 'satin', 'seated_tools': 'blocked', 'dash_pointer': 'on', 'crime_gps': 'on', 'wheel_first': 'on', 'cave_quiet': 'on', 'finger_ray': 'on', 'dash_inside': 'on', 'cockpit_glow': 'on', 'punisher_quick_hook': 'on', 'grapple_yank': 'on', 'sure_grapple': 'on', 'belt_zones': 'on'}  # 0.0.73 AA SHARPEN MATCH: ON (new features ship on, switchable off)  # 0.0.73 LIGHT CHECKS: ON (the eyes' light-glow query room)
UPDATE38_DEFAULTS.update({'aim_assist': 'smart', 'punch_mode': 'targeted', 'ring_anchor': 'wrist',
                          'holo_open': 'forearm', 'ring_layer': 'hold'})
# Version 0.0.72 MODEL LOOKS (the user, 27 Oct, after 0.0.71: "the guns look awful and NOT like the
# picked Sketchfab models"): 0.0.7-0.0.71 started every model look on its built-in stand-in (index 0)
# and nothing ever turned the shipped Models\ on. Now the models are the start values; BUILT-IN /
# CLASSIC / DEFAULT stay selectable. migrate_072 sets them once over an existing live.txt.
MODEL_LOOKS_072 = {'gun_models': 'models', 'shield_look': 'model', 'baton_look': 'model', 'batarang_style': 'eira'}
UPDATE38_DEFAULTS.update(MODEL_LOOKS_072)
# Update 37.2: the startup checks (tests): these must start this way on a fresh install and over an
# existing live.txt (migrate_372, once).
STARTUP_ON = {'eye_temporal': 1, 'far_shadows': 2, 'sharpen': 140}
# Update 37.2: what migrate_372 sets once in an existing live.txt (the settings above whose old value
# the player saw in run371, and the Update 36 values back).
# 0.0.73 lights: eye_bloom 0 (was 1): an old live.txt reaching this after migrate_073t5 (main() runs that
# first) must not get EYE BLOOM COPY back.
MIGRATE_372 = {'sharpen': 140, 'eye_temporal': 1, 'far_shadows': 2, 'eye_bloom': 0, 'shared_lod': 2,
               'bloom_fx': 0, 'aim_steer': 0, 'ring_face': 0, 'wall_crawl': 0, 'web_bend': 100}
def startup_line(current):
    """Update 37.2: one console line on STARTUP_ON as the session runs them (current: LiveFile.current)."""
    def norm(name, value):
        try:
            return export_value(name, value)
        except Exception:
            return value
    names = {'eye_temporal': 'EYE AA', 'far_shadows': 'FAR SHADOWS EYES+CACHE', 'sharpen': 'sharpen 140'}
    parts, off = [], []
    for name, want in STARTUP_ON.items():
        ok = name in current and norm(name, current[name]) == norm(name, want)
        parts.append(f"{names.get(name, name)} {'ON' if ok else 'NOT ON (' + str(current.get(name)) + ')'}")
        if not ok:
            off.append(name)
    return 'Update 37.2 start-up: ' + ', '.join(parts) + ('.' if not off else ' - check live.txt.')
MIGRATED_372 = ('# Update 37.2: EYE AA, FAR SHADOWS EYES+CACHE and sharpen 140 set once (migrated; '
                'a value chosen after this line stays)')
# Update 37: biased exports (the export takes value + bias).
BIAS = {'ring_tilt': 60, 'exposure': 20, 'warmth': 100, 'tint': 100}
# Update 19: music::visualizerKey's order, the first the default.
VISUALIZERS = ('original', 'bars', 'fractal_bloom', 'tunnel', 'starburst')
# Update 18: the styles and each one's shades, as web_style::key and web_style::shadeKey; each list's first
# shade the default. Update 20: the default style is messy (DEFAULT_WEB_STYLE), no longer the first.
WEB_STYLES = ('90s', 'messy', 'modern', 'symbiote', 'energy')
DEFAULT_WEB_STYLE = 'messy'
WEB_SHADES = {'90s': ('cream', 'ivory', 'parchment', 'warm_grey'),
              'messy': ('silver', 'pearl', 'smoke', 'frost'),
              'modern': ('bright_white', 'platinum', 'ice', 'chrome'),
              'symbiote': ('blue_sheen', 'purple_sheen', 'crimson_sheen', 'matte'),
              'energy': ('blue', 'red', 'green', 'orange', 'purple', 'gold')}
for _style in WEB_STYLES:
    SETTINGS[f'web_color_{_style}'] = ((0, len(WEB_SHADES[_style]) - 1), 'SpidyWebColor',
                                       f'{_style} web colour {{}}')
# Which style a shade's word belongs to (each word is one style's only).
SHADE_STYLE = {word: style for style in WEB_STYLES for word in WEB_SHADES[style]}
# Settings that take decimals, and what the export is given per unit (web_width: tenths of a millimetre,
# hud_scale: percent).
SCALE = {'web_width': 100, 'hud_scale': 100, 'exposure': 10, 'vr_taa_still': 1000}  # Update 37.2: exposure in tenths of EV
# Settings that take a word: the words, and the number the export is given for each.
# Update 17: the themes and text colours in wrist_hud::themeKey/textColorKey's order.
CHOICE_NAMES = {'hud_hand': ('left', 'right'),
                'walk_legs': ('on', 'off'),  # Version 0.0.74 test 11
                'van_no_flips': ('on', 'off'),  # 0.0.74 test 10 VAN NO FLIPS
                'car_collision': ('on', 'off'),  # 0.0.74 test 10 CAR COLLISION
                'dd_quick_grapple': ('on', 'off'),  # 0.0.74 test 10 DD QUICK GRAPPLE
                'suit_probe': ('off', 'on'),  # 0.0.76 SUIT PROBE (read-only)
                'game_webs': ('on', 'off'),  # 0.0.76 GAME WEBS ONLY
                'trigger_guard': ('on', 'off'),  # 0.0.76 TRIGGER GUARD
                'fly_hold': ('on', 'off'),  # 0.0.74 test 10 FLY HOLD
                'fly_steer': ('on', 'off'),  # 0.0.74 test 10 FLY STEER
                'fly_flips': ('on', 'off'),  # 0.0.74 test 10 FLY FLIPS
                'hitch_hold': ('on', 'off'),  # 0.0.76 HITCH HOLD
                'story_swap': ('view', 'dpad_left', 'dpad_right', 'off'),  # HERO VR 0.0.77 STORY INPUTS
                'story_throw': ('on', 'off'),  # HERO VR 0.0.77 STORY INPUTS
                'story_abilities': ('on', 'off'),  # HERO VR 0.0.77 STORY MOVES
                'x_button': ('game', 'view'),  # HERO VR 0.0.77 X IS THE GAME'S X
                'screen_heal': ('on', 'off'),  # HERO VR 0.0.77 HEAL ANYWHERE
                'cutscenes': ('flat', '3d', 'immersive'),  # HERO VR 0.0.77 CUTSCENES
                'story_throw_aim': ('look', 'point', 'off'),  # HERO VR 0.0.77 STORY MOVES
                'story_dodge': ('on', 'off'),  # HERO VR 0.0.77 STORY MOVES
                'head_dodge': ('fight', 'always', 'off'),  # HERO VR 0.0.77 STORY MOVES
                'story_sprint': ('on', 'off'),  # HERO VR 0.0.77 STORY INPUTS (sprint)
                'prompt_window': ('off', 'debug_full'),  # HERO VR 0.0.77 PROMPT WINDOW (debug only now)
                'prompt_cards': ('on', 'off'),  # HERO VR 0.0.77 PROMPT CARDS
                'waypoints': ('scan', 'always', 'off'),  # HERO VR 0.0.77 WAYPOINT
                'wrist_map': ('on', 'off'),  # HERO VR 0.0.77 WRIST MAP
                'wrist_map_source': ('hud', 'frame'),  # HERO VR 0.0.77 CUT7
                'wrist_map_holo': ('on', 'off'),  # HERO VR 0.0.77 CUT7
                'see_through_depth': ('auto', 'always'),  # HERO VR 0.0.77 CUT7
                'diag_logs': ('quiet', 'full'),  # HERO VR 0.0.77 CUT7
                'cut_note': ('off', 'on'),  # HERO VR 0.0.77 CUT7
                'wall_view': ('level', 'turned'),  # HERO VR 0.0.77 CUT7
                'game_wall_anims': ('off', 'on'),  # 79.6 GAME WALL ANIMS
                'webline_marker': ('on', 'off'),  # 79.10 WEB LINE MARKER (0 on, 1 off)
                'ledge_jump': ('all', 'game'),  # HERO VR 0.0.77 CUT7
                'punch_web': ('on', 'off'),  # HERO VR 0.0.77 CUT7
                'throw_watch': ('on', 'off'),  # HERO VR 0.0.77 CUT8
                'boss_y_card': ('on', 'off'),  # HERO VR 0.0.78 cut15
                'boss_gate': ('on', 'off'),  # HERO VR 0.0.78 cut16
                'ui_dump': ('on', 'off'),  # HERO VR 0.0.78 cut18
                'prompt_layer': ('on', 'off'),  # HERO VR 0.0.78 cut21
                'hud_fix': ('on', 'off'),  # HERO VR 0.0.84 HUD FIX
                'hud_source': ('auto', 'game', 'head'),  # HERO VR 0.0.84 HUD FIX
                'window_fix': ('on', 'off'),  # HERO VR 0.0.85 WINDOWS
                'webline_gesture': ('on', 'off', 'anywhere'),  # HERO VR 0.0.79.1 web-mechanics test
                'webline_mode': ('grip', 'wrists', 'twohand'),  # 0.0.82 WEBLINE MODES
                'slingshot': ('on', 'off'),  # 0.0.83 SLINGSHOT
                'swing_kick': ('off', 'on'),  # 0.0.83 SWING KICK
                'swing_assist': ('on', 'off'),  # HERO VR 0.0.82 SWING ASSIST
                'enemy_grip_split': ('off', 'on'),  # HERO VR 0.0.79.1 (t2145: opt-in)
                'camera_hero': ('auto', 'camera', 'scanner', 'off'),  # HERO VR 79.9 CAMERA GESTURE
                'prop_probe': ('on', 'off'),  # HERO VR 79.2 PROP PROBE (read-only)
                'world_light': ('game', 'game_soft', 'studio'),  # HERO VR 0.0.78 WORLD LIGHT
                'world_shadow': ('on', 'vehicles', 'off'),  # HERO VR 0.0.78 WORLD LIGHT
                'boss_damage': ('on', 'off', 'strong'),  # HERO VR 0.0.77 BOSS DAMAGE
                'fly_look_up': ('on', 'off'),  # 0.0.74 test 10 FLY LOOK UP (the Y-tap view)
                'fly_classic': ('off', 'on'),  # HERO VR 0.0.76 FLIGHT (off: the reworked flight)
                'hud_theme': ('spiderman', 'contrast', 'deutan', 'tritan', 'mono', 'raimi'),
                'hud_text_color': ('theme', 'white', 'yellow', 'cyan'),
                'web_style': WEB_STYLES,
                'web_start': ('wrist', 'palm'),
                'eye_debug': ('off', 'same'),
                'address_finder': ('off', 'on'),
                'eye_lod': ('off', 'on'),
                'music_visualizer': VISUALIZERS,
                'color_filter': ('none', 'vivid', 'golden', 'neon', 'raimi', 'noir', 'animated', 'metropolis', 'smallville',
                                 'gotham', 'cyberpunk', 'synthwave'),
                'foveated': ('off', 'light', 'balanced', 'aggressive'),
                'npc_fade': ('game', 'off', 'switch'),
                # Update 38 (combat38::optionInfo's values, in order)
                'crawl_cap': ('auto', 'with_flag', 'off'),
                'zip_mode': ('spidyvr', 'both', 'distance', 'aimed'),
                'aim_assist': ('smart', 'spidyvr', 'cone_20', 'off'),
                'ball_look': ('ours', 'wrist', 'glob', 'game_only'),
                'punch_mode': ('targeted', 'both', 'gesture', 'contact'),
                'ring_anchor': ('wrist', 'hand', 'world'),
                'holo_open': ('forearm', 'palm_look', 'click', 'f8_only'),
                'wall_tilt': ('safe', 'off'),
                'web_rope': ('rope', 'fibre'),
                'lunge': ('game_button', 'spidyvr_move'),
                'ball_fire': ('press', 'release'),
                # Update 38.1
                'aim_axis': ('hand_-y', 'aim_pose', 'old_-z'),
                'ring_layer': ('hold', 'newest', 'image'),
                'lunge_from': ('2.5_m', '1.3_m', '4_m'),
                'lunge_speed': ('2.2', '2.6', '1.9'),
                'lunge_aim': ('steady', '38'),
                'punch_angle': ('wide_.2', '38_.35', 'any_0'),
                'ball_lead': ('on_target', 'always'),
                'blood_look': ('brutal', 'big', '37_small'),
                # Update 38.2
                'melee_anim': ('every_hit', 'game', 'spaced'),
                'gadget_keys': ('38.2', 'game_default', 'custom'),
                'grab_web': ('assist', 'exact', 'off'),
                'mirror_look': ('suit', 'figure'),
                'gadget_feel': ('easy', '38.1'),
                # Update 38.3
                'look_lock': ('quick', 'steady'),
                'strike_steer': ('to_lock', 'off'),
                'far_windows': ('2x', '3x', '1.5x', 'game'),
                'gadget_hint': ('on', 'off'),
                # Version 0.0.2
                'aim_strength': ('strong', 'max', 'off', 'low', 'normal'),
                'ball_hit': ('ours_only', '+game_web'),
                # Version 0.0.3
                'rope_grab': ('off', 'on'), 'rope_strength': ('normal', 'low', 'strong'),
                'wall_stick': ('off', 'low_health_only', 'always'), 'auto_perf': ('off', 'on'),
                'perf_target': ('auto', '72', '80', '90', '120'), 'perf_floor': ('medium', 'high', 'low'),
                'perf_status': ('on', 'off'),
                'iron_man': ('off', 'on'), 'mirror_view': ('off', 'test'),
                'hero_height': ('1.00x', '1.15x', '1.30x', '1.45x', '1.60x'), 'hero_damage': ('off', 'on'),
                'punch_sense': ('forgiving', 'max', '0.0.4', 'strict'),
                'sfx_volume': ('100%', '75%', '50%', '25%', 'off'), 'supersonic': ('on', 'off'),
                'supersonic_speed': ('2x', '1.5x', '2.5x', '3x'),
                'daredevil': ('off', 'on_tap', 'on_always'), 'hulk': ('off', 'on'), 'daredevil_punch': ('3x', '1x', '2x', '4x', '5x'),
                'hit_indicator': ('off', 'on'), 'hand_flips': ('on', 'off'), 'lens_flares': ('game', 'off_in_vr'),
                'sm1style': ('on', 'off'),  # 0.0.74 test 10 SM1STYLE
                'vr_aa': ('ours', 'keep', 'smaa', 'game'), 'vr_textures': ('high', 'keep'),  # 0.0.76 VISUAL
                'vr_render': ('native', 'upscaled'),  # 0.0.76 VISUAL
                'vr_ss': ('off', '125', '150', '110'),  # 0.0.76 SPIDY TAA TUNE (110: A-depth TRACE D, a test)
                'vr_sfx_layer': ('on', 'off'),  # 0.0.76 SFX DIAG (0 on, the default)
                'vr_jitter': ('off', 'low', 'med', 'full', 'e5d2746'), 'vr_game_jitter': ('keep', 'off'),  # 79.4: levels (med, 2, the default); 0.0.76 FAR SHAKE (JITTER FIX: off, 1, the default)
                'vr_taa_depth': ('off', 'on', 'auto'),  # 0.0.76 A-depth (off, 0, the default)
                'vr_taa_seam': ('off', 'on'),  # 0.0.76 SEAM TRACE (off, 0, the default)
                'vr_shadow_stable': ('off', 'on'),  # 0.0.76 SHADOW STABLE (off, 0, the default)
                'vr_ao': ('off', 'on'),  # 0.0.76 AO (off, 0, the default since the 0.0.76 HARLEYS fix)
                'vr_texture_detail': ('off', 'on', 'aniso', 'quality'),  # 0.0.76 TEXTURE DETAIL (off, 0, the default)
                'vr_taa_jitter': ('on', 'off', 'fixed', 'half'),  # 0.0.76 TAA JITTER (0 on, the default)
                'punch_hits': ('game_instant', 'game_move', 'instant_only'), 'foe_track': ('live', '0.0.6'),
                'beacons_vision': ('on', 'off'),
                'batman': ('off', 'on'), 'wolverine': ('off', 'on'), 'superman': ('off', 'on'), 'punisher': ('off', 'on'),
                'batarang_chain': ('25%', '50%', '75%', '100%', 'off'), 'easy_reload': ('auto', 'realistic'),
                'holster_hands': ('same_side', 'either_hand'), 'baton_holsters': ('on', 'always_on'),
                'baton_look': ('classic', 'club', 'model'), 'batarang_style': ('default', 'eira', 'clooney', 'joker'),
                'gun_models': ('built-in', 'models'),
                'captain_america': ('off', 'on'), 'shield_arm': ('right', 'left'),
                'shield_damage': ('35hp', '20hp', '50hp', '70hp'), 'shield_chain': ('on', 'off'),
                'shield_block': ('off', 'experimental'), 'shield_look': ('built-in', 'model'),
                'thor': ('off', 'on'), 'thor_lightning': ('on', 'off'), 'thor_storm': ('on', 'off'), 'thor_chain': ('on', 'off'), 'green_lantern': ('off', 'on'), 'gl_flight': ('on', 'off'), 'gl_fist': ('on', 'off'), 'gl_beam': ('on', 'off'), 'gl_bubble': ('on', 'off'), 'gl_chain': ('on', 'off'), 'gl_charge': ('on', 'off'), 'spider_climb_only': ('on', 'off'), 'uppercut': ('on', 'off'), 'smoke_blind': ('on', 'off'), 'dd_grapple': ('on', 'off'), 'dd_parry': ('on', 'off'), 'iron_hud': ('on', 'off'), 'punisher_rage': ('on', 'off'), 'reputation': ('on', 'off'), 'survival': ('off', 'on'), 'punisher_suit': ('vest', 'warzone'), 'natural_invincible': ('on', 'off'), 'hulk_rage': ('on', 'off'), 'rage_blood': ('extreme', 'normal', 'off'), 'rage_tint': ('normal', 'strong', 'subtle', 'off'), 'fire_douse': ('on', 'off'), 'shield_slam': ('on', 'off'), 'punisher_hook': ('on', 'off'), 'claw_climb': ('off', 'on'), 'npc_shove': ('on', 'off'), 'faction': ('auto', 'vanilla', 'the hand', 'hydra', 'joker gang'), 'hero_suit': ('default', 'next'), 'test_unlocks': ('off', 'suits', 'ultimates', 'all'), 'ultimates': ('on', 'off'), 'perk_branch': ('auto', 'chain_first', 'hold_points', 'perks_off'), 'own_suit': ('off', 'on'), 'perch_takedown': ('on', 'off'), 'takedown_light': ('on', 'off'), 'punisher_van': ('on', 'off'), 'thor_hammer': ('boooop', 'devilseye', 'love_thunder', 'fccooper'), 'game_body': ('off', 'on'), 'thor_hammer_model': ('on', 'off'), 'thor_flight': ('on', 'off'), 'suit_body': ('arms', 'full_body', 'off'), 'cap_sprint': ('on', 'off'), 'cull_margin': ('10deg', '6deg', '15deg', '20deg'), 'shadow_match': ('on', 'off'), 'calib_look': ('holo', 'classic'), 'fly_pose': ('lean', 'upright'), 'weapon_collision': ('on', 'off'), 'light_hold': ('on', 'strong', 'off'), 'van_screen': ('on', 'off'), 'palm_blast': ('palm', 'aim'), 'hero_menu': ('holo_tiles', 'classic'), 'rep_log': ('on', 'off'), 'van_pedals': ('wheel_hand', 'classic'), 'dd_baton_tip': ('on', 'off'), 'iron_hands': ('on', 'off'), 'dd_grapple_aim': ('on', 'off'), 'wolverine_claws': ('on', 'off'), 'light_checks': ('on', 'off'), 'mp_solo_test': ('off', 'on'), 'claw_level': ('on', 'off'), 'mp_player2_body': ('suit_look', 'figure'), 'coming_soon': ('on', 'off'), 'hideouts': ('on', 'off'), 'car_music': ('in_vehicles', 'always', 'off'), 'seated_driving': ('auto_sit', 'sit_button', 'off', 'height_only'), 'entry_facing': ('play_space', 'head'), 'hideout_hold': ('hold', 'tap'), 'glide_tilt': ('on', 'off'), 'mp_place': ('world', 'buddy'), 'punisher_arsenal': ('on', 'off'), 'scope_zoom': ('4x', '6x', '8x', '2.5x'), 'mag_eject': ('b_y', 'a_x', 'stick'), 'throw_swing': ('on', 'off'), 'batmobile': ('on', 'off'), 'batmobile_choice': ('1989', 'odami', 'forever', 'forever2'), 'cabin_clear': ('on', 'off'), 'car_paint': ('satin', 'flat', 'classic'), 'seated_tools': ('blocked', 'allowed'), 'dash_pointer': ('on', 'off'), 'crime_gps': ('on', 'off'), 'wheel_first': ('on', 'off'), 'cave_quiet': ('on', 'off'), 'finger_ray': ('on', 'off'), 'dash_inside': ('on', 'off'), 'cockpit_glow': ('on', 'off'), 'punisher_quick_hook': ('on', 'off'), 'grapple_yank': ('on', 'off'), 'sure_grapple': ('on', 'off'), 'belt_zones': ('on', 'off'),
                'web_color': tuple(SHADE_STYLE),
                **{f'web_color_{style}': WEB_SHADES[style] for style in WEB_STYLES}}
CHOICES = {'hud_hand': {'left': 0, 'right': 1, 'l': 0, 'r': 1, '0': 0, '1': 1},
           'hud_theme': {**{w: i for i, w in enumerate(CHOICE_NAMES['hud_theme'])}, **{str(i): i for i in range(6)},
                         'spider-man': 0, 'spider_man': 0, 'default': 0, 'high_contrast': 1, 'protan': 2,
                         'deuteranopia': 2, 'protanopia': 2, 'tritanopia': 3, 'monochrome': 4, 'grey': 4,
                         'gray': 4, '2000s_raimi': 5, '2000s': 5},
           'hud_text_color': {**{w: i for i, w in enumerate(CHOICE_NAMES['hud_text_color'])},
                              **{str(i): i for i in range(4)}},
           'web_start': {'wrist': 0, 'palm': 1, 'shooter': 0, 'heel': 1, '0': 0, '1': 1},
           'eye_debug': {'off': 0, 'same': 1, 'on': 1, 'normal': 0, 'stereo': 0, 'mono': 1, 'left': 1, 'flat': 1,
                         '0': 0, '1': 1},
           'address_finder': {'off': 0, 'on': 1, 'start': 1, 'stop': 0, '0': 0, '1': 1},
           'eye_lod': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'color_filter': {'none': 0, 'vivid': 1, 'golden': 2, 'golden_hour': 2, 'neon': 3, 'night_neon': 3,
                            'raimi': 4, '2000s_raimi': 4, '2000s': 4, 'noir': 5, 'animated': 6, '90s_animated': 6,
                            '90s': 6, 'cartoon': 6, 'metropolis': 7, 'smallville': 8, 'gotham': 9, 'cyberpunk': 10,
                            'synthwave': 11, **{str(i): i for i in range(12)}},
           'foveated': {'off': 0, 'light': 1, 'balanced': 2, 'aggressive': 3, **{str(i): i for i in range(4)}},
           'npc_fade': {'game': 0, 'off': 1, 'switch': 2, 'switch_only': 2, **{str(i): i for i in range(3)}},
           # Update 38: each COMBAT setting's words (and its numbers, and a few spellings)
           **{name: {**{w: i for i, w in enumerate(words)}, **{str(i): i for i in range(len(words))}}
              for name, words in (('crawl_cap', ('auto', 'with_flag', 'off')),
                                  ('zip_mode', ('spidyvr', 'both', 'distance', 'aimed')),
                                  ('ball_fire', ('press', 'release')),
                                  ('punch_mode', ('targeted', 'both', 'gesture', 'contact')),
                                  ('ring_anchor', ('wrist', 'hand', 'world')),
                                  ('wall_tilt', ('safe', 'off')),
                                  # Update 38.2
                                  ('gadget_keys', ('38.2', 'game_default', 'custom')),
                                  ('mirror_look', ('suit', 'figure')),
                                  ('gadget_feel', ('easy', '38.1')),
                                  # Update 38.3
                                  ('look_lock', ('quick', 'steady')),
                                  ('strike_steer', ('to_lock', 'off')),
                                  ('gadget_hint', ('on', 'off')))},
           # Version 0.0.4: EVERY HIT first (0, the number PUNCH ONLY had: a saved punch_only or 0 is the new
           # default); SPACED is 0.0.3's punch only, now 2
           'melee_anim': {'every_hit': 0, 'every': 0, 'punch_only': 0, 'game': 1, 'spaced': 2, '0': 0, '1': 1, '2': 2},
           # Update 38.3: ASSIST first; 38.2's ENEMY was the exact ray hit
           'grab_web': {'assist': 0, 'on': 0, 'exact': 1, 'enemy': 1, 'ray': 1, 'off': 2, '0': 0, '1': 1, '2': 2},
           'far_windows': {'2x': 0, '2': 0, '200': 0, '3x': 1, '300': 1, '1.5x': 2, '150': 2, 'game': 3, 'off': 3,
                           '100': 3, '0': 0, '1': 1, '3': 3},
           # Update 38.2: SMART first; 38.1's words keep their meaning (wide_35 -> cone_20, the nearest left)
           'aim_assist': {'smart': 0, 'on': 0, 'spidyvr': 1, 'spidy': 1, '38.1': 1, 'cone_20': 2, '20': 2, 'cone': 2,
                          'wide_35': 2, 'wide': 2, '35': 2, 'off': 3, '0': 0, '1': 1, '2': 2, '3': 3},
           'lunge': {'game_button': 0, 'game': 0, 'button': 0, 'spidyvr_move': 1, 'spidyvr': 1, 'move': 1,
                     '0': 0, '1': 1},
           'ball_look': {'ours': 0, 'mod': 0, 'wrist': 1, 'glob': 2, 'glow': 2, 'game_only': 3, 'game': 3,
                         '0': 0, '1': 1, '2': 2, '3': 3},  # Version 0.0.2 order
           'aim_strength': {'strong': 0, 'max': 1, 'maximum': 1, 'off': 2, 'low': 3, 'normal': 4,
                            '0': 0, '1': 1, '2': 2, '3': 3, '4': 4},
           'ball_hit': {'ours_only': 0, 'ours': 0, '+game_web': 1, 'game_web': 1, 'game': 1, '0': 0, '1': 1},
           # Version 0.0.3
           'rope_grab': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'rope_strength': {'normal': 0, 'low': 1, 'strong': 2, '0': 0, '1': 1, '2': 2},
           'wall_stick': {'off': 0, 'low_health_only': 1, 'low_health': 1, 'low': 1, 'always': 2, '0': 0, '1': 1, '2': 2},
           'auto_perf': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'perf_target': {'auto': 0, '72': 1, '80': 2, '90': 3, '120': 4},
           'perf_floor': {'medium': 0, 'high': 1, 'low': 2, '0': 0, '1': 1, '2': 2},
           'perf_status': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'iron_man': {'off': 0, 'on': 1, 'web': 0, 'repulsor': 1, '0': 0, '1': 1},
           'mirror_view': {'off': 0, 'test': 1, 'on': 1, '0': 0, '1': 1},
           'hero_height': {'1.00x': 0, '1.15x': 1, '1.30x': 2, '1.45x': 3, '1.60x': 4, '1.00': 0, '1.15': 1,
                           '1.30': 2, '1.45': 3, '1.60': 4, '1.6': 4, 'off': 0, 'hulk': 4, '0': 0, '1': 1,
                           '2': 2, '3': 3, '4': 4},
           'hero_damage': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'punch_sense': {'forgiving': 0, 'max': 1, '0.0.4': 2, 'old': 2, 'strict': 3, '0': 0, '1': 1, '2': 2, '3': 3},
           'sfx_volume': {'100%': 0, '75%': 1, '50%': 2, '25%': 3, 'off': 4, '100': 0, '75': 1, '50': 2, '25': 3,
                          '0': 0, '1': 1, '2': 2, '3': 3, '4': 4},
           'supersonic': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'supersonic_speed': {'2x': 0, '1.5x': 1, '2.5x': 2, '3x': 3, '2': 0, '1.5': 1, '2.5': 2, '3': 3, '0': 0, '1': 1},
           'daredevil': {'off': 0, 'on': 1, 'on_tap': 1, 'tap': 1, 'on_always': 2, 'always': 2, '0': 0, '1': 1, '2': 2},
           'hulk': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'daredevil_punch': {'3x': 0, '1x': 1, '2x': 2, '4x': 3, '5x': 4, '3': 0, '1': 1, '2': 2, '4': 3, '5': 4},
           'hit_indicator': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'hand_flips': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'lens_flares': {'game': 0, 'off_in_vr': 1, 'off': 1, '0': 0, '1': 1},
           'sm1style': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 SM1STYLE
           'vr_aa': {'ours': 0, 'taa': 0, 'keep': 1, 'smaa': 2, 'game': 3, 'sm1style': 3, '0': 0, '1': 1, '2': 2, '3': 3},  # 0.0.76 SPIDY TAA
           'vr_textures': {'high': 0, 'keep': 1, 'game': 1, '0': 0, '1': 1},  # 0.0.76 VISUAL
           'vr_render': {'native': 0, 'upscaled': 1, '100': 0, '67': 1, '0': 0, '1': 1},  # 0.0.76 VISUAL
           'vr_ss': {'off': 0, '100': 0, '125': 1, '150': 2, '110': 3, '0': 0, '1': 1, '2': 2, '3': 3},  # 0.0.76 SPIDY TAA TUNE
           'vr_sfx_layer': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.76 SFX DIAG: 0 on default
           'vr_jitter': {'off': 0, 'low': 1, 'med': 2, 'medium': 2, 'full': 3, 'on': 3, 'e5d2746': 4, 'e5d': 4, 'old': 4,
                         '0': 0, '1': 1, '2': 2, '3': 3, '4': 4},  # 79.4 EYE JITTER levels ('on' = full)
           'vr_taa_jitter': {'on': 0, 'off': 1, 'fixed': 2, 'half': 3, '0': 0, '1': 1, '2': 2, '3': 3},  # 0.0.76 TAA JITTER
           'vr_game_jitter': {'keep': 0, 'on': 0, 'game': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.76 JITTER FIX: 1 off default
           'vr_taa_depth': {'off': 0, 'on': 1, 'auto': 2, '0': 0, '1': 1, '2': 2},  # 0.0.76 A-depth: 0 off default
           'vr_taa_seam': {'off': 0, 'on': 1, '0': 0, '1': 1},  # 0.0.76 SEAM TRACE: 0 off default
           'vr_shadow_stable': {'off': 0, 'on': 1, '0': 0, '1': 1},  # 0.0.76 SHADOW STABLE: 0 off default
           'vr_ao': {'off': 0, 'on': 1, '0': 0, '1': 1},  # 0.0.76 AO
           'vr_texture_detail': {'off': 0, 'on': 1, 'aniso': 2, 'quality': 3, '0': 0, '1': 1, '2': 2, '3': 3},  # 0.0.76 TEXTURE DETAIL
           'punch_hits': {'game_instant': 0, 'game_move': 1, 'instant_only': 2, 'instant': 2, '0': 0, '1': 1, '2': 2},
           'foe_track': {'live': 0, '0.0.6': 1, 'old': 1, '0': 0, '1': 1},
           'beacons_vision': {'on': 0, 'off': 1, '0': 0, '1': 1},
           # Version 0.0.7
           'batman': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'wolverine': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'superman': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'punisher': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'batarang_chain': {'25%': 0, '50%': 1, '75%': 2, '100%': 3, 'off': 4, '25': 0, '50': 1, '75': 2, '100': 3,
                              '0': 0, '1': 1, '2': 2, '3': 3, '4': 4},
           'easy_reload': {'auto': 0, 'realistic': 1, 'easy': 0, '0': 0, '1': 1},
           'holster_hands': {'same_side': 0, 'either_hand': 1, 'same': 0, 'either': 1, '0': 0, '1': 1},
           'baton_holsters': {'off': 0, 'on': 0, 'always_on': 1, '0': 0, '1': 1},
           'baton_look': {'classic': 0, '0.0.62': 0, 'club': 1, 'model': 2, 'old': 0, '0': 0, '1': 1, '2': 2},
           'gun_models': {'built-in': 0, 'builtin': 0, 'models': 1, 'model': 1, '0': 0, '1': 1},
           'batarang_style': {'default': 0, 'eira': 1, 'clooney': 2, 'joker': 3, '0': 0, '1': 1, '2': 2, '3': 3},
           # Version 0.0.7 CAPTAIN AMERICA
           'captain_america': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'shield_arm': {'right': 0, 'left': 1, 'r': 0, 'l': 1, '0': 0, '1': 1},
           'shield_damage': {'35hp': 0, '20hp': 1, '50hp': 2, '70hp': 3, '35_hp': 0, '20_hp': 1, '50_hp': 2, '70_hp': 3,
                             '35': 0, '20': 1, '50': 2, '70': 3,
                             '0': 0, '1': 1, '2': 2, '3': 3},
           'shield_chain': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'shield_block': {'off': 0, 'experimental': 1, 'on': 1, '0': 0, '1': 1},
           'shield_look': {'built-in': 0, 'builtin': 0, 'model': 1, 'models': 1, '0': 0, '1': 1},
           # Version 0.0.72 (TEST)
           'thor': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'thor_lightning': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'thor_storm': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'thor_chain': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'green_lantern': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'gl_flight': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'gl_fist': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'gl_beam': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'gl_bubble': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'gl_chain': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'gl_charge': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'spider_climb_only': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'uppercut': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'smoke_blind': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'dd_grapple': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'dd_parry': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'iron_hud': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'punisher_rage': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'reputation': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'survival': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'punisher_suit': {'vest': 0, 'warzone': 1, '0': 0, '1': 1},
           'natural_invincible': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'hulk_rage': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'rage_blood': {'extreme': 0, 'normal': 1, 'off': 2, '0': 0, '1': 1, '2': 2},
           'rage_tint': {'normal': 0, 'strong': 1, 'subtle': 2, 'off': 3, '0': 0, '1': 1, '2': 2, '3': 3},
           'fire_douse': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'shield_slam': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'punisher_hook': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'claw_climb': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'npc_shove': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'faction': {'auto': 0, 'vanilla': 1, 'the hand': 2, 'hydra': 3, 'joker gang': 4, 'joker_gang': 4, 'joker': 4, '0': 0, '1': 1, '2': 2, '3': 3, '4': 4},
           'hero_suit': {'default': 0, 'next': 1, '0': 0, '1': 1},
           'test_unlocks': {'off': 0, 'suits': 1, 'ultimates': 2, 'all': 3, 'on': 3, '0': 0, '1': 1, '2': 2, '3': 3},
           'ultimates': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'perk_branch': {'auto': 0, 'chain_first': 1, 'chain first': 1, 'hold_points': 2, 'hold points': 2, 'hold': 2, 'perks_off': 3, 'perks off': 3, 'off': 3, 'branch1': 1, 'branch2': 2, 'branch3': 3, 'branch_1': 1, 'branch_2': 2, 'branch_3': 3, 'branch 1': 1, 'branch 2': 2, 'branch 3': 3, '0': 0, '1': 1, '2': 2, '3': 3},
           'own_suit': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'perch_takedown': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'takedown_light': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'punisher_van': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.73 test 3: ON first
           'game_body': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'thor_hammer_model': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'thor_flight': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'suit_body': {'arms': 0, 'full_body': 1, 'full body': 1, 'body': 1, 'off': 2, '0': 0, '1': 1, '2': 2},
           'cap_sprint': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'walk_legs': {'on': 0, 'off': 1, '0': 0, '1': 1},  # Version 0.0.74 test 11
           'van_no_flips': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 VAN NO FLIPS
           'car_collision': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 CAR COLLISION
           'dd_quick_grapple': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 DD QUICK GRAPPLE
           'suit_probe': {'off': 0, 'on': 1, '0': 0, '1': 1},  # 0.0.76 SUIT PROBE (read-only)
           'game_webs': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.76 GAME WEBS ONLY
           'trigger_guard': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.76 TRIGGER GUARD
           'fly_hold': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 FLY HOLD
           'fly_steer': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 FLY STEER
           'fly_flips': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 FLY FLIPS
           'hitch_hold': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.76 HITCH HOLD
           'story_swap': {'view': 0, 'dpad_left': 1, 'dpad_right': 2, 'off': 3, 'on': 0,
                          '0': 0, '1': 1, '2': 2, '3': 3},  # HERO VR 0.0.77 STORY INPUTS
           'story_throw': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 STORY INPUTS
           'story_abilities': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 STORY MOVES
           'x_button': {'game': 0, 'view': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 X IS THE GAME'S X
           'screen_heal': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 HEAL ANYWHERE
           'cutscenes': {'flat': 0, '3d': 1, 'immersive': 2, '0': 0, '1': 1, '2': 2},  # HERO VR 0.0.77 CUTSCENES
           'story_throw_aim': {'look': 0, 'point': 1, 'off': 2, 'on': 0, '0': 0, '1': 1, '2': 2},
           'story_dodge': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 STORY MOVES
           'head_dodge': {'fight': 0, 'always': 1, 'off': 2, 'on': 0, '0': 0, '1': 1, '2': 2},
           'story_sprint': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 STORY INPUTS (sprint)
           # HERO VR 0.0.77 PROMPT CARDS: the old prompt_window on / large / 2 (b8b33ce) are off now (0)
           'prompt_window': {'off': 0, 'debug_full': 1, 'on': 0, 'large': 0, '0': 0, '1': 1, '2': 0},
           'prompt_cards': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 PROMPT CARDS
           'waypoints': {'scan': 0, 'always': 1, 'off': 2, '0': 0, '1': 1, '2': 2},  # HERO VR 0.0.77 WAYPOINT
           'wrist_map': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 WRIST MAP
           'wrist_map_source': {'hud': 0, 'frame': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 CUT7
           'wrist_map_holo': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 CUT7
           'see_through_depth': {'auto': 0, 'always': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 CUT7
           'diag_logs': {'quiet': 0, 'full': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 CUT7
           'cut_note': {'off': 0, 'on': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 CUT7
           'wall_view': {'level': 0, 'turned': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 CUT7
           'game_wall_anims': {'off': 0, 'on': 1, '0': 0, '1': 1},  # 79.6 GAME WALL ANIMS
           'webline_marker': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 79.10 WEB LINE MARKER
           'ledge_jump': {'all': 0, 'game': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 CUT7
           'punch_web': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 CUT7
           'throw_watch': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.77 CUT8
           'boss_y_card': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.78 cut15
           'boss_gate': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.78 cut16
           'ui_dump': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.78 cut18
           'prompt_layer': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.78 cut21
           'hud_fix': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.84 HUD FIX
           'hud_source': {'auto': 0, 'game': 1, 'head': 2, '0': 0, '1': 1, '2': 2},  # HERO VR 0.0.84 HUD FIX
           'window_fix': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.85 WINDOWS
           'webline_gesture': {'on': 0, 'off': 1, 'anywhere': 2, 'air': 2, '0': 0, '1': 1, '2': 2},  # 0.0.79.1
           'webline_mode': {'grip': 0, 'wrists': 1, 'twohand': 2, 'two_hand': 2, '0': 0, '1': 1, '2': 2},  # 0.0.82 WEBLINE MODES
           'slingshot': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.83 SLINGSHOT
           'swing_kick': {'off': 0, 'on': 1, '0': 0, '1': 1},  # 0.0.83 SWING KICK
           'swing_assist': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.82 SWING ASSIST
           'enemy_grip_split': {'off': 0, 'on': 1, '0': 0, '1': 1},  # 0.0.79.1 (t2145: opt-in)
           'camera_hero': {'auto': 0, 'camera': 1, 'scanner': 2, 'off': 3, '0': 0, '1': 1, '2': 2, '3': 3},  # 79.9 CAMERA GESTURE
           'prop_probe': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 79.2 PROP PROBE (read-only)
           'world_light': {'game': 0, 'game_soft': 1, 'studio': 2, '0': 0, '1': 1, '2': 2},  # HERO VR 0.0.78
           'world_shadow': {'on': 0, 'vehicles': 1, 'off': 2, '0': 0, '1': 1, '2': 2},  # HERO VR 0.0.78
           'boss_damage': {'on': 0, 'off': 1, 'strong': 2, '0': 0, '1': 1, '2': 2},  # HERO VR 0.0.77 BOSS DAMAGE
           'fly_look_up': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 FLY LOOK UP (the Y-tap view)
           'fly_classic': {'off': 0, 'on': 1, '0': 0, '1': 1},  # HERO VR 0.0.76 FLIGHT
           'cull_margin': {'10deg': 0, '6deg': 1, '15deg': 2, '20deg': 3, '10_deg': 0, '6_deg': 1, '15_deg': 2, '20_deg': 3, '10': 0, '6': 1, '15': 2, '20': 3, '0': 0, '1': 1, '2': 2, '3': 3},
           'shadow_match': {'on': 0, 'off': 1, 'experimental': 0, '0': 0, '1': 1},
           'calib_look': {'holo': 0, 'classic': 1, '0': 0, '1': 1},
           'fly_pose': {'lean': 0, 'upright': 1, '0': 0, '1': 1},
           'weapon_collision': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'light_hold': {'on': 0, 'strong': 1, 'off': 2, '0': 0, '1': 1, '2': 2},
           'van_screen': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'palm_blast': {'palm': 0, 'aim': 1, 'on': 0, 'off': 1, '0': 0, '1': 1},
           'hero_menu': {'holo_tiles': 0, 'classic': 1, 'holo': 0, 'tiles': 0, 'on': 0, 'popup': 1, 'off': 1, '0': 0, '1': 1},
           'rep_log': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'van_pedals': {'wheel_hand': 0, 'wheel': 0, 'classic': 1, 'on': 0, 'off': 1, '0': 0, '1': 1},
           'dd_baton_tip': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'iron_hands': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'dd_grapple_aim': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'wolverine_claws': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'light_checks': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'mp_solo_test': {'off': 0, 'on': 1, '0': 0, '1': 1},
           'claw_level': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'mp_player2_body': {'suit_look': 0, 'figure': 1, 'suit': 0, 'look': 0, 'body': 0, 'stick': 1, '0': 0, '1': 1},
           'coming_soon': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'hideouts': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'car_music': {'in_vehicles': 0, 'vehicles': 0, 'car': 0, 'always': 1, 'off': 2, '0': 0, '1': 1, '2': 2},
           'seated_driving': {'auto_sit': 0, 'auto': 0, 'sit_button': 1, 'button': 1, 'sit': 1, 'off': 2, 'height_only': 3,
                              'height': 3, '0': 0, '1': 1, '2': 2, '3': 3},  # 0.0.74 test 10: AUTO SIT first
           'entry_facing': {'play_space': 0, 'room': 0, 'head': 1, '0': 0, '1': 1},  # 0.0.74 test 10
           'hideout_hold': {'hold': 0, 'tap': 1, '0': 0, '1': 1},  # 0.0.74 test 10
           'throw_swing': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 THROW BY SWING
           'glide_tilt': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 GLIDE TILT
           'mp_place': {'world': 0, 'buddy': 1, '0': 0, '1': 1},  # 0.0.76 MP WORLD
           'punisher_arsenal': {'on': 0, 'off': 1, '0': 0, '1': 1},  # HERO VR 0.0.78
           'scope_zoom': {'4x': 0, '6x': 1, '8x': 2, '2.5x': 3, '0': 0, '1': 1, '2': 2, '3': 3},  # HERO VR 0.0.78
           'mag_eject': {'b_y': 0, 'a_x': 1, 'stick': 2, 'b': 0, 'y': 0, 'a': 1, 'x': 1, '0': 0, '1': 1, '2': 2},  # HERO VR 0.0.78
           'batmobile': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'batmobile_choice': {'1989': 0, 'odami': 1, 'forever': 2, 'forever2': 3, 'forever_2': 3, '0': 0, '1': 1, '2': 2, '3': 3},
           'cabin_clear': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'car_paint': {'satin': 0, 'flat': 1, 'classic': 2, 'test_1': 2, 'test1': 2, '0': 0, '1': 1, '2': 2},
           'seated_tools': {'blocked': 0, 'allowed': 1, '0': 0, '1': 1},
           'dash_pointer': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'crime_gps': {'on': 0, 'off': 1, '0': 0, '1': 1},
           'wheel_first': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 3
           'cave_quiet': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 3
           'finger_ray': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 3
           'dash_inside': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 3
           'cockpit_glow': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 3
           'punisher_quick_hook': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10
           'grapple_yank': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10
           'sure_grapple': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10
           'belt_zones': {'on': 0, 'off': 1, '0': 0, '1': 1},  # 0.0.74 test 10 BELT ZONES
           'thor_hammer': {'boooop': 0, 'devilseye': 1, 'love_thunder': 2, 'love+thunder': 2, 'fccooper': 3, '0': 0, '1': 1, '2': 2, '3': 3},
           # Update 38.1: 38's words kept (safe -> tap, long_press -> click, f8_only -> 3)
           # Update 38.2: FOREARM first (the tap on the forearm the player asked for; 38.1's 'tap' too)
           'holo_open': {'forearm': 0, 'tap': 0, 'palm_look': 1, 'palm': 1, 'look': 1, 'click': 2, 'f8_only': 3,
                         'f8': 3, 'safe': 0, 'long_press': 2, 'long': 2, '0': 0, '1': 1, '2': 2, '3': 3},
           'aim_axis': {'hand_-y': 0, 'hand': 0, '-y': 0, 'hand_y': 0, 'aim_pose': 1, 'aim': 1, 'old_-z': 2, 'old': 2,
                        '-z': 2, '38': 2, '0': 0, '1': 1, '2': 2},
           'ring_layer': {'hold': 0, 'newest': 1, 'headset_rate': 1, 'headset': 1, '38.1': 1, 'image': 2, '38': 2,
                          '0': 0, '1': 1, '2': 2},
           'lunge_from': {'2.5_m': 0, '2.5': 0, '1.3_m': 1, '1.3': 1, '38': 1, '4_m': 2, '4': 2, '0': 0, '1': 1, '2': 2},
           'lunge_speed': {'2.2': 0, '2.6': 1, '38': 1, '1.9': 2, '0': 0, '1': 1, '2': 2},
           'lunge_aim': {'steady': 0, '38': 1, 'loose': 1, '0': 0, '1': 1},
           'punch_angle': {'wide_.2': 0, 'wide': 0, '.2': 0, '0.2': 0, '38_.35': 1, '38': 1, '.35': 1, '0.35': 1,
                           'any_0': 2, 'any': 2, '0': 0, '1': 1, '2': 2},
           'ball_lead': {'on_target': 0, 'target': 0, 'always': 1, '38': 1, '0': 0, '1': 1},
           'blood_look': {'brutal': 0, 'big': 1, '38.1': 1, '37_small': 2, 'small': 2, '37': 2, '0': 0, '1': 1, '2': 2},
           'web_rope': {'rope': 0, 'fibre': 1, 'fiber': 1, '0': 0, '1': 1},
           'web_style': {**{w: i for i, w in enumerate(WEB_STYLES)}, **{str(i): i for i in range(5)},
                         'nineties': 0, '90': 0},
           'music_visualizer': {**{w: i for i, w in enumerate(VISUALIZERS)}, **{str(i): i for i in range(5)},
                                'red_blue': 0, 'classic': 0, 'default': 0, 'fractal': 2, 'bloom': 2,
                                'star_burst': 4, 'stars': 4},
           # web_color: a shade's word (its own style's), or a number (the style chosen now's list)
           'web_color': {**{w: i for i, w in enumerate(SHADE_STYLE)}, **{str(i): i for i in range(6)}},
           **{f'web_color_{style}': {**{w: i for i, w in enumerate(WEB_SHADES[style])},
                                     **{str(i): i for i in range(len(WEB_SHADES[style]))}}
              for style in WEB_STYLES}}


def web_color_code(name, value):
    """SpidyWebColor's argument for web_color or web_color_<style> = `value`: the shade (bits 0-3) and
    its style + 1 (bits 4-7; 0 the style chosen now, for web_color = a number)."""
    word = str(value)
    if name == 'web_color':
        if word in SHADE_STYLE:
            style = SHADE_STYLE[word]
            return (WEB_STYLES.index(style) + 1) << 4 | WEB_SHADES[style].index(word)
        return int(word) & 15
    style = name.removeprefix('web_color_')
    shade = WEB_SHADES[style].index(word) if word in WEB_SHADES[style] else int(word)
    return (WEB_STYLES.index(style) + 1) << 4 | shade


def export_value(name, value):
    """The whole number the setting's export takes for `value`."""
    if name.startswith('web_color'):
        return web_color_code(name, value)
    if name in CHOICES:
        return CHOICES[name][str(value)]
    number = int(round(value * SCALE.get(name, 1))) + BIAS.get(name, 0)
    if name in VIEW_GATES:
        return VIEW_GATES[name] << 16 | number
    if name in WORLD_LOG_KINDS:
        return WORLD_LOG_KINDS[name] << 16 | number
    return number
# What a line may name instead (the launcher's own words).
ALIASES = {'blood': 'blood_splatter', 'worldlog': 'world_log', 'world_trace': 'world_log', 'eye_trail': 'trail', 'eyetrail': 'trail', 'motion_blur': 'trail', 'eye_aa_trail': 'trail',
           'taajitter': 'taa_jitter', 'jitter_mode': 'taa_jitter', 'taa_jitter_size': 'taa_jitter_scale',
           'jitter_scale': 'taa_jitter_scale', 'eyedebug': 'eye_debug', 'eye_mono': 'eye_debug', 'addressfinder': 'address_finder', 'addr_finder': 'address_finder', 'eyelod': 'eye_lod', 'eye_detail': 'eye_lod', 'webstart': 'web_start', 'web_origin': 'web_start', 'buildingreach': 'reach', 'building_reach': 'reach', 'monitorrate': 'monitor',
           'monitor_rate': 'monitor', 'eyeaa': 'aa', 'eye_aa': 'aa', 'eyehistory': 'history',
           'eye_history': 'history', 'webwidth': 'web_width', 'web': 'web_width',
           'webtravel': 'web_travel', 'web_shot': 'web_travel', 'webspeed': 'web_speed',
           'shot_speed': 'web_speed', 'wristhud': 'hud', 'wrist_hud': 'hud', 'hologram': 'hud', 'hudhand': 'hud_hand',
           'hud_side': 'hud_hand', 'hudscale': 'hud_scale', 'hud_size': 'hud_scale',
           'sharpness': 'sharpen', 'cas': 'sharpen', 'reticle': 'reticles', 'aim_reticles': 'reticles',
           'hudheight': 'hud_height', 'hud_offset': 'hud_height', 'hudtext': 'hud_text', 'hud_text_size': 'hud_text',
           'text_size': 'hud_text', 'hudtheme': 'hud_theme', 'theme': 'hud_theme', 'hud_colors': 'hud_theme',
           'hudtextcolor': 'hud_text_color', 'hud_text_colour': 'hud_text_color', 'text_color': 'hud_text_color',
           'webstyle': 'web_style', 'webcolor': 'web_color', 'web_colour': 'web_color', 'webcolour': 'web_color',
           **{f'web_colour_{style}': f'web_color_{style}' for style in WEB_STYLES},
           'musicvolume': 'music_volume', 'music_vol': 'music_volume', 'musicvisualizer': 'music_visualizer',
           'music_visualiser': 'music_visualizer', 'visualizer': 'music_visualizer', 'visualiser': 'music_visualizer',
           'musictrack': 'music_track', 'music_song': 'music_track', 'song': 'music_track'}
NOT_LIVE = {'renderscale': 'the render scale sizes the eye buffers when VR starts: relaunch with -RenderScale',
            'render_scale': 'the render scale sizes the eye buffers when VR starts: relaunch with -RenderScale',
            'reflections': "the eyes' reflections stay off in Spider-Man 2",
            'noeyereflections': "the eyes' reflections stay off in Spider-Man 2"}


# 0.0.74 test 10: settings a value that can't be read turns off (not left at its default).
OFF_WHEN_UNREAD = frozenset({'fly_look_up'})


def parse(text):
    """The settings in `text` as {name: value}, and a problem per line it could not take."""
    values, problems = {}, []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        name, sep, value = line.partition('=')
        if not sep:
            name, _, value = line.partition(' ')
        name = name.strip().lower().lstrip('-')
        name = ALIASES.get(name, name)
        if name in NOT_LIVE:
            problems.append(f'line {number}: {NOT_LIVE[name]}')
            continue
        if name in RETIRED_074 or name in RETIRED_073 or name in RETIRED_078:  # 0.0.74 test 10: a retired picture setting, skipped
            continue                                       # (migrate_074t10, migrate_074t10_72)
        if name not in SETTINGS:
            problems.append(f'line {number}: unknown setting "{name}" (live: {", ".join(SETTINGS)})')
            continue
        if name in CHOICES:
            word = value.strip().lower()
            if word not in CHOICES[name]:  # Update 18: "warm grey", "warm-grey" are warm_grey
                word = '_'.join(word.replace('-', ' ').split())
            if word not in CHOICES[name] and name in OFF_WHEN_UNREAD:  # 0.0.74 test 10: a bad value is off
                problems.append(f'line {number}: {name} must be ' + ' or '.join(CHOICE_NAMES[name]) + ' (turned off)')
                values[name] = 'off'
                continue
            if word not in CHOICES[name]:
                problems.append(f'line {number}: {name} must be ' + ' or '.join(CHOICE_NAMES[name]))
                continue
            # web_color = a number: the style chosen now's list, so it stays a number
            values[name] = int(word) if name == 'web_color' and word.isdigit() else \
                CHOICE_NAMES[name][CHOICES[name][word]]
            continue
        try:
            raw = value.strip()
            text_value = raw.rstrip('%').strip()
            if name == 'hud_scale' and raw.endswith('%'):
                number_value = round(float(text_value) / 100, 2)
                if number_value != number_value:
                    raise ValueError
            elif name in SCALE:
                number_value = round(float(text_value.lower().removesuffix('cm').removesuffix('ev').strip()), 2)
                if number_value != number_value:
                    raise ValueError
            elif name == 'hud_height':
                number_value = int(text_value.lower().removesuffix('cm').strip())
            else:
                number_value = int(text_value)
        except ValueError:
            problems.append(f'line {number}: {name} needs a ' + ('number' if name in SCALE else 'whole number'))
            continue
        low, high = SETTINGS[name][0]
        if not low <= number_value <= high:
            problems.append(f'line {number}: {name} must be {low}-{high}')
            continue
        values[name] = number_value
    one_hero(values, problems)
    return values, problems


def one_hero(values, problems=None):
    """Version 0.0.6: only one hero toggle (HERO_KEYS) on; with two or more on, the first is kept."""
    on = [k for k in HERO_KEYS if values.get(k) == 'on']
    for k in on[1:]:
        values[k] = 'off'
        if problems is not None:
            problems.append(f'{k}: only one hero at a time, {on[0]} kept on')
    return values


class LiveFile:
    """Watches one file; poll() gives the settings that changed since the last applied ones."""

    def __init__(self, path, current):
        self.path = pathlib.Path(path)
        self.current = dict(current)  # what the session runs with now
        self.stamp = self._stamp()   # a file already there at the start is read only once it is saved

    def _stamp(self):
        try:
            s = self.path.stat()
            return (s.st_mtime_ns, s.st_size)
        except OSError:
            return None

    def poll(self):
        """({name: value} to apply, [problems]); empty while the file is unchanged."""
        stamp = self._stamp()
        if stamp == self.stamp:
            return {}, []
        self.stamp = stamp
        if stamp is None:
            return {}, []
        try:
            text = self.path.read_text(encoding='utf-8-sig', errors='replace')
        except OSError as error:
            return {}, [f'{self.path.name}: {error}']
        values, problems = parse(text)
        return {k: v for k, v in values.items() if self.current.get(k) != v}, problems

    def applied(self, name, value):
        self.current[name] = value

    def adopt(self, updates):
        """Writes `updates` ({name: value}) into the file, as the wrist hologram set them, and takes
        them as applied, so poll() does not apply them again. Does nothing (returns False) while the
        file was saved since the last poll() (the player's save is read first) or on an I/O error;
        call again later. Never raises."""
        if not updates:
            return True
        if self._stamp() != self.stamp:
            return False
        try:
            text = self.path.read_text(encoding='utf-8-sig', errors='replace') if self.path.exists() else HEADER
            write_atomically(self.path, write_back(text, updates))
        except OSError:
            return False
        self.stamp = self._stamp()
        self.current.update(updates)
        return True


# Update 15: what the wrist hologram's pages set.
HEADER = '# Live settings (tools/live_settings.py). Save to apply; the wrist hologram writes its own here.\n'
# Version 0.0.73 test 3: HEADER gains the MIGRATED_073T3 marker below, so a live.txt made from now on starts
# migrated (a SHADOW MATCH OFF the player picks in it is never reset).
PERSISTED = ('web_width', 'web_speed', 'aa', 'history', 'reach', 'monitor', 'sharpen', 'reticles',
             'hud_height', 'hud_scale', 'hud_text', 'hud_theme', 'hud_text_color',
             'web_style', *(f'web_color_{style}' for style in WEB_STYLES),
             'music_volume', 'music_visualizer', 'music_track',
             'lens_flares',  # Version 0.0.62: the hologram's LENS FLARES (RESTART: kept for the next start)
             'mirror_view',  # 0.0.7 MIRROR PERSIST FIX: the hologram's MIRROR VIEW (RESTART), the same
             'vr_jitter',  # 79.2b (t2169): the hologram's EYE JITTER (live), kept and applied at the next start
             'game_wall_anims',  # 79.6: the hologram's GAME WALL ANIMS (live), kept and applied at the next start
             'webline_marker',  # 79.10: the hologram's WEB LINE MARKER (live), ON the default, kept in live.txt
             'webline_gesture',  # 0.0.81: the hologram's WEBLINES (live), ON the default, kept in live.txt
             'webline_mode',  # 0.0.82: the hologram's WEBLINE MODE (live), GRIP the default, kept in live.txt
             'slingshot',  # 0.0.83: the hologram's SLINGSHOT (live), ON the default, kept in live.txt
             'swing_kick',  # 0.0.83: the hologram's SWING KICK (live), OFF the default, kept in live.txt
             'hud_fix',  # 0.0.85: the hologram's HUD FIX (live), OFF the default, kept in live.txt
             'window_fix')  # 0.0.85: the hologram's WINDOW FIX (live), OFF the default, kept in live.txt
# Update 23: live.txt-only settings (no hologram control) also applied when a session starts, so they keep.
START_ONLY = ('web_start', 'trail')  # Update 34.2: trail kept from live.txt
# Update 37: every new live.txt setting applies at the start too (a file written before the launch
# counts), all but the one-shot mirror_recentre.
UPDATE37_KEYS = ('bloom_fx', 'lod_fade', 'lod_reach', 'impostors', 'eye_occlusion', 'history_cut', 'aa_quality',
                 'ring_face', 'ring_offset', 'ring_tilt', 'combat', 'tap_ms', 'gesture_ms', 'grabber_slot',
                 'sonic_slot', 'upshot_slot', 'ricochet_slot', 'yank_speed', 'upshot_speed', 'upshot_low',
                 'flick_speed', 'sonic_gap', 'sonic_reach', 'punch', 'punch_speed', 'aim_steer', 'aim_cone',
                 'lock_stick', 'looseness', 'web_physics', 'web_wiggle', 'web_bend', 'heal', 'heal_hold_ms',
                 'wall_crawl', 'hand_climb', 'climb_pull', 'climb_grip', 'mirror', 'mirror_distance',
                 'mirror_size', 'mirror_spot', 'mirror_anchor', 'mirror_style', 'taa_jitter_scale',
                 'far_shadows', 'eye_bloom', 'shared_lod', 'world_log', 'npc_log', 'spawn_log', 'mission_log',
                 'blood_splatter', 'holo_reuse',
                 # Update 37.2
                 'eye_temporal', 'wall_body', 'zip_strike', 'web_yank', 'yank_slot', 'npc_fade', 'color_fx',
                 'color_filter', 'color_strength', 'exposure', 'contrast', 'saturation', 'vibrance', 'warmth',
                 'tint', 'vignette', 'foveated', 'fovea_inner', 'fovea_debug',
                 # Update 38.5
                 'color_cartoon', 'color_outlines', 'color_bands', 'blood_visor', 'fly_vignette', 'prompt_handling', 'gesture_moves',
                 'fly_roll', 'fly_roll_speed', 'fly_auto_level')
START_ONLY = START_ONLY + UPDATE37_KEYS
# Update 38: the COMBAT settings, kept from live.txt at the start too; the hologram's presses last the
# session (live.txt keeps a value).
UPDATE38_KEYS = ('crawl_cap', 'zip_mode', 'aim_assist', 'ball_look', 'punch_mode', 'ring_anchor', 'holo_open',
                 'wall_tilt', 'web_rope', 'lunge', 'ball_fire',
                 # Update 38.1
                 'aim_axis', 'ring_layer', 'lunge_from', 'lunge_speed', 'lunge_aim', 'punch_angle', 'ball_lead',
                 'blood_look',
                 # Update 38.2
                 'melee_anim', 'gadget_keys', 'grab_web', 'mirror_look', 'gadget_feel',
                 # Update 38.3
                 'look_lock', 'strike_steer', 'far_windows', 'gadget_hint',
                 # Version 0.0.2
                 'aim_strength', 'ball_hit',
                 # Version 0.0.3
                 'rope_grab', 'rope_strength', 'wall_stick', 'auto_perf', 'perf_target', 'perf_floor', 'perf_status',
                 # Version 0.0.4
                 'iron_man', 'mirror_view',
                 # Version 0.0.5
                 'hero_height', 'hero_damage', 'punch_sense', 'sfx_volume', 'supersonic', 'supersonic_speed',
                 # Version 0.0.6
                 'daredevil', 'hulk', 'daredevil_punch',
                 # Version 0.0.62
                 'hit_indicator', 'hand_flips', 'lens_flares', 'punch_hits', 'foe_track', 'beacons_vision',
                 # Version 0.0.7
                 'batman', 'wolverine', 'superman', 'punisher', 'batarang_chain', 'easy_reload', 'holster_hands',
                 'baton_holsters', 'baton_look', 'batarang_style', 'gun_models',
                 # Version 0.0.7 CAPTAIN AMERICA
                 'captain_america', 'shield_arm', 'shield_damage', 'shield_chain', 'shield_block', 'shield_look',
                 # Version 0.0.72 (TEST)
                 'thor', 'thor_lightning', 'thor_storm', 'thor_chain', 'green_lantern', 'gl_flight', 'gl_fist', 'gl_beam', 'gl_bubble', 'gl_chain', 'gl_charge', 'spider_climb_only', 'uppercut', 'smoke_blind', 'dd_grapple', 'dd_parry', 'iron_hud', 'punisher_rage', 'reputation', 'survival', 'punisher_suit', 'natural_invincible', 'hulk_rage', 'rage_blood', 'rage_tint', 'fire_douse', 'shield_slam', 'punisher_hook', 'claw_climb', 'npc_shove', 'faction', 'hero_suit', 'test_unlocks', 'ultimates', 'perk_branch', 'own_suit', 'perch_takedown', 'takedown_light', 'punisher_van', 'thor_hammer', 'game_body', 'thor_hammer_model', 'thor_flight', 'suit_body', 'cap_sprint', 'cull_margin', 'shadow_match', 'calib_look', 'fly_pose', 'weapon_collision', 'light_hold', 'van_screen', 'palm_blast', 'hero_menu', 'rep_log', 'van_pedals', 'dd_baton_tip', 'iron_hands', 'dd_grapple_aim', 'wolverine_claws', 'light_checks', 'mp_solo_test', 'claw_level', 'mp_player2_body', 'coming_soon', 'hideouts', 'car_music', 'seated_driving', 'batmobile', 'batmobile_choice', 'cabin_clear', 'car_paint', 'seated_tools', 'dash_pointer', 'crime_gps', 'wheel_first', 'cave_quiet', 'finger_ray', 'dash_inside', 'cockpit_glow', 'punisher_quick_hook', 'grapple_yank', 'sure_grapple', 'belt_zones', 'entry_facing', 'hideout_hold', 'glide_tilt', 'throw_swing', 'mp_place', 'punisher_arsenal', 'scope_zoom', 'mag_eject')
# Version 0.0.6: the hero toggles; only one is on at a time (set_value turns the others off).
# Version 0.0.7: seven; CAPTAIN AMERICA eight.
# Version 0.0.72: THOR and GREEN LANTERN ten.
HERO_KEYS = ('iron_man', 'daredevil', 'hulk', 'batman', 'wolverine', 'superman', 'punisher', 'captain_america',
             'thor', 'green_lantern')
START_ONLY = START_ONLY + UPDATE38_KEYS
# 0.0.74 test 10 VAN NO FLIPS: an OFF in live.txt is kept from session to session (ON is the DLL's own default).
START_ONLY = START_ONLY + ('van_no_flips',)
START_ONLY = START_ONLY + ('sm1style',)  # 0.0.74 test 10 SM1STYLE: an OFF kept between sessions (RESTART)
START_ONLY = START_ONLY + ('vr_aa', 'vr_textures', 'vr_render', 'vr_ss')  # 0.0.76 VISUAL: a KEEP kept between sessions (RESTART)
START_ONLY = START_ONLY + ('car_collision',)  # 0.0.74 test 10 CAR COLLISION: an OFF kept between sessions
START_ONLY = START_ONLY + ('dd_quick_grapple',)  # 0.0.74 test 10 DD QUICK GRAPPLE: an OFF kept between sessions
START_ONLY = START_ONLY + ('suit_probe',)  # 0.0.76 SUIT PROBE: an ON kept between sessions (read-only)
START_ONLY = START_ONLY + ('swing_anchor_range', 'swing_assist', 'swing_assist_deg')  # 0.0.82 SWING ASSIST: kept between sessions
START_ONLY = START_ONLY + ('game_webs',)  # 0.0.76 GAME WEBS ONLY: an OFF kept between sessions
START_ONLY = START_ONLY + ('trigger_guard',)  # 0.0.76 TRIGGER GUARD: an OFF kept between sessions
START_ONLY = START_ONLY + ('fly_hold', 'fly_steer', 'fly_flips', 'fly_look_up')  # 0.0.74 test 10 FLY FEEL: kept between sessions
START_ONLY = START_ONLY + ('fly_classic',)  # HERO VR 0.0.76 FLIGHT: an ON kept between sessions
START_ONLY = START_ONLY + ('vr_texture_detail', 'vr_ao')  # 0.0.76 TEXTURE DETAIL: kept between sessions (RESTART)
# 0.0.76 SHADOW STABLE: live, and a line the launcher wrote before the start applies at the start too
START_ONLY = START_ONLY + ('vr_shadow_stable',)
START_ONLY = START_ONLY + ('hitch_hold',)  # 0.0.76 HITCH HOLD: an OFF kept between sessions
START_ONLY = START_ONLY + ('story_swap', 'story_throw')  # HERO VR 0.0.77 STORY INPUTS: kept between sessions
START_ONLY = START_ONLY + ('story_abilities', 'story_throw_aim', 'story_dodge', 'head_dodge', 'story_sprint')  # 0.0.77 STORY MOVES
START_ONLY = START_ONLY + ('prompt_window', 'boss_damage', 'prompt_cards')  # HERO VR 0.0.77 PROMPT WINDOW, BOSS DAMAGE, CARDS
START_ONLY = START_ONLY + ('x_button',)  # HERO VR 0.0.77 X IS THE GAME'S X: kept between sessions
START_ONLY = START_ONLY + ('screen_heal',)  # HERO VR 0.0.77 HEAL ANYWHERE: kept between sessions
START_ONLY = START_ONLY + ('cutscenes',)  # HERO VR 0.0.77 CUTSCENES: kept between sessions
# HERO VR 0.0.78 cut14: immersive cutscenes on by default, for everyone (the owner's ask). The DLL starts in it
# (cutscene077::defaultMode) and run_game_vr.py sends it at the start when live.txt has no cutscenes line, so a fresh
# live.txt plays immersive. An older build's live.txt is moved to immersive once (migrate_078_cutscenes, the
# MIGRATED_078_CUTSCENES marker); a cutscenes value chosen after the marker (the launcher's CUTSCENES setting, which
# writes the marker too, or VR) stays. Nothing writes cutscenes = flat unless the player picks it.
CUTSCENES_DEFAULT = 'immersive'


def cutscenes_start(kept):
    """(value to send or None, console line) for the session start: `kept` is persisted()'s; a fresh live.txt (no
    cutscenes line) gets CUTSCENES_DEFAULT sent; a line the live.txt has is kept as it is (it was already sent)."""
    if 'cutscenes' in kept:
        word = CHOICE_NAMES['cutscenes'][export_value('cutscenes', kept['cutscenes'])]
        return None, (f"HERO VR 0.0.78 CUTSCENES {word.upper()} (live.txt cutscenes = {kept['cutscenes']}: your "
                      f"setting is kept" + ('; delete that line or pick Immersive in the launcher for the new '
                                            'default, immersive' if word != CUTSCENES_DEFAULT else '') + ')')
    return CUTSCENES_DEFAULT, (f'HERO VR 0.0.78 CUTSCENES {CUTSCENES_DEFAULT.upper()} (the default: live.txt has no '
                               'cutscenes line)')
START_ONLY = START_ONLY + ('waypoints',)  # HERO VR 0.0.77 WAYPOINT
START_ONLY = START_ONLY + ('wrist_map', 'wrist_map_size', 'wrist_map_at', 'wrist_map_hud')  # HERO VR 0.0.77 WRIST MAP
START_ONLY = START_ONLY + ('wrist_map_source', 'wrist_map_holo', 'see_through_depth', 'diag_logs',
                           'cut_note', 'wall_view', 'ledge_jump', 'punch_web')  # HERO VR 0.0.77 CUT7: kept between sessions
START_ONLY = START_ONLY + ('throw_watch',)  # HERO VR 0.0.77 CUT8: kept between sessions
START_ONLY = START_ONLY + ('world_light', 'world_shadow', 'world_light_gain')  # HERO VR 0.0.78 WORLD LIGHT: kept
START_ONLY = START_ONLY + ('boss_y_card',)  # HERO VR 0.0.78 cut15: kept between sessions
START_ONLY = START_ONLY + ('boss_gate',)  # HERO VR 0.0.78 cut16: kept between sessions
START_ONLY = START_ONLY + ('ui_dump',)  # HERO VR 0.0.78 cut18: kept between sessions
START_ONLY = START_ONLY + ('prompt_layer',)  # HERO VR 0.0.78 cut21: kept between sessions
START_ONLY = START_ONLY + ('hud_source', 'hud_frame_size')  # HERO VR 0.0.85 HUD FIX: kept between sessions (hud_fix: PERSISTED)
START_ONLY = START_ONLY + ('window_reach',)  # HERO VR 0.0.85 WINDOW FIX: kept between sessions (window_fix: PERSISTED)
START_ONLY = START_ONLY + ('webline_hold_ms',)  # 0.0.82 WEBLINE MODES: WRISTS' hold, kept between sessions
# The mod's wrist_hud::Control numbers (include/spidy/wrist_hud.hpp) of the settings, and the
# SpidyHudSettings selector that reads each back.
CONTROL_KEYS = {0: 'hud_fix',  # 0.0.85: VR SETTINGS > GRAPHICS > HUD FIX (bit 0: Control::none never sets one), live, kept in live.txt
                1: 'window_fix',  # 0.0.85: VR SETTINGS > GRAPHICS > WINDOW FIX (bit 1: the previous-page press never sets one), live, kept in live.txt
                2: 'swing_kick',  # 0.0.83: VR SETTINGS > BODY AND VIEW > SWING KICK (bit 2: the page buttons never set one), live, kept in live.txt
                3: 'slingshot',  # 0.0.83: VR SETTINGS > BODY AND VIEW > SLINGSHOT (bit 3: the recalibrate press never sets one), live, kept in live.txt
                4: 'web_width', 5: 'web_speed', 6: 'aa', 7: 'history', 8: 'reach', 9: 'monitor',
                10: 'supersample', 11: 'sharpen', 12: 'reticles', 13: 'hud_height', 14: 'hud_scale',
                15: 'hud_text', 16: 'hud_theme', 17: 'hud_text_color', 18: 'web_style', 19: 'web_color',
                20: 'music_track', 27: 'music_volume', 28: 'music_visualizer',
                29: 'lens_flares',  # Version 0.0.62: the hologram's LENS FLARES (RESTART), kept in live.txt
                21: 'mirror_view',  # 0.0.7: MIRROR VIEW (RESTART), kept in live.txt (was lost at every restart)
                22: 'vr_jitter',  # 79.2b (t2169): VR SETTINGS > GRAPHICS > EYE JITTER, live, kept in live.txt
                23: 'game_wall_anims',  # 79.6: VR SETTINGS > BODY AND VIEW > GAME WALL ANIMS, live, kept in live.txt
                24: 'webline_marker',  # 79.10: VR SETTINGS > BODY AND VIEW > WEB LINE MARKER, live, kept in live.txt
                25: 'webline_gesture',  # 0.0.81: VR SETTINGS > BODY AND VIEW > WEBLINES, live, kept in live.txt
                26: 'webline_mode'}  # 0.0.82: VR SETTINGS > BODY AND VIEW > WEBLINE MODE, live, kept in live.txt
# Update 18: WEB COLOR sets the chosen style's shade; the launcher keeps every style's.
WEB_COLOR_KEYS = tuple(f'web_color_{style}' for style in WEB_STYLES)
SELECTOR = {'web_width': 0, 'web_speed': 0, 'aa': 1, 'history': 1, 'reach': 1, 'monitor': 1, 'supersample': 2,
            'sharpen': 4, 'reticles': 4, 'hud_height': 5, 'hud_scale': 5, 'hud_text': 5, 'hud_theme': 5,
            'hud_text_color': 5, 'web_style': 6, **{key: 6 for key in WEB_COLOR_KEYS},
            'music_volume': 7, 'music_visualizer': 7, 'music_track': 7, 'lens_flares': 10,
            'mirror_view': 10, 'vr_jitter': 10, 'game_wall_anims': 10, 'webline_marker': 10, 'webline_gesture': 10, 'webline_mode': 10, 'slingshot': 10, 'swing_kick': 10,
            'hud_fix': 10, 'window_fix': 10}
CHANGED_SELECTOR = 3
MARKER = 1 << 30
SUPERSAMPLES = (100, 200)
# Update 23: the marker every next-launch.txt written from now on carries, so the one-time reset below
# (migrate_next_launch) leaves a supersample chosen after it alone.
SUPERSAMPLE_MIGRATED = '# Update 23: supersample default is OFF (100); a higher value here was chosen after that'
NEXT_LAUNCH_HEADER = ('# Next launch (eye supersample): RESTART REQUIRED. Read when the game is\n'
                      '# started again without -Supersample; delete this file to go back to the default.\n'
                      + SUPERSAMPLE_MIGRATED + '\n')


def decode_hud_settings(selector, code):
    """SpidyHudSettings(selector)'s exit code as {name: value}; None if it is not one (no marker)."""
    if code is None or code < 0 or not code & MARKER:
        return None
    code &= MARKER - 1
    if selector == 0:
        return {'web_width': round((code & 1023) / 100, 2), 'web_speed': code >> 10 & 2047}
    if selector == 1:
        return {'aa': code & 1, 'history': code >> 1 & 127, 'reach': code >> 8 & 511, 'monitor': code >> 17 & 255}
    if selector == 2:
        return {'supersample': code & 1023}
    if selector == 10:  # Version 0.0.62: LENS FLARES (0 game, 1 off in vr); 0.0.7: MIRROR VIEW in bit 1
        return {'lens_flares': ('game', 'off_in_vr')[min(code & 1, 1)],
                'mirror_view': ('off', 'test')[code >> 1 & 1],
                'vr_jitter': ('off', 'low', 'med', 'full', 'e5d2746')[min(code >> 2 & 7, 4)],  # 79.4: EYE JITTER level (bits 2-4)
                'game_wall_anims': ('off', 'on')[code >> 5 & 1],  # 79.6: GAME WALL ANIMS (bit 5)
                'webline_marker': ('on', 'off')[code >> 6 & 1],  # 79.10: WEB LINE MARKER (bit 6, 0 on)
                'webline_gesture': ('on', 'off')[code >> 7 & 1],  # 0.0.81: WEBLINES (bit 7, 1 off)
                'webline_mode': ('grip', 'wrists', 'twohand')[min(code >> 8 & 3, 2)],  # 0.0.82: WEBLINE MODE (bits 8-9)
                'slingshot': ('on', 'off')[code >> 10 & 1],
                'swing_kick': ('off', 'on')[code >> 11 & 1],  # 0.0.83: SLINGSHOT (bit 10, 1 off), SWING KICK (bit 11, 1 on)
                'hud_fix': ('off', 'on')[code >> 12 & 1],  # 0.0.85: HUD FIX (bit 12, 1 on)
                'window_fix': ('off', 'on')[code >> 13 & 1]}  # 0.0.85: WINDOW FIX (bit 13, 1 on)
    if selector == CHANGED_SELECTOR:
        changed = {CONTROL_KEYS[bit]: True for bit in CONTROL_KEYS if code >> bit & 1}
        if changed.pop('web_color', None):
            changed.update({key: True for key in WEB_COLOR_KEYS})
        return changed
    if selector == 4:  # Update 21: sharpening 0-200 in bits 0-7, the reticles in bit 8 (Update 16: 0-6, 7)
        return {'sharpen': min(code & 255, 200), 'reticles': code >> 8 & 1}
    if selector == 5:  # Update 17: height cm 0-4, size % 5-12, text % 13-20, theme 21-23, text colour 24-25
        themes, colors = CHOICE_NAMES['hud_theme'], CHOICE_NAMES['hud_text_color']
        return {'hud_height': min(code & 31, 25),
                'hud_scale': round(min(max(code >> 5 & 255, 50), 200) / 100, 2),
                'hud_text': min(max(code >> 13 & 255, 75), 175),
                'hud_theme': themes[min(code >> 21 & 7, len(themes) - 1)],
                'hud_text_color': colors[code >> 24 & 3]}
    if selector == 6:  # Update 18: web style 0-2, each style's shade 3 bits from 3
        values = {'web_style': WEB_STYLES[min(code & 7, len(WEB_STYLES) - 1)]}
        for i, style in enumerate(WEB_STYLES):
            shades = WEB_SHADES[style]
            values[f'web_color_{style}'] = shades[min(code >> (3 + 3 * i) & 7, len(shades) - 1)]
        return values
    if selector == 7:  # Update 19: music volume 0-6, visualizer 7-9, the song + 1 10-25 (0 none)
        return {'music_volume': min(code & 127, 100),
                'music_visualizer': VISUALIZERS[min(code >> 7 & 7, len(VISUALIZERS) - 1)],
                'music_track': code >> 10 & 0xffff}
    if selector == SESSION_FPS_SELECTORS[0]:  # Update 24: AVG tenths 0-10 (0 none), seconds tracked 11-28
        return {'fps_avg': (code & 2047) / 10 or None, 'fps_seconds': code >> 11 & 0x3ffff}
    if selector == SESSION_FPS_SELECTORS[1]:  # Update 24: HIGH tenths 0-10, LOW 11-21 (0 none)
        return {'fps_high': (code & 2047) / 10 or None, 'fps_low': (code >> 11 & 2047) / 10 or None}
    return None


# Update 24: the session HIGH / LOW / AVG (the VR SETTINGS page's boxes, FpsSession): SpidyHudSettings(8, 9).
SESSION_FPS_SELECTORS = (8, 9)


def session_fps(avg_code, high_low_code):
    """{'high', 'low', 'average', 'tracked_seconds'} from SpidyHudSettings(8) and (9); None before a whole
    second was tracked or from an older mod (3970, no marker)."""
    first = decode_hud_settings(SESSION_FPS_SELECTORS[0], avg_code)
    second = decode_hud_settings(SESSION_FPS_SELECTORS[1], high_low_code)
    if not first or not second or not first['fps_avg']:
        return None
    return dict(high=second['fps_high'], low=second['fps_low'], average=first['fps_avg'],
                tracked_seconds=first['fps_seconds'])


def session_fps_line(stats):
    """The console's line at exit for session_fps()'s numbers (None: nothing tracked)."""
    if not stats:
        return ('Session FPS (new eye pairs a second): nothing tracked (the first 10 s after loading are left out, '
                'or the mod is older than Update 24).')
    show = lambda v: f'{v:.1f}' if v else '--'
    return (f"Session FPS (new eye pairs a second, whole seconds from 10 s after loading or the last RESET, "
            f"loads and pauses left out): HIGH {show(stats['high'])}, LOW {show(stats['low'])}, "
            f"AVG {show(stats['average'])} over {stats['tracked_seconds']} s.")


# Update 24: why distant things shimmer, said when the session starts (shimmer_notes).
STRONG_SHARPEN_NOTE = ('Headset sharpening is {}% (above 100 is the strong mode): it also sharpens the flicker of '
                       'far roofs, windows and shadow edges. For a calmer distance try "sharpen = 50" or "sharpen = 0" '
                       'in live.txt (or SHARPNESS on the hologram).')
EYE_DEBUG_NOTE = ('live.txt has "eye_debug = {}": the flicker test (both eyes shown the left eye\'s picture, flat) '
                  'starts the next time live.txt is saved; set it back to "eye_debug = off" when done.')


def shimmer_notes(kept, live_values):
    """Console lines for the session start: strong sharpening kept from last time (`kept`, persisted()) and
    an eye_debug test left in live.txt (`live_values`, its parsed settings, which wait for a save)."""
    lines = []
    sharpen = kept.get('sharpen')
    if isinstance(sharpen, (int, float)) and sharpen > 100:
        lines.append(STRONG_SHARPEN_NOTE.format(int(sharpen)))
    debug = live_values.get('eye_debug')
    if debug is not None and CHOICES['eye_debug'].get(str(debug), 0):
        lines.append(EYE_DEBUG_NOTE.format(debug))
    return lines


# 0.0.76 SUIT PROBE start-up line (test builds): one console line every session, on or off, and whether the user's
# sm2scan.json is found and where (the same places, in the same order, as src/suit_probe.cpp lookForScan; only looked
# at, never opened for writing). A TEST build (HERO-VR-TEST-BUILD.txt in the folder, written only by the test-build
# script) starts the probe ON when live.txt does not say; a release keeps the DLL's own default, OFF.
TEST_BUILD_MARKER = 'HERO-VR-TEST-BUILD.txt'


def sm2scan_places(root, profile=None):
    """Where the probe looks for sm2scan.json, first match wins (suit_probe.cpp lookForScan's order)."""
    places = [pathlib.PureWindowsPath(str(root)) / 'sm2scan.json',
              pathlib.PureWindowsPath(str(root)) / 'reports' / 'sm2scan.json'] if root else []
    if profile:
        p = pathlib.PureWindowsPath(str(profile))
        places += [p / 'Desktop' / 'sm2scan.json', p / 'OneDrive' / 'Desktop' / 'sm2scan.json',
                   p / 'Downloads' / 'sm2scan.json']
    return places


def find_sm2scan(root, profile=None, exists=None):
    """The first sm2scan.json the probe would read (2 bytes to 16 MB), or None. `exists(path)` -> size or None."""
    def size_of(place):
        try:
            return os.path.getsize(str(place))
        except OSError:
            return None
    exists = exists or size_of
    for place in sm2scan_places(root, profile):
        size = exists(place)
        if size is not None and 2 <= size <= (16 << 20):
            return place
    return None


def suit_probe_start(root, kept, test_build, profile=None, exists=None):
    """(the value to send at the start or None, the one start-up line). kept: live.txt's kept settings."""
    said = kept.get('suit_probe')
    # HERO VR 0.0.77 CUT5: off by default on TEST builds too (cut4's report: it cost 35-50 ms of the game's time a
    # second, peaks 25-56 ms); live.txt's suit_probe = on still turns it on.
    send = None
    on = (said if said is not None else 'off') in ('on', 1, '1')
    live = pathlib.PureWindowsPath(str(root)) / 'live.txt' if root else 'live.txt'
    found = find_sm2scan(root, profile, exists)
    scan = (f'sm2scan.json found: {found}' if found else
            'sm2scan.json NOT found (looked in: ' + '; '.join(str(p) for p in sm2scan_places(root, profile)) + ')')
    if on:
        why = 'live.txt says on'
        line = f'SUIT PROBE: on, read-only ({why}; set suit_probe = off in {live} to stop it) - {scan}'
    else:
        line = f'SUIT PROBE: off (set suit_probe = on in {live}; off by default, it costs frame time) - {scan}'
    return send, line


def start_notes(path):
    """shimmer_notes for the live.txt at `path` (none when it cannot be read)."""
    try:
        text = pathlib.Path(path).read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return []
    kept, _ = persisted(path)
    return shimmer_notes(kept, parse(text)[0])


def format_value(name, value):
    if name in SCALE:
        return f'{round(float(value), 2):g}'
    return str(value)


def write_back(text, updates):
    """`text` with every line that names a setting in `updates` (or an alias of it) set to the new value,
    its comment kept; a setting no line names is added at the end."""
    updates = dict(updates)
    for key in HERO_KEYS:  # Version 0.0.6: a hero turned on turns the others off in the file too
        if updates.get(key) == 'on':
            updates.update({k: 'off' for k in HERO_KEYS if k != key})
            break
    lines = text.splitlines()
    done = set()
    for i, line in enumerate(lines):
        body, hash_, comment = line.partition('#')
        if not body.strip():
            continue
        name, sep, _ = body.partition('=')
        if not sep:
            name = body.strip().partition(' ')[0]
        key = name.strip().lower().lstrip('-')
        key = ALIASES.get(key, key)
        if key in updates:
            lines[i] = f'{key} = {format_value(key, updates[key])}' + (f'  #{comment}' if hash_ else '')
            done.add(key)
    for key, value in updates.items():
        if key not in done:
            lines.append(f'{key} = {format_value(key, value)}')
    return '\n'.join(lines) + '\n'


# 0.0.7 MIRROR PERSIST FIX: the settings only read when VR starts (the MIRROR VIEW TEST's view is made with
# the eyes), so live.txt's value is sent before SpidyXrStart rather than with the other kept ones after it.
VR_START_KEYS = ('mirror_view', 'game_webs')  # 0.0.76 GAME WEBS ONLY: decides whether the game's web lines are hooked


def vr_start_settings(path):
    """{name: value} of VR_START_KEYS the live.txt at `path` keeps (none when it cannot be read)."""
    kept, _ = persisted(path)
    return {k: kept[k] for k in VR_START_KEYS if k in kept}


def write_atomically(path, text):
    """Replaces `path` with `text` in one step (a reader sees the old file or the new one, whole)."""
    path = pathlib.Path(path)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(text, encoding='utf-8')
    temporary.replace(path)


def persisted(path):
    """The PERSISTED settings in the live.txt at `path` (applied at the session's start), and problems."""
    try:
        text = pathlib.Path(path).read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return {}, []
    values, _ = parse(text)
    kept = {k: v for k, v in values.items() if k in PERSISTED or k in START_ONLY}
    # Update 18: "web_color = gold" (or a number, of web_style's list) is kept as its style's shade.
    if 'web_color' in values:
        word = values['web_color']
        style = SHADE_STYLE.get(word) if isinstance(word, str) else kept.get('web_style', DEFAULT_WEB_STYLE)
        if isinstance(word, int):
            word = WEB_SHADES[style][word] if word < len(WEB_SHADES[style]) else None
        if word is not None:
            kept[f'web_color_{style}'] = word
    return kept, []


# Update 20: the marker migrate_web_style leaves, so it changes a live.txt once only.
WEB_STYLE_MIGRATED = '# Update 20: web_style default is now messy (migrated once; set web_style = 90s to go back)'


def migrate_web_style(path):
    """Update 20, once: a live.txt at `path` whose web_style is 90s (the default until Update 20, which the
    hologram wrote back) is set to messy, the new default. Every live.txt (made now if there is none) gets the
    marker, so a 90s chosen later stays. The line to show, or None (nothing changed, already done, or the
    file could not be read or written). Never raises."""
    path = pathlib.Path(path)
    try:
        text = path.read_text(encoding='utf-8-sig', errors='replace') if path.exists() else ''
    except OSError:
        return None
    if WEB_STYLE_MIGRATED in text:
        return None
    values, _ = parse(text)
    old = values.get('web_style') == '90s'
    if old:
        text = write_back(text, {'web_style': DEFAULT_WEB_STYLE})
    elif text and not text.endswith('\n'):
        text += '\n'
    try:
        write_atomically(path, text + WEB_STYLE_MIGRATED + '\n')
    except OSError:
        return None
    if not old:
        return None
    return (f'live.txt: web_style 90s changed once to {DEFAULT_WEB_STYLE}, the new default (Update 20); '
            'set "web_style = 90s" to go back, it stays from now on.')


MIGRATED_072 = '# Version 0.0.72: the model looks (GUN MODELS, SHIELD LOOK, BATON LOOK, BATARANG STYLE) set once (migrated).'
# The 0.0.7-0.0.71 start values migrate_072 replaces (a live.txt that chose another keeps it).
OLD_LOOKS_072 = {'gun_models': 'built-in', 'shield_look': 'built-in', 'baton_look': 'classic', 'batarang_style': 'default'}


def migrate_072(path):
    """Version 0.0.72, once: an existing live.txt whose model looks are the old built-in start values
    gets MODEL_LOOKS_072, and the MIGRATED_072 marker (a value chosen after it stays). The line to
    show, or None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_072 in text:
        return None
    try:
        values, _ = parse(text)
    except Exception:
        return None
    changed = {k: v for k, v in MODEL_LOOKS_072.items()
               if k in values and str(values[k]).strip().lower() == OLD_LOOKS_072[k]}
    if changed:
        text = write_back(text, changed)
    if text and not text.endswith('\n'):
        text += '\n'
    try:
        write_atomically(path, text + MIGRATED_072 + '\n')
    except OSError:
        return None
    if not changed:
        return None
    return ('live.txt: set once to the 0.0.72 model looks: ' +
            ', '.join(f'{k} = {v}' for k, v in changed.items()) + ' (change them again and they stay).')


def migrate_372(path):
    """Update 37.2, once: an existing live.txt at `path` gets MIGRATE_372's values (EYE AA, FAR SHADOWS
    EYES+CACHE and sharpen 140 among them: run371's live.txt kept sharpen 100 and started them off), and
    the MIGRATED_372 marker, so a value chosen after it stays. No live.txt: nothing to do (the defaults
    apply). The line to show, or None (nothing changed, already done, or the file could not be read or
    written). Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_372 in text:
        return None
    values, _ = parse(text)
    changed = {k: v for k, v in MIGRATE_372.items() if k in values and values[k] != v}
    if changed:
        text = write_back(text, changed)
    if text and not text.endswith('\n'):
        text += '\n'
    try:
        write_atomically(path, text + MIGRATED_372 + '\n')
    except OSError:
        return None
    if not changed:
        return None
    return ('live.txt: set once to the Update 37.2 start values: ' +
            ', '.join(f'{k} = {v}' for k, v in changed.items()) + ' (change them again and they stay).')


# Update 38.2: the COMBAT settings whose values moved (the 38.2 fix put first): a NUMBER a 38.1 live.txt
# holds is written back once as the word it meant then (words keep their meaning: CHOICES).
RENUMBERED_382 = {'aim_assist': ('spidyvr', 'cone_20', 'cone_20', 'off'), 'punch_mode': ('both', 'gesture', 'contact'),
                  'ring_anchor': ('hand', 'world'), 'ring_layer': ('newest', 'image'),
                  'blood_look': ('big', '37_small')}
MIGRATED_382 = '# Update 38.2: COMBAT numbers from 38.1 written as their words (migrated once)'



def migrate_382(path):
    """Update 38.2, once: in an existing live.txt, a RENUMBERED_382 setting given as a number is set to the
    word that number meant in 38.1 (so "ring_layer = 1", IMAGE then, stays IMAGE, not NEWEST). The line to
    show, or None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_382 in text:
        return None
    changed = {}
    for line in text.splitlines():
        name, sep, value = line.split('#', 1)[0].partition('=')
        name, value = name.strip().lower(), value.strip()
        if sep and name in RENUMBERED_382 and value.isdigit():
            words = RENUMBERED_382[name]
            changed[name] = words[int(value)] if int(value) < len(words) else words[0]
    if changed:
        text = write_back(text, changed)
    if text and not text.endswith('\n'):
        text += '\n'
    try:
        write_atomically(path, text + MIGRATED_382 + '\n')
    except OSError:
        return None
    if not changed:
        return None
    return ('live.txt: Update 38.2 renumbered COMBAT settings, kept as you set them: ' +
            ', '.join(f'{k} = {v}' for k, v in changed.items()) + '.')


# Update 38.3, once: the run382 complaints' settings set to their 38.3 fix in an existing live.txt (the
# double ball, web grab / yank not working); a value chosen after this line stays. A 38.2 number keeps its
# meaning where the order moved (ball_look 0 was GLOB, grab_web 1 was OFF).
MIGRATE_383 = {'ball_look': 'game_only', 'grab_web': 'assist', 'web_yank': 1}
MIGRATED_383 = ('# Update 38.3: BALL LOOK GAME ONLY, GRAB WEB ASSIST and WEB YANK ON set once (migrated; '
                'a value chosen after this line stays)')


def migrate_383(path):
    """Update 38.3, once: MIGRATE_383 written into an existing live.txt. The line to show, or None.
    Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_383 in text:
        return None
    changed = {}
    for line in text.splitlines():
        name, sep, value = line.split('#', 1)[0].partition('=')
        name, value = name.strip().lower(), value.strip().lower()
        if sep and name in MIGRATE_383 and value != str(MIGRATE_383[name]):
            changed[name] = MIGRATE_383[name]
    if changed:
        text = write_back(text, changed)
    if text and not text.endswith('\n'):
        text += '\n'
    try:
        write_atomically(path, text + MIGRATED_383 + '\n')
    except OSError:
        return None
    if not changed:
        return None
    return ('live.txt: set once to the Update 38.3 fixes: ' +
            ', '.join(f'{k} = {v}' for k, v in changed.items()) + ' (change them again and they stay).')


# Update 38.5, once: BALL LOOK GAME ONLY (38.3's default, the ball where the game puts it: the user saw it
# leave the top corners of the view) moved to WRIST, the game's own ball from the pulled hand's wrist.
# And YANK SLOT 5 (RB HOLD, the old default: run384's yank gesture fired 0 times on it) moved to 7 (Y HOLD,
# the game's published hold Triangle). RB HOLD stays available as plan B (yank_slot = 5 after this line).
MIGRATE_385 = {'ball_look': ('game_only', 'game', '2'), 'yank_slot': ('5',)}
MIGRATE_385_TO = {'ball_look': 'wrist', 'yank_slot': '7'}
MIGRATED_385 = ('# Update 38.5: BALL LOOK GAME ONLY moved to WRIST and YANK SLOT RB HOLD moved to Y HOLD once '
                '(migrated; a value chosen after this line stays)')


def migrate_385(path):
    """Update 38.5, once: a live.txt's BALL LOOK GAME ONLY becomes WRIST (GLOB stays GLOB) and YANK SLOT 5
    (RB HOLD) becomes 7 (Y HOLD). The line to
    show, or None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_385 in text:
        return None
    changed = {}
    for line in text.splitlines():
        name, sep, value = line.split('#', 1)[0].partition('=')
        name, value = name.strip().lower(), value.strip().lower()
        if sep and name in MIGRATE_385 and value in MIGRATE_385[name]:
            changed[name] = MIGRATE_385_TO[name]
    if changed:
        text = write_back(text, changed)
    if text and not text.endswith('\n'):
        text += '\n'
    try:
        write_atomically(path, text + MIGRATED_385 + '\n')
    except OSError:
        return None
    if not changed:
        return None
    return ('live.txt: set once to the Update 38.5 fix: ' +
            ', '.join(f'{k} = {v}' for k, v in changed.items()) + ' (change it again and it stays).')


# Version 0.0.2, once: BALL LOOK becomes OURS (one mod web ball per press from the pulled wrist, no game
# ball: run001 saw the game's ball fire several at a press) whatever it was; WRIST, GLOB and GAME ONLY stay
# available (ball_look = wrist after this line). The numbers' meaning moved (0 is OURS now).
MIGRATE_386_TO = {'ball_look': 'ours'}
MIGRATED_386 = ('# Version 0.0.2: BALL LOOK moved to OURS once (migrated; a value chosen after this line stays)')


def migrate_386(path):
    """Version 0.0.2, once: a live.txt's BALL LOOK (any value) becomes OURS. The line to show, or None.
    Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_386 in text:
        return None
    changed = {}
    for line in text.splitlines():
        name, sep, value = line.split('#', 1)[0].partition('=')
        name, value = name.strip().lower(), value.strip().lower()
        if sep and name in MIGRATE_386_TO and value != MIGRATE_386_TO[name]:
            changed[name] = MIGRATE_386_TO[name]
    try:
        if changed:
            text = write_back(text, changed)
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_386 + '\n')
    except (OSError, ValueError):
        return None
    if not changed:
        return None
    return ('live.txt: set once to the Version 0.0.2 fix: ' +
            ', '.join(f'{k} = {v}' for k, v in changed.items()) + ' (change it again and it stays).')


# Version 0.0.73 test 3, once: a fix the player asked for ships ON, even over a live.txt an earlier build
# wrote. A key at its OLD default (written before this marker: a test 2 live.txt can hold shadow_match = off
# saved as the old default, never picked) moves to the new default; any other value keeps what it meant then.
# A number is read with the OLD build's order (test 2's shadow_match 0 was OFF, 1 ON), so hand-typed numbers
# keep their meaning; after the marker, numbers follow the new order. Every key a fix makes default is listed
# here: {key: (old choice names in their old order, old default word, new default word)}.
MIGRATE_073T3 = {'shadow_match': (('off', 'on'), 'off', 'on'),
                 'punisher_van': (('off', 'on'), 'off', 'on')}  # 0.0.73 test 3: PUNISHER VAN ON first now
MIGRATE_073T3_ALIASES = {'shadow_match': {'experimental': 'on'}}
MIGRATED_073T3 = ('# Version 0.0.73 test 3: settings at an older build\'s default moved to the new default once '
                  '(SHADOW MATCH ON, PUNISHER VAN ON; migrated; a value chosen after this line stays, numbers follow the new order)')


def migrate_old_defaults(text, moves, aliases=None):
    """`moves` ({key: (old names in old order, old default, new default)}) applied to live.txt `text`
    written before the marker: {key: word} to write back. A value at the old default (word or old number)
    becomes the new default; another value is written as the word it meant then (an old number turned into
    its old word); an unknown value is left alone. Pure, never raises."""
    aliases = aliases or {}
    changed = {}
    for line in text.splitlines():
        name, sep, value = line.split('#', 1)[0].partition('=')
        name, value = name.strip().lower().lstrip('-'), value.strip().lower()
        name = ALIASES.get(name, name)
        if not sep or name not in moves:
            continue
        old_names, old_default, new_default = moves[name]
        word = aliases.get(name, {}).get(value, value)
        if word.isdigit():
            word = old_names[int(word)] if int(word) < len(old_names) else None
        if word is None or word not in old_names:
            continue
        target = new_default if word == old_default else word
        if target != value:
            changed[name] = target
    return changed


def migrate_073t3(path):
    """Version 0.0.73 test 3, once: MIGRATE_073T3 applied to an existing live.txt (migrate_old_defaults),
    then the MIGRATED_073T3 marker. No live.txt: nothing (the new defaults apply, HEADER carries the
    marker). The line to show, or None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_073T3 in text:
        return None
    try:
        changed = migrate_old_defaults(text, MIGRATE_073T3, MIGRATE_073T3_ALIASES)
        if changed:
            text = write_back(text, changed)
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_073T3 + '\n')
    except (OSError, ValueError):
        return None
    if not changed:
        return None
    return ('live.txt: set once to the 0.0.73 test 3 defaults: ' +
            ', '.join(f'{k} = {v}' for k, v in changed.items()) + ' (change it again and it stays).')


HEADER += MIGRATED_073T3 + '\n'


# HERO VR 0.0.78 cut14: the one-time cutscenes move (see CUTSCENES_DEFAULT). The launcher (LiveFile.cs
# MigratedCutscenes078) writes the same line, word for word.
MIGRATED_078_CUTSCENES = ('# HERO VR 0.0.78: cutscenes set once to immersive, the new default (migrated; a cutscenes '
                          'value chosen after this line stays)')


def migrate_078_cutscenes(path):
    """HERO VR 0.0.78 cut14, once: an existing live.txt without the MIGRATED_078_CUTSCENES marker whose cutscenes
    line is flat or 3d (an older build's, not a choice made in the 0.0.78 launcher, which writes the marker) is set
    to immersive; the marker is added either way, so a value chosen later stays. No live.txt: nothing (the default,
    immersive, applies; HEADER carries the marker). The line to show, or None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_078_CUTSCENES in text:
        return None
    try:
        old = parse(text)[0].get('cutscenes')
        changed = old is not None and old != CUTSCENES_DEFAULT
        if changed:
            text = write_back(text, {'cutscenes': CUTSCENES_DEFAULT})
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_078_CUTSCENES + '\n')
    except (OSError, ValueError):
        return None
    if not changed:
        return None
    return (f'live.txt: cutscenes {old} set once to {CUTSCENES_DEFAULT}, the 0.0.78 default; pick Flat or 3D in '
            "the launcher's CUTSCENES setting and it stays.")


HEADER += MIGRATED_078_CUTSCENES + '\n'


# 79.4 (t2188): EYE JITTER became a level (off / low / med / full) with MED the default. The 79.2b hologram toggle kept
# its on / off in live.txt (the test default, off, was written back at the first press), so a live.txt from 79.2b / 79.3
# holds a vr_jitter the player never chose as a level: it is set to med once; a value chosen after the marker stays.
JITTER_DEFAULT_794 = 'med'
MIGRATED_794_JITTER = ('# 79.4: vr_jitter is a level now (off, low, med, full), med the default; an older build\'s on / off '
                       'was set to med once (migrated; a value chosen after this line stays)')


def migrate_794_jitter(path):
    """79.4, once: an existing live.txt without the MIGRATED_794_JITTER marker whose vr_jitter line is there (on or off
    of 79.2b / 79.3) is set to med; the marker is added either way. No live.txt: nothing (med applies; HEADER carries
    the marker). The line to show, or None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_794_JITTER in text:
        return None
    try:
        old = parse(text)[0].get('vr_jitter')
        changed = old is not None and old != JITTER_DEFAULT_794
        if changed:
            text = write_back(text, {'vr_jitter': JITTER_DEFAULT_794})
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_794_JITTER + '\n')
    except (OSError, ValueError):
        return None
    if not changed:
        return None
    return (f'live.txt: vr_jitter {old} set once to {JITTER_DEFAULT_794}, the 79.4 default (off, low, med, full: change it '
            'in the hologram, VR SETTINGS > GRAPHICS > EYE JITTER, or here, and it stays).')


HEADER += MIGRATED_794_JITTER + '\n'


# 79.8 CLASSIC PICTURE: the public v0.0.78 picture is vr_aa = ours (HEROVR's own per-eye TAA, its own jitter) with EYE
# JITTER on. 79.0-79.7's Original mode wrote vr_aa = game (the game's TAA, SM1STYLE) and the 79.2b-79.3 tests left
# vr_jitter off (which, with ours, holds the lens still, so the own TAA gets no jitter). Both are set back once; a value
# chosen after the marker stays. Other values (keep, smaa; low / med / full, which are the same under ours) are kept.
VR_AA_DEFAULT_798 = 'ours'
MIGRATED_798_RENDER = ('# 79.8: the picture is the v0.0.78 one (vr_aa = ours, EYE JITTER on); an older test build\'s vr_aa = game '
                       'and vr_jitter off were set back once (migrated; a value chosen after this line stays)')


def migrate_798_render(path):
    """79.8, once: an existing live.txt without the MIGRATED_798_RENDER marker whose vr_aa is game (or the older legacy)
    gets vr_aa = ours, and whose vr_jitter is off gets med (on, in the v0.0.78 path); the marker is added either way.
    No live.txt: nothing (ours / med are the defaults; HEADER carries the marker). The line to show, or None."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_798_RENDER in text:
        return None
    try:
        values = parse(text)[0]
        updates, said = {}, []
        if str(values.get('vr_aa', '')).strip().lower() in ('game', 'legacy'):
            updates['vr_aa'] = VR_AA_DEFAULT_798
            said.append(f"vr_aa {values.get('vr_aa')} set once to {VR_AA_DEFAULT_798}")
        if str(values.get('vr_jitter', '')).strip().lower() == 'off':
            updates['vr_jitter'] = JITTER_DEFAULT_794
            said.append(f'vr_jitter off set once to {JITTER_DEFAULT_794}')
        if updates:
            text = write_back(text, updates)
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_798_RENDER + '\n')
    except (OSError, ValueError):
        return None
    if not said:
        return None
    return 'live.txt: ' + ', '.join(said) + ', the v0.0.78 picture (change them in live.txt or the hologram and they stay).'


HEADER += MIGRATED_798_RENDER + '\n'


# 0.0.82 (owner: "keep weblines off by default"): WEBLINES is OFF by default. The hologram wrote every BODY AND VIEW
# toggle back at once (decode_hud_settings selector 10), so a 0.0.79-0.0.81 live.txt can hold webline_gesture = on that
# the player never chose: it is set to off once. WRISTS is retired: webline_mode = wrists becomes grip. A value chosen
# after the marker stays (turn WEBLINES on in the hologram and it is kept).
WEBLINE_DEFAULT_082 = 'off'
MIGRATED_082_WEBLINES = ('# 0.0.82: WEBLINES are off by default (VR SETTINGS > BODY AND VIEW > WEBLINES turns them on, GRIP or '
                         'TWO HAND); an older webline_gesture = on was set to off once (migrated; a value chosen after this line stays)')


def migrate_082_weblines(path):
    """0.0.82, once: an existing live.txt without the MIGRATED_082_WEBLINES marker whose webline_gesture is on gets off,
    and whose webline_mode is wrists gets grip; the marker is added either way. No live.txt: nothing (off is the
    default; HEADER carries the marker). The line to show, or None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_082_WEBLINES in text:
        return None
    try:
        values = parse(text)[0]
        updates, said = {}, []
        if str(values.get('webline_gesture', '')).strip().lower() in ('on', '0'):
            updates['webline_gesture'] = WEBLINE_DEFAULT_082
            said.append(f"webline_gesture {values.get('webline_gesture')} set once to {WEBLINE_DEFAULT_082}")
        if str(values.get('webline_mode', '')).strip().lower() in ('wrists', '1'):
            updates['webline_mode'] = 'grip'
            said.append(f"webline_mode {values.get('webline_mode')} set once to grip (WRISTS is retired)")
        if updates:
            text = write_back(text, updates)
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_082_WEBLINES + '\n')
    except (OSError, ValueError):
        return None
    if not said:
        return None
    return ('live.txt: ' + ', '.join(said) + ', the 0.0.82 defaults (turn WEBLINES on in the hologram, VR SETTINGS > '
            'BODY AND VIEW, and it stays).')


HEADER += MIGRATED_082_WEBLINES + '\n'


# 0.0.73 lights (the owner after test 4: "street lights still flicker and headlights still ghosting"; his
# video: the bulbs and light pools are steady, the lens-flare streaks and bloom halos round street and
# traffic lights strobe, worse panning; car lights leave ghost trails). Test 4 started EYE BLOOM COPY
# (the game's bloom / lens pass forced into both eyes, which the game itself gives only the active view)
# and the game's own Lens Flares On (game log). Both move to SpidyVR's (no eye bloom; flares off) once
# over a live.txt that holds the old default; a value chosen after the marker stays.
MIGRATE_073T5 = {'eye_bloom': (1, 0), 'lens_flares': ('game', 'off_in_vr')}
MIGRATED_073T5 = ('# Version 0.0.73 lights: EYE BLOOM COPY -> OFF and LENS FLARES GAME -> OFF IN VR once '
                  '(migrated; a value chosen after this line stays)')


def migrate_073t5(path):
    """0.0.73 lights, once: MIGRATE_073T5 over an existing live.txt (a value at the old default only),
    then the MIGRATED_073T5 marker. No live.txt: nothing (HEADER carries the marker). The line to show,
    or None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_073T5 in text:
        return None
    try:
        values, _ = parse(text)
        changed = {}
        for name, (old, new) in MIGRATE_073T5.items():
            if name in values and str(values[name]).strip().lower() in (str(old), str(old) + '.0'):
                changed[name] = new
        if changed:
            text = write_back(text, changed)
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_073T5 + '\n')
    except (OSError, ValueError):
        return None
    if not changed:
        return None
    return ('live.txt: set once to the 0.0.73 lights fix (steady light halos, no flare strobing): ' +
            ', '.join(f'{k} = {v}' for k, v in changed.items()) + ' (change it again and it stays).')


HEADER += MIGRATED_073T5 + '\n'


# 0.0.74 test 10: the picture is version 0.0.73's again (the owner: "our build looked best in the last public
# build so go back to that one"). Every image / AA setting the 0.0.74 tests 2-9 added is retired: a live.txt line
# naming one is skipped without a warning (parse) and taken out once (migrate_074t10). The 0.0.74 test 2
# migration wrote SpidyVR's values over the 0.0.73 picture settings below, so in a live.txt that carries its marker
# those lines are taken out once too and the 0.0.73 defaults apply again (UPDATE37_DEFAULTS / UPDATE38_DEFAULTS,
# exactly as a fresh 0.0.73 install). A live.txt that never ran a 0.0.74 test keeps every line.
RETIRED_074 = ('spidyvr_picture', 'flare_block', 'taa_diagnostics', 'taa_hold', 'heap_guard', 'jitter_guard',
               'spidyvr_stock', 'stereo_taa', 'taa_gate_log', 'eye_taa_requeue', 'main_view_small', 'aa_mode',
               'impostor_eye', 'clean_jitter', 'jitter_proof', 'jitter_proof_big', 'engine_taa_stock',
               'view_jitter_fix')
# HERO VR 0.0.78 cut10: the retired 0.0.74 eye-TAA switch is named stereo_taa (a neutral name); an old live.txt
# line under its earlier name is read as stereo_taa, so it is still skipped and taken out once as before.
ALIASES['mil' + 'es_taa'] = 'stereo_taa'
OLD_MARKER_074T2 = '# Version 0.0.74 test 2: SPIDYVR PICTURE'
RESET_074T10 = ('image', 'image_style', 'aa', 'sharpen', 'sharpen_match', 'taa_jitter', 'taa_jitter_scale',
                'lens_flares')
MIGRATED_074T10 = ('# Version 0.0.74 test 10: the picture back to 0.0.73\'s once (the 0.0.74 test image settings '
                   'taken out; a value chosen after this line stays)')


def line_name(line):
    """The setting a live.txt line names (ALIASES applied), or None for a comment or blank line."""
    line = line.split('#', 1)[0].strip()
    if not line:
        return None
    name, sep, _ = line.partition('=')
    if not sep:
        name, _, _ = line.partition(' ')
    name = name.strip().lower().lstrip('-')
    return ALIASES.get(name, name)


def migrate_074t10(path):
    """0.0.74 test 10, once: out of an existing live.txt go every RETIRED_074 line, the 0.0.74 test 2 marker and,
    when that marker was there, the RESET_074T10 lines (their 0.0.73 defaults apply); then the MIGRATED_074T10
    marker. No live.txt: nothing (HEADER carries the marker). The line to show, or None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_074T10 in text:
        return None
    try:
        tested = OLD_MARKER_074T2 in text
        kept, gone = [], []
        for line in text.splitlines():
            name = line_name(line)
            if line.startswith(OLD_MARKER_074T2):
                continue
            if name in RETIRED_074 or (tested and name in RESET_074T10):
                gone.append(name)
                continue
            kept.append(line)
        text = '\n'.join(kept)
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_074T10 + '\n')
    except (OSError, ValueError):
        return None
    if not gone and not tested:
        return None
    return ('live.txt: the picture is 0.0.73\'s again (0.0.74 test 10, once): ' +
            (', '.join(dict.fromkeys(gone)) if gone else 'nothing to take out') +
            ' taken out; the 0.0.73 defaults apply.')


HEADER += MIGRATED_074T10 + '\n'


# 0.0.74 test 10 SEAT: AUTO SIT is SEATED DRIVING's default and first (was SIT BUTTON 0, AUTO SIT 1). Once, a
# live.txt at the old default moves to AUTO SIT; an old AUTO SIT number keeps its meaning (written as its word).
MIGRATE_074T10_SEAT = {'seated_driving': (('sit_button', 'auto_sit', 'off'), 'sit_button', 'auto_sit')}
MIGRATED_074T10_SEAT = ('# Version 0.0.74 test 10: SEATED DRIVING moved to AUTO SIT once (migrated; a value chosen '
                        'after this line stays, numbers follow the new order)')


def migrate_074t10_seat(path):
    """0.0.74 test 10, once: MIGRATE_074T10_SEAT applied to an existing live.txt (migrate_old_defaults), then the
    MIGRATED_074T10_SEAT marker. No live.txt: nothing (HEADER carries the marker). The line to show, or None.
    Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_074T10_SEAT in text:
        return None
    try:
        changed = migrate_old_defaults(text, MIGRATE_074T10_SEAT)
        if changed:
            text = write_back(text, changed)
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_074T10_SEAT + '\n')
    except (OSError, ValueError):
        return None
    if not changed:
        return None
    return ('live.txt: set once to the 0.0.74 test 10 defaults: ' +
            ', '.join(f'{k} = {v}' for k, v in changed.items()) + ' (change it again and it stays).')


HEADER += MIGRATED_074T10_SEAT + '\n'


# 0.0.74 test 10 PICTURE 72 (the owner: "Don't you mean going to 72 since returning it off on 73 made it work for
# him", "Keep whatever fixed the flickering lights"): the picture is version 0.0.72's - FXAA (aa 1), sharpen 140,
# the launcher's texture mip bias 0.5, the bilinear eye history - with only 0.0.73's light-flicker fixes kept (EYE
# BLOOM OFF, LENS FLARES OFF IN VR, LIGHT HOLD, SHADOW MATCH, CULL MARGIN, LIGHT CHECKS). The 0.0.73 picture
# switches 0.0.72 never had are gone: a live.txt line naming one is skipped without a warning (parse) and taken
# out once (migrate_074t10_72). 0.0.73's IMAGE SPIDYVR wrote aa 0 / sharpen 0 (migrate_073t4 and its defaults, the
# hologram kept them): in a live.txt that carries that build's marker they go back to 0.0.72's aa 1 / sharpen 140
# once. Any other value (one the player set) stays.
# HERO VR 0.0.78 cut14: the PBR change is reverted - an old live.txt's model_pbr / model_textures_hq lines (cut11-13)
# are skipped silently (no 'unknown setting').
RETIRED_078 = ('model_pbr', 'model_textures_hq')
RETIRED_073 = ('image', 'image_style', 'sharpen_match', 'streamer_mode', 'streamer_smooth', 'streamer_eye',
               'window_pop', 'sl_watch', 'glow_check')
OLD_MARKER_073T4 = "# Version 0.0.73 IMAGE: test 2/3 AA values"
RESTORE_072 = {'aa': (0, 1), 'sharpen': (0, 140)}
MIGRATED_074T10_72 = ('# Version 0.0.74 test 10: the picture back to 0.0.72\'s once (0.0.73 IMAGE / GAME TAA / SHARPEN '
                      'MATCH / STREAMER / WINDOW POP / SL WATCH / GLOW CHECK lines taken out, aa 0 / sharpen 0 back to '
                      '1 / 140; a value chosen after this line stays)')


def migrate_074t10_72(path):
    """0.0.74 test 10 PICTURE 72, once: out of an existing live.txt go every RETIRED_073 line; when 0.0.73's IMAGE
    migration ran on it (OLD_MARKER_073T4), aa / sharpen at 0.0.73 SPIDYVR's 0 go back to 0.0.72's (RESTORE_072);
    then the MIGRATED_074T10_72 marker. No live.txt: nothing (HEADER carries the marker). The line to show, or
    None. Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if MIGRATED_074T10_72 in text:
        return None
    try:
        kept, gone = [], []
        for line in text.splitlines():
            name = line_name(line)
            if name in RETIRED_073:
                gone.append(name)
                continue
            kept.append(line)
        text = '\n'.join(kept)
        changed = {}
        if OLD_MARKER_073T4 in text:
            values, _ = parse(text)
            for name, (old, new) in RESTORE_072.items():
                try:
                    if name in values and float(values[name]) == old:
                        changed[name] = new
                except (TypeError, ValueError):
                    continue
            if changed:
                text = write_back(text, changed)
        if text and not text.endswith('\n'):
            text += '\n'
        write_atomically(path, text + MIGRATED_074T10_72 + '\n')
    except (OSError, ValueError):
        return None
    if not gone and not changed:
        return None
    parts = []
    if gone:
        parts.append(', '.join(dict.fromkeys(gone)) + ' taken out')
    if changed:
        parts.append(', '.join(f'{k} = {v}' for k, v in changed.items()))
    return ('live.txt: the picture is 0.0.72\'s again (0.0.74 test 10, once): ' + '; '.join(parts) +
            ' (the 0.0.73 light-flicker fixes stay).')


HEADER += MIGRATED_074T10_72 + '\n'


def lens_flares_off(text):
    """True: the game's lens flares are turned off for this VR session. 0.0.76 LIGHTS LOCK: always True, for every
    hero and every live.txt (lens_flares = game, 0 or an unreadable file too). The game's flares test the monitor's
    depth, not each eye's, so headlights and street lights shine through buildings in the headset (the 0.0.62 fix);
    the owner's Batman report (0.0.74 backup, lens_flares flipped to GAME on the hologram) showed a single hologram
    press could bring them back at the next start. GAME is only the flat game's own setting now (it is put back
    when VR closes). `text` is still taken so callers keep their shape. Never raises."""
    return True


def lens_flares_game_ignored(text):
    """0.0.76 LIGHTS LOCK: True when live.txt `text` asks for the game's flares (lens_flares = game / 0), which VR
    now ignores; the launcher prints one line saying so. Never raises."""
    try:
        values, _ = parse(text or '')
    except Exception:
        return False
    return values.get('lens_flares') in ('game', 0)


def sm1style_on(text):
    """0.0.74 test 10: True when live.txt `text` (None: no live.txt) leaves SM1STYLE on for this VR start (SpidyVR's
    eye anti-aliasing, the default: no sm1style line, or one that is not off). Only `sm1style = off` (or 1) turns it
    off. Never raises (an unreadable text gives the default, on)."""
    try:
        values, _ = parse(text or '')
    except Exception:
        return True
    return values.get('sm1style') not in ('off', 1)


def _start_choice(text, name, default):
    """0.0.76 VISUAL: live.txt `text`'s choice word for the RESTART setting `name`, or `default` (no line, a bad value,
    an unreadable text). Never raises."""
    try:
        values, _ = parse(text or '')
    except Exception:
        return default
    value = values.get(name, default)
    if isinstance(value, int):
        value = CHOICE_NAMES[name][value] if 0 <= value < len(CHOICE_NAMES[name]) else default
    return value if value in CHOICE_NAMES[name] else default


def vr_aa_choice(text):
    """0.0.76 SPIDY TAA: live.txt `text`'s vr_aa word (None: no live.txt): 'ours' (the default: SpidyVR's own per-eye
    TAA), 'keep' (the same, the player's own game Anti-Aliasing kept), 'smaa' (SMAA in each eye) or 'game' (the old
    SM1STYLE / 0.0.72 picture). Never raises."""
    return _start_choice(text, 'vr_aa', 'ours')


def vr_aa_taa(text):
    """0.0.76 VISUAL: True when live.txt `text` (None: no live.txt) has VR start the game with its Anti-Aliasing at TAA
    and no upscaler (vr_display.SESSION_OFF['game_aa']): every vr_aa but keep. 0.0.76 SPIDY TAA: the game's TAA then
    cannot reach the eyes (no eye TAA targets, no eye jitter) but DLAA / DLSS / FSR stay off them too."""
    return vr_aa_choice(text) != 'keep'


def vr_textures_high(text):
    """0.0.76 VISUAL: True when live.txt `text` leaves vr_textures at high, the default: VR starts the game with Texture
    Quality at least High and Texture Filtering 16x (vr_display.SESSION_OFF 'textures', 'filtering'). Only
    `vr_textures = keep` (or 1) keeps the player's own."""
    return _start_choice(text, 'vr_textures', 'high') == 'high'


def vr_supersample(text):
    """0.0.76 SPIDY TAA TUNE: the eye supersample percent live.txt `text` asks for with vr_ss (None: no live.txt):
    100 (off, the default), 110 (a test), 125 or 150, per side. Never raises."""
    return {'110': 110, '125': 125, '150': 150}.get(_start_choice(text, 'vr_ss', 'off'), 100)


def vr_texture_detail(text):
    """0.0.76 TEXTURE DETAIL: (aniso, quality) live.txt `text` asks for with vr_texture_detail (None: no live.txt):
    on both, aniso the 16x filtering only, quality Very High textures only, off (the default) neither. Never raises."""
    choice = _start_choice(text, 'vr_texture_detail', 'off')
    return choice in ('on', 'aniso'), choice in ('on', 'quality')


def vr_ao(text):
    """0.0.76 AO: True when live.txt `text` has `vr_ao = on` (or 1): the game's Ambient Occlusion at XeGTAO while VR
    runs where the player's is Off. Off is the default (no line, no live.txt, a bad value; 0.0.76 HARLEYS fix: XeGTAO
    shimmered in the eyes, which never get the game's TAA). Never raises."""
    return _start_choice(text, 'vr_ao', 'off') == 'on'


def vr_render_upscaled(text):
    """0.0.76 VISUAL: True when live.txt `text` has `vr_render = upscaled` (or 1): SM1STYLE's eyes at SpidyVR's 67%.
    The default (no line) is native, the eyes at 100% with no upscaling."""
    return _start_choice(text, 'vr_render', 'native') == 'upscaled'


def next_launch_supersample(path):
    """The eye supersample next-launch.txt asks for (100-200), or None."""
    try:
        text = pathlib.Path(path).read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    for line in text.splitlines():
        name, sep, value = line.split('#', 1)[0].partition('=')
        if sep and name.strip().lower() == 'supersample':
            try:
                number = int(value.strip().rstrip('%'))
            except ValueError:
                return None
            return number if SUPERSAMPLES[0] <= number <= SUPERSAMPLES[1] else None
    return None


def migrate_next_launch(path):
    """Update 23, once: a next-launch.txt at `path` written before Update 23 that asks for more than 100%
    eye supersample (a heavy frame-rate cost the October 23 player did not want kept) is set back to 100
    (OFF). A file that carries SUPERSAMPLE_MIGRATED (written by Update 23 or later) is left alone, so a value
    chosen from now on stays. The line to show, or None (nothing changed, no file, or it could not be read
    or written). Never raises."""
    path = pathlib.Path(path)
    try:
        if not path.exists():
            return None
        text = path.read_text(encoding='utf-8-sig', errors='replace')
    except OSError:
        return None
    if SUPERSAMPLE_MIGRATED in text:
        return None
    old = next_launch_supersample(path)
    try:
        write_atomically(path, NEXT_LAUNCH_HEADER + 'supersample = 100\n')
    except OSError:
        return None
    if not old or old <= 100:
        return None
    return (f'next-launch.txt: eye supersample {old}% set back once to OFF (100%), the new default (Update 23): '
            'it costs a lot of frame rate. Choose it again with live.txt vr_ss (takes effect the next time VR '
            'starts).')


def write_next_launch(path, supersample):
    """Keeps the hologram's NEXT LAUNCH eye supersample for the next start. Never raises; False on error."""
    if not SUPERSAMPLES[0] <= int(supersample) <= SUPERSAMPLES[1]:
        return False
    try:
        write_atomically(path, NEXT_LAUNCH_HEADER + f'supersample = {int(supersample)}\n')
    except OSError:
        return False
    return True


# Update 19: the folder the wrist hologram's MUSIC page plays from (the mod makes it too).
# 0.0.74 test 10 MUSIC KEPT: the songs' own folder is Documents\HERO VR\Music (outside the install, so an
# update, a new version unzipped beside the old one or a revert never leaves them behind); the install's own
# Music folder is still read after it, and its songs are copied over once (keep_music).
MUSIC_README = """Spider-Man 2 VR: the songs folder for the phone, the wrist hologram's MUSIC page and the van.

Your songs now live in Documents\\HERO VR\\Music, outside the mod's folder, so updating HERO VR,
unzipping a new version or reverting never loses them. Songs left here are copied there once at
the next start (never moved or deleted) and this folder is still read too.

Put MP3, WAV or FLAC files there (M4A/AAC, WMA and OGG work too, with Windows' own Media Foundation).
Sub-folders are read too. New songs show up within a few seconds, even while the game runs; they play
in A-Z order and the next one starts by itself. A file that will not play is skipped.
The page's VOLUME is only the music's: the game's own sound is not changed. To keep the game's
background music quiet meanwhile, set Music Volume to 0 in the game's Settings, Audio.
"""
MUSIC_README_OURS = "Spider-Man 2 VR: "  # an older README of ours starts so: rewritten; anything else is his
SONG_EXTENSIONS = ('.mp3', '.wav', '.flac', '.m4a', '.aac', '.wma', '.ogg')  # music_player.hpp playable
MUSIC_COPIED = '.hero-vr-copied.txt'  # in the songs' folder: every song copied once (name|bytes)
MUSIC_DEPTH = 8  # music_player.hpp folderDepth


def ensure_music_folder(root, songs_folder=None):
    """Makes the Music folder (and its README) under `root`; the line to show (naming `songs_folder`, the songs' own
    folder, when given). Never raises."""
    folder = pathlib.Path(root)/'Music'
    try:
        folder.mkdir(exist_ok=True)
        readme = folder/'README.txt'
        if not readme.exists():
            readme.write_text(MUSIC_README, encoding='utf-8')
        else:
            try:
                old = readme.read_text(encoding='utf-8')
            except (OSError, UnicodeDecodeError):
                old = ''
            if old.startswith(MUSIC_README_OURS) and old != MUSIC_README:
                readme.write_text(MUSIC_README, encoding='utf-8')
    except OSError as error:
        return f'Music: could not make {folder} ({error}); the MUSIC page will list no songs.'
    if songs_folder:
        return (f'Music: put MP3, WAV or FLAC songs in {songs_folder} (kept through updates; the phone, the wrist '
                f'hologram\'s MUSIC page and the van play them; {folder} is read too).')
    return f'Music: put MP3, WAV or FLAC songs in {folder} (wrist hologram, MUSIC page).'


def is_song(path):
    """music_player.hpp playable: a song's extension, not hidden (.name, macOS's ._ twins) and not empty."""
    try:
        return (path.suffix.lower() in SONG_EXTENSIONS and not path.name.startswith('.')
                and path.is_file() and path.stat().st_size > 0)
    except OSError:
        return False


def song_key(path):
    """music_player.hpp songKey: the same song when the file name (any case) and the size are."""
    return f'{path.name.lower()}|{path.stat().st_size}'


def songs_in(folder, depth=MUSIC_DEPTH):
    """Every song in `folder` and its sub-folders (`depth` down; no links followed), A-Z. Never raises."""
    found, folder = [], pathlib.Path(folder)
    try:
        entries = sorted(folder.iterdir(), key=lambda p: p.name.lower())
    except OSError:
        return found
    for entry in entries:
        try:
            if entry.is_symlink() or entry.name.startswith('.'):
                continue
            if entry.is_dir():
                if depth > 0:
                    found += songs_in(entry, depth - 1)
            elif is_song(entry):
                found.append(entry)
        except OSError:
            continue
    return found


def _sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def old_music_folders(root):
    """The Music folders songs may have been left in (oldest-first order does not matter): this install's own,
    every other HERO VR install beside it (a folder with tools/launch-game-vr.ps1 or the launcher: the zips unpack
    to HERO-VR-Launcher-<version>), the launcher's backups (<root>-backup/<version>) and the test installer's
    _before-* copies. Only folders that exist."""
    root = pathlib.Path(root)
    folders = [root/'Music']
    try:
        siblings = sorted(root.parent.iterdir(), key=lambda p: p.name.lower()) if root.parent != root else []
    except OSError:
        siblings = []
    for other in siblings:
        try:
            if other == root or not other.is_dir():
                continue
            if any((other/m).exists() for m in ('tools/launch-game-vr.ps1', 'Launch Spidy VR.cmd', 'Spidy Launcher.exe')):
                folders.append(other/'Music')
        except OSError:
            continue
    for pattern_root, pattern in ((root.parent/(root.name + '-backup'), '*/Music'), (root, '_before-*/Music')):
        try:
            folders += sorted(pattern_root.glob(pattern))
        except OSError:
            pass
    out, seen = [], set()
    for f in folders:
        try:
            key = str(f.resolve()).lower()
            if key not in seen and f.is_dir():
                seen.add(key)
                out.append(f)
        except OSError:
            continue
    return out


def keep_music(root, songs_folder, sources=None):
    """0.0.74 test 10 MUSIC KEPT: copies the songs left in an install's Music folder (old_music_folders) into the
    songs' own folder (Documents/HERO VR/Music), each one once: a song already there (song_key) or copied before
    (MUSIC_COPIED, so one he deleted there is not brought back) is skipped. Each copy is checked (size and SHA-256)
    before it takes its name; nothing is ever moved or deleted from where it was. Keeps the sub-folders' names. The
    lines to show (none when nothing was to do). Never raises."""
    lines = []
    try:
        dest = pathlib.Path(songs_folder)
        dest.mkdir(parents=True, exist_ok=True)
        ledger = dest/MUSIC_COPIED
        try:
            copied = set(ledger.read_text(encoding='utf-8').splitlines())
        except (OSError, UnicodeDecodeError):
            copied = set()
        have = set()
        for song in songs_in(dest):
            try:
                have.add(song_key(song))
            except OSError:
                pass
        try:
            dest_key = str(dest.resolve()).lower()
        except OSError:
            dest_key = str(dest).lower()
        new_keys, failed = [], []
        for source in (old_music_folders(root) if sources is None else [pathlib.Path(s) for s in sources]):
            try:
                if str(source.resolve()).lower() == dest_key:
                    continue
            except OSError:
                continue
            count = 0
            for song in songs_in(source):
                part = None
                try:
                    key = song_key(song)
                    if key in have or key in copied:
                        continue
                    target = dest/song.relative_to(source)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    n = 2
                    while target.exists():  # another song by that name: beside it, never over it
                        target = target.with_name(f'{song.stem} ({n}){song.suffix}')
                        n += 1
                    part = target.with_name('.' + target.name + '.part')
                    shutil.copyfile(song, part)
                    if part.stat().st_size != song.stat().st_size or _sha256(part) != _sha256(song):
                        part.unlink()
                        failed.append(str(song))
                        continue
                    os.replace(part, target)
                    have.add(key)
                    new_keys.append(key)
                    count += 1
                except OSError as error:
                    failed.append(f'{song} ({error})')
                    try:
                        if part is not None and part.exists():
                            part.unlink()
                    except OSError:
                        pass
            if count:
                lines.append(f'Music: {count} song{"s" if count != 1 else ""} copied from {source} to {dest} '
                             f'(kept there through updates; the originals stay where they were).')
        if new_keys:
            with open(ledger, 'a', encoding='utf-8') as f:
                f.write(''.join(k + '\n' for k in new_keys))
        if failed:
            lines.append(f'Music: {len(failed)} song(s) could not be copied to {dest} and stay where they were: '
                         + ', '.join(failed[:5]) + (' ...' if len(failed) > 5 else ''))
    except OSError as error:
        lines.append(f'Music: could not copy songs to {songs_folder} ({error}); they stay where they were and still play.')
    return lines
