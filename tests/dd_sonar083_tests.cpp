// HERO VR 0.0.83 DD SONAR TAP + FLIP GATES: pure rules (include/spidy/dd_sonar083.hpp, flip_gates083.hpp).
#include "spidy/dd_sonar083.hpp"
#include "spidy/flip_gates083.hpp"
#include <cstdio>
using namespace spidy;
static int failures = 0;
#define CHECK(c, msg) do { if (!(c)) { std::printf("FAIL: %s (line %d)\n", msg, __LINE__); ++failures; } } while (0)
int main() {
    { // two batons struck together: a pulse, once, then the cooldown
        dd_sonar::Tap t;
        dd_sonar::Input in; in.enabled = true; in.held[0] = in.held[1] = true; in.seconds = 1.f / 90;
        int pulses = 0;
        float gap = .5f;
        for (int i = 0; i < 90; ++i) { // the tips come together at 2 m/s and stop
            gap = std::max(0.f, gap - 2.f / 90);
            in.tip[0] = {-gap / 2, 1, -.4f}; in.tip[1] = {gap / 2, 1, -.4f};
            if (t.update(in).pulse) ++pulses;
        }
        CHECK(pulses == 1, "one strike is one pulse");
        CHECK(t.age() >= 0 && dd_sonar::visible(dd_sonar::tap, t.age()), "visible after the pulse");
    }
    { // slow touching never pulses; neither do batons apart
        dd_sonar::Tap t; dd_sonar::Input in; in.enabled = true; in.held[0] = in.held[1] = true; in.seconds = 1.f / 90;
        int pulses = 0; float gap = .5f;
        for (int i = 0; i < 400; ++i) { gap = std::max(0.f, gap - .3f / 90); in.tip[0] = {-gap / 2, 1, -.4f}; in.tip[1] = {gap / 2, 1, -.4f}; pulses += t.update(in).pulse; }
        CHECK(pulses == 0, "slow closing: no pulse");
    }
    { // a punch (no batons held) does nothing
        dd_sonar::Tap t; dd_sonar::Input in; in.enabled = true; in.seconds = 1.f / 90;
        int pulses = 0;
        for (int i = 0; i < 100; ++i) { in.tip[0] = {0, 1, -.4f + i * .02f}; in.tip[1] = {0, 1, -.4f + i * .02f}; pulses += t.update(in).pulse; }
        CHECK(pulses == 0, "no batons held: no pulse");
    }
    { // a baton against a surface
        dd_sonar::Tap t; dd_sonar::Input in; in.enabled = true; in.held[0] = true; in.surfaceOk[0] = true; in.seconds = 1.f / 90;
        in.tip[1] = {1, 1, 1}; in.surface[0] = {0, 1, -2.f};
        int pulses = 0; float d = .6f;
        for (int i = 0; i < 60; ++i) { d = std::max(0.f, d - 3.f / 90); in.tip[0] = {0, 1, -2.f + d}; auto o = t.update(in); if (o.pulse) { ++pulses; CHECK(o.kind == 2 && o.hand == 0, "surface strike kind"); } }
        CHECK(pulses == 1, "surface strike pulses once");
    }
    { // disabled: nothing
        dd_sonar::Tap t; dd_sonar::Input in; in.enabled = false; in.held[0] = in.held[1] = true; in.seconds = 1.f / 90;
        int pulses = 0; float gap = .5f;
        for (int i = 0; i < 90; ++i) { gap = std::max(0.f, gap - 2.f / 90); in.tip[0] = {-gap / 2, 1, 0}; in.tip[1] = {gap / 2, 1, 0}; pulses += t.update(in).pulse; }
        CHECK(pulses == 0, "disabled: no pulse");
    }
    CHECK(dd_sonar::visible(dd_sonar::always, -1.f) && !dd_sonar::visible(dd_sonar::tap, -1.f) &&
          !dd_sonar::visible(dd_sonar::tap, 3.f) && dd_sonar::visible(dd_sonar::tap, 2.f) && !dd_sonar::visible(dd_sonar::off, 0.f),
          "visibility");
    // flip gates
    CHECK(flip_gates::inCombat(3, 10.f) && !flip_gates::inCombat(3, 16.f) && !flip_gates::inCombat(0, 5.f) &&
          !flip_gates::inCombat(3, 1e9f) && !flip_gates::inCombat(3, NAN), "combat range 15 m");
    CHECK(!flip_gates::armsMayFlip(true, true) && flip_gates::armsMayFlip(true, false) && !flip_gates::armsMayFlip(false, false),
          "arms in combat");
    CHECK(flip_gates::handThreshold(100, false) == 100 && flip_gates::handThreshold(100, true) == 250 &&
          flip_gates::handThreshold(300, true) == 300, "flight needs a fast swing");
    if (failures) return 1;
    std::puts("dd_sonar083 tests passed");
    return 0;
}
