#pragma once
// HERO VR 0.0.83 SLINGSHOT (experimental test): a two-hand "pull the sling back" gesture on the ground that holds the
// base game's OWN Slingshot Launch input (L2 held, then X / Cross = the pad's A) for as long as it is held, and lets go
// of it on release, so the game plays its own slingshot (its own webs, animation and launch). Nothing here makes a web or
// moves the player: this is a pure state machine; the caller turns its `aim` / `jump` into the same virtual-pad keys the
// Web Line gesture uses for L2 (webline_native.hpp) and the pad's A, and claims the grips while `claimed`.
//
// The discriminator (a normal grip shoots a web, so the gesture must not be an ordinary grip press):
//   1. BOTH grips down, the second within pressWindow (0.5 s) of the first;
//   2. at that moment or later (within pullWindow, 1.5 s, of both being down) the hands are held out in front of the
//      head (average forward distance reaches armForward, 0.25 m) ...
//   3. ... and are then pulled back toward the chest: the average forward distance falls pullStart (0.15 m) below its peak
//      since both grips went down, each hand by at least pullEachMin (0.08 m).
// Only then does it CHARGE (claim the grips, hold L2, then X after jumpLead 0.10 s). Before that nothing is sent and nothing
// is claimed, so a single grip, a quick pair of grip taps (TWO HAND weblines), or two grips held at the sides do nothing new.
// It lets go (the game launches) when either grip is let go, when the hands come forward again (pull under releaseBelow),
// when a gate fails (air, menu, prompt, swing...), or after maxHold. The grips stay claimed until both are let go.
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace spidy::slingshot {
constexpr float pressWindow = .5f;   // the second grip within this long of the first
constexpr float pullWindow = 1.5f;   // the pull must start within this long of both grips being down
constexpr float armForward = .25f;   // m: the hands must have been this far in front of the head (average, along its yaw)
constexpr float pullStart = .15f;    // m: average pull back from the peak that starts the charge
constexpr float pullEachMin = .08f;  // m: and each hand's own pull back
constexpr float pullFull = .45f;     // m: the pull that is a full charge (haptics only)
constexpr float releaseBelow = .05f; // m: charging, a pull under this (hands forward again) lets go
constexpr float jumpLead = .10f;     // s: L2 is held this long before X joins it
constexpr float maxHold = 8.f;       // s: a hold is let go after this long
constexpr float gripDown = .6f, gripHold = .3f;

enum class Why : uint8_t { none, gripReleased, handsForward, gate, timeout, pressedApart, notArmed };
inline const char* whyText(Why w) {
    switch (w) {
    case Why::gripReleased: return "a grip was let go";
    case Why::handsForward: return "the hands came forward again";
    case Why::gate: return "not on the ground / a menu, prompt or other control took over";
    case Why::timeout: return "held too long or no pull in time";
    case Why::pressedApart: return "the two grips were not pressed together (0.5 s)";
    case Why::notArmed: return "the hands were never out in front";
    default: return "ok";
    }
}
struct Input {
    float seconds{};
    bool enabled{};      // every gate: the toggle, ground, gameplay, no prompt / menu / swing / other grip owner ...
    bool tracked{};      // both hands tracked, head tracked
    float squeeze[2]{};  // the grips, 0..1
    float forward[2]{};  // each hand's distance in front of the head along its yaw, metres (negative: behind)
};
struct Output {
    bool claimed{};                       // the caller keeps both grips from the swing / grab while true
    bool aim{}, jump{};                   // the pad keys to hold now: L2, then X (the pad's A)
    bool armed{}, charging{};             // state this frame
    bool started{}, released{}, cancelled{};
    float charge{};                       // 0..1 (pull / pullFull), for the haptics
    float pull{};                         // m
    Why why{};                            // on released / cancelled
};
class Gesture {
  public:
    Output update(const Input& in) {
        Output out{};
        const float dt = std::isfinite(in.seconds) ? std::clamp(in.seconds, 0.f, .1f) : 0.f;
        bool wasDown[2] = {down_[0], down_[1]};
        for (int h = 0; h < 2; ++h) {
            const float s = std::isfinite(in.squeeze[h]) ? in.squeeze[h] : 0.f;
            down_[h] = s > (down_[h] ? gripHold : gripDown);
        }
        const bool both = down_[0] && down_[1], any = down_[0] || down_[1];
        const bool bothWas = wasDown[0] && wasDown[1];
        const bool fine = in.enabled && in.tracked && std::isfinite(in.forward[0]) && std::isfinite(in.forward[1]);
        const float avg = fine ? (in.forward[0] + in.forward[1]) * .5f : 0.f;
        if (!any) {
            if (state_ == State::charging) { // cannot happen (a grip release lets go first) but never stay held
                out.released = true;
                out.why = Why::gripReleased;
            }
            if (state_ == State::armed) {
                out.cancelled = true;
                out.why = Why::gripReleased;
            }
            state_ = State::idle;
            single_ = 0;
            return out;
        }
        switch (state_) {
        case State::idle:
            if (!both) {
                single_ += dt; // exactly one grip down
                break;
            }
            if (!bothWas) { // the second grip just went down
                if (!fine) { state_ = State::lockout; break; }
                if (single_ > pressWindow) {
                    state_ = State::lockout;
                    out.cancelled = true;
                    out.why = Why::pressedApart;
                    break;
                }
                state_ = State::armed;
                age_ = 0;
                peak_ = avg;
                peakEach_[0] = in.forward[0];
                peakEach_[1] = in.forward[1];
                out.armed = true;
            } else {
                state_ = State::lockout; // both were already down (e.g. gates opened late): not a deliberate pair
            }
            break;
        case State::armed: {
            age_ += dt;
            out.armed = true;
            if (!fine || !both) {
                out.armed = false;
                out.cancelled = true;
                out.why = !fine ? Why::gate : Why::gripReleased;
                state_ = State::lockout; // a grip is still down: nothing more until both are let go
                break;
            }
            peak_ = std::max(peak_, avg);
            peakEach_[0] = std::max(peakEach_[0], in.forward[0]);
            peakEach_[1] = std::max(peakEach_[1], in.forward[1]);
            out.pull = peak_ - avg;
            if (peak_ >= armForward && out.pull >= pullStart && peakEach_[0] - in.forward[0] >= pullEachMin &&
                peakEach_[1] - in.forward[1] >= pullEachMin) {
                state_ = State::charging;
                age_ = 0;
                out.started = true;
                out.armed = false;
                out.charging = out.claimed = out.aim = true;
                out.charge = level(out.pull);
            } else if (age_ > pullWindow) {
                out.armed = false;
                out.cancelled = true;
                out.why = peak_ < armForward ? Why::notArmed : Why::timeout;
                state_ = State::lockout;
            }
            break;
        }
        case State::charging: {
            age_ += dt;
            out.pull = peak_ - avg;
            Why why = Why::none;
            if (!fine) why = Why::gate;
            else if (!both) why = Why::gripReleased;
            else if (out.pull < releaseBelow) why = Why::handsForward;
            else if (age_ > maxHold) why = Why::timeout;
            if (why != Why::none) {
                out.released = true;
                out.why = why;
                out.claimed = true;
                state_ = State::swallow;
                break;
            }
            out.charging = out.claimed = out.aim = true;
            out.jump = age_ >= jumpLead;
            out.charge = level(out.pull);
            break;
        }
        case State::swallow:
            out.claimed = true; // keep the grips from the swing until both are let go
            break;
        case State::lockout:
            break;
        }
        return out;
    }
    void reset() { *this = Gesture{}; }
    bool charging() const { return state_ == State::charging; }
    bool engaged() const { return state_ == State::armed || state_ == State::charging; }
    bool claiming() const { return state_ == State::charging || state_ == State::swallow; }
    bool bothDown() const { return down_[0] && down_[1]; }

  private:
    enum class State : uint8_t { idle, armed, charging, swallow, lockout };
    static float level(float pull) { return std::clamp(pull / pullFull, 0.f, 1.f); }
    State state_{State::idle};
    bool down_[2]{};
    float single_{}, age_{}, peak_{}, peakEach_[2]{};
};
} // namespace spidy::slingshot
