#pragma once
// SM2 VR (port of SpidyVR to Marvel's Spider-Man 2), GPLv3; SpidyVR by Ilya Mezerowsky.
//
// HERO VR 0.0.85 WINDOWS (TEST): night windows dark on far buildings, lighting up only as you get close.
//
// CONFIRMED (Spider-Man2.exe 2.810.0.0, by disassembly; see docs/085-WINDOWS-TEST.md):
// - Far buildings are impostors. Each view's impostor visibility query 0x2a6bc60 returns a block whose +88 is the
//   distance (metres) within which an impostor may have its full model ("HQ" model: the lit windows and the rooms
//   behind them). It is stored as 145.0 at 0x2a6bcad, then replaced at 0x2a6bded by 0x2a680f0(view, base): the base
//   (runtime global, 145 m in every probe so far) for a wide lens, more only for a lens narrower than the default.
// - The query job 0x2a68a60 reads that +88 (0x2a68c22), squares it, and for EVERY view that runs it stamps each
//   impostor as "inside" (+bc = frame) or "outside" (+b8 = frame) by distance squared against it (0x2a68fcf), which
//   drives the impostor's HQ request (0x2a62b40) and release (0x2a62aa0).
// - Only the engine's active view (isActiveView 0x2c991a0, asked at 0x2a68b78) writes the wanted HQ parts mask per
//   impostor (0x2a68fac), and only for an impostor whose HQ data is in (+9c). ImpostorHQModelRegJob (launched from
//   0x2a6c2e0 / 0x2a6c410, also only for the active view) applies that mask with 0x2a66ac0(impostor, mask).
// - So no view ever draws a full (lit) building model beyond its +88 distance: about 145 m in VR (the flat game's
//   narrower lens gets about 154 m).
// - Update 38.3's FAR WINDOWS write 2 raised +88 for the EYES' queries only (145 -> 290 m, the Oct 28 build 9 log:
//   31497 writes) and the window lights flickered. The code above explains that: the game view still said 145 m, so
//   the same impostor was stamped inside by the eyes and outside by the game view in the same frame.
// CANDIDATE (what this test checks in the headset): that raising +88 by ONE value for the game view AND both eyes
// (never just the eyes) moves the lit-window distance out without the flicker. The active view's own screen-size test
// (0x2a67e20, unchanged) may still stop some far buildings short of the new distance; the log's HQ counts show it.
#include <cmath>
#include <cstdint>

namespace spidy::window_fix085 {
inline constexpr uint32_t fixOn = 0, fixOff = 1;                 // live.txt window_fix (0 on; 1 off)
inline constexpr uint32_t fixDefault = fixOff;                   // 0.0.85 public: OFF until tried in a headset (wrist row WINDOW FIX)
inline constexpr uint32_t reachLow = 100, reachHigh = 400;       // live.txt window_reach, percent of the game's
inline constexpr uint32_t reachDefault = 200;
inline constexpr uint32_t viewGame = 0, viewLeft = 1, viewRight = 2, views = 3;
inline constexpr float gameMin = 1.f, gameMax = 5000.f;          // a +88 outside this is left alone
inline constexpr float targetMax = 2000.f;

// The query block's distance (+88) and the HQ switch's entry, as this exe has them.
inline constexpr uint32_t hqSwitchRva = 0x2a66ac0;
inline constexpr unsigned char hqSwitchBytes[] = {0x48, 0x89, 0x5c, 0x24, 0x20, 0x88, 0x54, 0x24,
                                                  0x10, 0x55, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55};
inline constexpr uint32_t impostorPosition = 0x30;               // impostor +30/+34/+38 (0x2a68ef5)
inline constexpr uint32_t viewPosition = 0x30;                   // view +30/+34/+38 (0x2c98080)

constexpr uint32_t sanitizedReach(uint32_t percent) {
    return percent < reachLow ? reachLow : percent > reachHigh ? reachHigh : percent;
}
inline bool usable(float metres) { return std::isfinite(metres) && metres >= gameMin && metres <= gameMax; }
// One distance for every view this frame: the largest game distance seen (so the game view's narrower-lens
// 154 m and the eyes' 145 m become the same), times the percent; never below the view's own.
inline float uniformTarget(float own, float largestSeen, uint32_t percent) {
    if (!usable(own))
        return own;
    const float base = usable(largestSeen) && largestSeen > own ? largestSeen : own;
    float t = base * static_cast<float>(sanitizedReach(percent)) / 100.f;
    if (t > targetMax)
        t = targetMax;
    return t < own ? own : t;
}
// Distance bands for the HQ-on count: <150 m, 150-250, 250-400, 400+.
inline constexpr uint32_t bands = 4;
inline uint32_t band(float metres) {
    return !(metres >= 150.f) ? 0u : metres < 250.f ? 1u : metres < 400.f ? 2u : 3u;
}
inline const char* bandName(uint32_t b) {
    return b == 0 ? "<150m" : b == 1 ? "150-250m" : b == 2 ? "250-400m" : "400m+";
}

// The counts the 10 s log line reads (stereo_probe.cpp SpidyWindowFixStats); since the last read.
struct Stats {
    uint32_t fix{}, percent{}, queryReady{}, switchHooked{};
    uint64_t queries[views]{}, writes[views]{}, active[views]{}, otherViews{};
    float gameMetres[views]{}, ourMetres{};
    uint64_t hqOn{}, hqOff{}, hqOnBand[bands]{};
    float hqOnFarthest{}, hqOffNearest{};
};
} // namespace spidy::window_fix085
