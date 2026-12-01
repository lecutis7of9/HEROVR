#pragma once
// HERO VR 0.0.83 DAREDEVIL BATON SONAR (test): the DAREDEVIL ABILITIES row now has three values (combat38 daredevil):
// 0 OFF, 1 ON with TAP sonar (the default way to turn it on in this test), 2 ON with ALWAYS sonar (0.0.82's way: the sonar look
// replaces the world look for as long as he is Daredevil). TAP: the normal look, and a baton strike - the two held batons' tips
// struck together, or a held baton's tip struck against a world surface its aim ray finds - shows the sonar look (rings restarting
// at the strike) for `window` seconds. Cooldown 0.3 s. A punch without a baton hitting does nothing. Pure: no game state here.
#include "spidy/math.hpp"
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace spidy::dd_sonar {
enum Mode : uint32_t { off = 0, tap = 1, always = 2 };
inline constexpr float clackRange = .12f;   // m: the two tips closer than this ...
inline constexpr float clackSpeed = 1.2f;   // m/s: ... and closing faster than this
inline constexpr float surfaceRange = .15f; // m: a tip this close to the surface along its aim ray ...
inline constexpr float surfaceSpeed = 1.5f; // m/s: ... closing faster than this
inline constexpr float cooldown = .3f;      // s between pulses
inline constexpr float window = 2.5f;       // s the sonar look shows after a pulse
inline bool abilities(uint32_t value) { return value != off; }
inline bool alwaysOn(uint32_t value) { return value == always; }
// Whether the sonar look is on now: always, or tap-mode within the window of the last pulse (ageSeconds < 0: no pulse yet).
inline bool visible(uint32_t value, float ageSeconds) {
    return value == always || (value == tap && ageSeconds >= 0.f && ageSeconds < window);
}
struct Input {
    float seconds{};
    bool enabled{};        // Daredevil, TAP mode, in gameplay
    bool held[2]{};        // each baton drawn, in hand and with a tracked shaft
    Vec3 tip[2]{};         // each held baton's tip (one space)
    bool surfaceOk[2]{};   // that hand's aim ray found a surface a web holds on ...
    Vec3 surface[2]{};     // ... here (the same space as the tips)
};
struct Output {
    bool pulse{};
    int kind{};            // 1 two batons struck together, 2 a baton on a surface
    int hand{-1};
    Vec3 at{};
    float closing{};       // m/s
};
class Tap {
  public:
    Output update(const Input& in) {
        Output out{};
        const float dt = std::isfinite(in.seconds) ? std::clamp(in.seconds, 0.f, .1f) : 0.f;
        cool_ = std::max(0.f, cool_ - dt);
        if (age_ >= 0) age_ += dt;
        // closing speeds from the last frame's distances (max of this and the previous frame's: a one-frame stop still counts)
        float clack = 1e9f, clackV = 0.f;
        if (in.enabled && in.held[0] && in.held[1] && finite(in.tip[0]) && finite(in.tip[1])) {
            clack = length(in.tip[0] - in.tip[1]);
            if (clackSeen_ && dt > 1e-4f) clackV = std::max(clackWas_ - clack, 0.f) / dt;
            clackV = std::max(clackV, clackVPrev_ * .5f); // a short memory: the frame after the hit still reads
            clackWas_ = clack;
            clackSeen_ = true;
        } else {
            clackSeen_ = false;
        }
        clackVPrev_ = clackV;
        float surf[2] = {1e9f, 1e9f}, surfV[2] = {0.f, 0.f};
        for (int h = 0; h < 2; ++h) {
            if (in.enabled && in.held[h] && in.surfaceOk[h] && finite(in.tip[h]) && finite(in.surface[h])) {
                surf[h] = length(in.tip[h] - in.surface[h]);
                if (surfSeen_[h] && dt > 1e-4f) surfV[h] = std::max(surfWas_[h] - surf[h], 0.f) / dt;
                surfV[h] = std::max(surfV[h], surfVPrev_[h] * .5f);
                surfWas_[h] = surf[h];
                surfSeen_[h] = true;
            } else {
                surfSeen_[h] = false;
            }
            surfVPrev_[h] = surfV[h];
        }
        if (!in.enabled || cool_ > 0) return out;
        if (clack < clackRange && clackV > clackSpeed) {
            out.pulse = true;
            out.kind = 1;
            out.at = (in.tip[0] + in.tip[1]) * .5f;
            out.closing = clackV;
        } else {
            for (int h = 0; h < 2 && !out.pulse; ++h)
                if (surf[h] < surfaceRange && surfV[h] > surfaceSpeed) {
                    out.pulse = true;
                    out.kind = 2;
                    out.hand = h;
                    out.at = in.surface[h];
                    out.closing = surfV[h];
                }
        }
        if (out.pulse) {
            cool_ = cooldown;
            age_ = 0;
            ++pulses_;
            clackSeen_ = surfSeen_[0] = surfSeen_[1] = false; // one strike is one pulse
            clackVPrev_ = surfVPrev_[0] = surfVPrev_[1] = 0.f;
        }
        return out;
    }
    float age() const { return age_; }  // seconds since the last pulse, -1 none
    uint32_t pulses() const { return pulses_; }
    void reset() { *this = Tap{}; }

  private:
    float cool_{}, age_{-1.f};
    float clackWas_{}, clackVPrev_{};
    bool clackSeen_{};
    float surfWas_[2]{}, surfVPrev_[2]{};
    bool surfSeen_[2]{};
    uint32_t pulses_{};
};
} // namespace spidy::dd_sonar
